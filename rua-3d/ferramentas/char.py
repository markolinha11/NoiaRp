import numpy as np,json,sys,cv2,struct,math,os
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d
S,OUT=sys.argv[1:3];D=S+'/dl/mh_src/makehuman/data/';rng=np.random.default_rng(5)
nz=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
# ---------- mesh
v=[];vt=[];F={};g=''
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if not p:continue
    if p[0]=='v':v.append([float(x) for x in p[1:4]])
    elif p[0]=='vt':vt.append([float(x) for x in p[1:3]])
    elif p[0]=='g':g=p[1]
    elif p[0]=='f':F.setdefault(g,[]).append([tuple(int(x)-1 for x in q.split('/')[:2]) for q in p[1:]])
v=np.array(v);vt=np.array(vt)
def tgt(n,w):
    for l in open(D+'targets/macrodetails/'+n+'.target'):
        if l[0]!='#' and l.strip():i,x,y,z=l.split();v[int(i)]+=w*np.array([float(x),float(y),float(z)])
for n,w in(('african',.42),('caucasian',.40),('asian',.18)):tgt(n+'-male-young',w)
tgt('universal-male-young-averagemuscle-averageweight',.62);tgt('universal-male-young-maxmuscle-averageweight',.38)
for m,w in(('averagemuscle',.62),('maxmuscle',.38)):tgt(f'proportions/male-young-{m}-averageweight-idealproportions',.45*w);tgt(f'height/male-young-{m}-averageweight-maxheight',.12*w)
v*=.1;bodyv=np.unique([a for f in F['body'] for a,_ in f]);v[:,1]-=v[bodyv,1].min();print('height',v[bodyv,1].max())
# ---------- skeleton reduced
sk=json.load(open(D+'rigs/default.mhskel'));J={k:v[i].mean(0) for k,i in sk['joints'].items()};B=sk['bones'];h=lambda b:J[B[b]['head']];t=lambda b:J[B[b]['tail']]
BN=['hips','spine','chest','neck','head'];PA=[-1,0,1,2,3];HD=[h('root'),h('spine04'),h('spine02'),h('neck01'),h('head')]
for s in 'LR':
    b0=len(BN)
    BN+=[x+s for x in('clav','uarm','farm','hand','fina','finb','thigh','calf','foot','toe')];PA+=[2,b0,b0+1,b0+2,b0+3,b0+4,0,b0+6,b0+7,b0+8]
    HD+=[h('clavicle.'+s),h('upperarm01.'+s),h('lowerarm01.'+s),h('wrist.'+s),h('finger3-1.'+s),h('finger3-2.'+s),h('upperleg01.'+s),h('lowerleg01.'+s),h('foot.'+s),np.mean([h(f'toe{k}-1.'+s) for k in(1,2,3)],0)]
HD=np.array(HD);ix={n:i for i,n in enumerate(BN)}
def key(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''
    if b.startswith('finger1') or b.startswith('metacarpal') or b.startswith('wrist'):return 'hand'+s
    if b.startswith('finger'):return ('fina' if b.split('-')[1][0]=='1' else 'finb')+s
    for a,c in(('clavicle','clav'),('shoulder','clav'),('upperarm','uarm'),('lowerarm','farm'),('upperleg','thigh'),('lowerleg','calf'),('foot','foot'),('toe','toe')):
        if b.startswith(a):return c+s
    for a,c in(('root','hips'),('pelvis','hips'),('spine05','hips'),('spine04','spine'),('spine03','spine'),('spine','chest'),('breast','chest'),('neck','neck')):
        if b.startswith(a):return c
    return 'head'
W=np.zeros((len(v),len(BN)))
for b,l in json.load(open(D+'rigs/default_weights.mhw'))['weights'].items():
    k=ix[key(b)]
    for i,w in l:W[i,k]+=w
W/=np.maximum(1e-9,W.sum(1,keepdims=True))
# ---------- helpers
def tri(faces):
    o=[]
    for f in faces:
        for k in range(1,len(f)-1):o.append((f[0],f[k],f[k+1]))
    return np.array(o)       # (n,3,2) vertex,uv
def nrm(P,I):
    N=np.zeros_like(P);n=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    for k in range(3):np.add.at(N,I[:,k],n)
    return nz(N)
def sub(P,I,*A):     # midpoint subdivision
    e={};A=[P,*A];new=[[] for _ in A];n=len(P)
    def m(a,b):
        k=(min(a,b),max(a,b))
        if k not in e:
            e[k]=n+len(e)
            for q,x in zip(new,A):q.append((x[a]+x[b])/2)
        return e[k]
    o=[]
    for a,b,c in I:x,y,z=m(a,b),m(b,c),m(c,a);o+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
    return (*[np.concatenate([x,np.array(q)]) for q,x in zip(new,A)],np.array(o))
def lap(P,I,it,fix=None,k=.6):
    e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]])
    for _ in range(it):
        s=np.zeros_like(P);c=np.zeros(len(P));np.add.at(s,e[:,0],P[e[:,1]]);np.add.at(c,e[:,0],1);q=P+(s/np.maximum(c,1)[:,None]-P)*k
        P=q if fix is None else np.where(fix[:,None],P,q)
    return P
def rimsm(P,I,it=14):   # smooth only the open border of a garment
    e=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);b=u[c==1];b=np.concatenate([b,b[:,::-1]]);s=np.zeros(len(P),bool);s[b.ravel()]=True
    for _ in range(it):
        q=np.zeros_like(P);n=np.zeros(len(P));np.add.at(q,b[:,0],P[b[:,1]]);np.add.at(n,b[:,0],1);P=np.where(s[:,None],P*.5+q/np.maximum(n,1)[:,None]*.5,P)
    return P,s
def clip(I,f,*A):    # keep f>=0, cutting triangles exactly
    A=[list(x) for x in A];e={}
    def m(a,b):
        k=(min(a,b),max(a,b))
        if k not in e:
            t=f[k[0]]/(f[k[0]]-f[k[1]]);e[k]=len(A[0])
            for x in A:x.append(x[k[0]]+(x[k[1]]-x[k[0]])*t)
        return e[k]
    o=[]
    for T in I:
        q=[]
        for i in range(3):
            a,b=T[i],T[(i+1)%3]
            if f[a]>=0:q.append(a)
            if (f[a]>=0)!=(f[b]>=0):q.append(m(a,b))
        for k in range(1,len(q)-1):o.append((q[0],q[k],q[k+1]))
    return np.array(o),*[np.array(x) for x in A]
def compact(I,*A):u,i=np.unique(I,return_inverse=True);return i.reshape(-1,3),*[a[u] for a in A]
parts={}
def add(mat,P,N,U,C,Wt,I):
    C=np.tile(C,(len(P),1)) if np.ndim(C)==1 else C;d=parts.setdefault(mat,[[],[],[],[],[],[],0]);[d[k].append(np.asarray(x,float)) for k,x in enumerate((P,N,U,C,Wt))];d[5].append(I+d[6]);d[6]+=len(P)
lin=lambda c:tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in [int(c[i:i+2],16)/255 for i in(1,3,5)])
# ---------- clothes from the 'tights' helper
T=tri(F['helper-tights']);_,wf,wi=np.unique(np.round(v,4),axis=0,return_index=True,return_inverse=True);TI=wf[wi.ravel()][T[...,0]];T[...,0]=TI;TI,TP,TW,_i=compact(TI,v,W,np.arange(len(v)));uv=np.zeros((len(TP),2));u_,inv=np.unique(T[...,0],return_inverse=True);uv[inv.ravel()]=vt[T[...,1].ravel()]
print('tights y',TP[:,1].min(),TP[:,1].max(),'hips',HD[0],'thigh',HD[ix['thighL']],'knee',HD[ix['calfL']],'neck',HD[3],'uarm',HD[ix['uarmL']],'farm',HD[ix['farmL']],'handL',HD[ix['handL']])
armW=lambda w:sum(w[:,ix[n+s]] for n in('uarm','farm','hand','fina','finb') for s in'LR')
def along(P,a,b):d=HD[b]-HD[a];L=np.linalg.norm(d);return ((P-HD[a])@d)/L/L
def armt(P):return np.where(P[:,0]>0,along(P,ix['uarmL'],ix['farmL']),along(P,ix['uarmR'],ix['farmR']))
hip=HD[ix['thighL']][1];knee=HD[ix['calfL']][1];neck=HD[3][1]
def fshirt(P,w):
    a=armW(w);ft=np.minimum(P[:,1]-(hip-.035),(neck+.012+.55*(HD[3][2]-P[:,2]).clip(-.12,.05))-P[:,1]+.03*0);fa=(.70-armt(P))*.28
    return np.where(a>.5,fa,np.where(np.abs(P[:,0])>.13,np.minimum(P[:,1]-(hip-.035),1),ft))
def fshort(P,w):return np.minimum(P[:,1]-(knee+.015),(hip+.012)-P[:,1])
def envelope(P,ax_fn,ylo,yhi,k,nb=20):   # cloth hangs from the widest point above
    c,y=ax_fn(P),P[:,1];r=np.linalg.norm((P-c)[:,[0,2]],axis=1);th=np.arctan2(P[:,2]-c[:,2],P[:,0]-c[:,0]);bi=((th+np.pi)/(2*np.pi)*nb)
    ys=np.linspace(ylo,yhi,26);R=np.zeros((26,nb))
    for i,q in enumerate(ys):
        for b in range(nb):
            m=(np.abs(y-q)<(yhi-ylo)/22)&(np.abs((bi-b-.5+nb/2)%nb-nb/2)<1.0);R[i,b]=r[m].max() if m.any() else 0
    for i in range(24,-1,-1):R[i]=np.maximum(R[i],R[i+1]*k)
    R=gaussian_filter1d(gaussian_filter1d(R,2.2,axis=0,mode='nearest'),1.4,axis=1,mode='wrap')
    yi=np.clip((y-ylo)/(yhi-ylo)*25,0,24.999);i=yi.astype(int);f=yi-i;b=(bi-.5)%nb;j=b.astype(int)%nb;g_=b-np.floor(b);A=lambda a,c_:R[a,c_%nb]
    q=(A(i,j)*(1-g_)+A(i,j+1)*g_)*(1-f)+(A(i+1,j)*(1-g_)+A(i+1,j+1)*g_)*f;s=np.where((y<yhi)&(y>=ylo-.05),np.maximum(1,q/np.maximum(r,1e-3)),1);o=P.copy();o[:,[0,2]]=c[:,[0,2]]+(P-c)[:,[0,2]]*s[:,None];return o
def fold(P,N,amp,f,seed):
    r=np.random.default_rng(seed);d=np.zeros(len(P))
    for _ in range(7):k=nz(r.normal(0,1,3)*np.array([1,.45,1]))*r.uniform(.6,1.5)*f;ph=r.uniform(0,6.28);d+=1-np.abs(np.sin(P@k+ph+1.3*np.sin(P@(k[::-1]*.4)+ph)))**.8*2
    return P+N*(d/7*np.asarray(amp))[:,None]
# shirt
I,P,w,U=clip(TI,fshirt(TP,TW),TP,TW,uv);I,P,w,U=compact(I,P,w,U);P,w,U,I=sub(P,I,w,U);a=armW(w)
P,edge=rimsm(P,I);D0=fshirt(P,w)
P=lap(P,I,14,edge);N=nrm(P,I);P=P+N*np.where(a>.5,.013+.018*np.clip(armt(P)-.1,0,1),.013+.017*np.clip((hip+.13-P[:,1])/.12,0,1))[:,None]
tor=a<.35;ch=HD[ix['uarmL']][1]-.07;Q=envelope(P[tor],lambda p:np.stack([np.zeros(len(p)),p[:,1],np.full(len(p),HD[1][2]+.005)],1),hip-.05,ch+.05,.975);P[tor]=Q
P=lap(P,I,12,edge,.5);P,_=rimsm(P,I,6);N=nrm(P,I);am=.0035+.007*np.clip((ch-P[:,1])/.3,0,1);P=fold(P,N,np.where(a>.5,.004,am),30,3);P=lap(P,I,1,edge,.4)
yel=np.array(lin('#d9a728'));grn=np.array(lin('#1f6b43'));C=np.tile(yel,(len(P),1));fs=fshirt(P,w);near=np.where(a>.5,(.70-armt(P))*.28,9);nk=(np.abs(P[:,0])<.14)&(P[:,1]>ch);C[(near<.016)&(a>.5)]=grn;C[nk&(fs<.014)]=grn
shirt=(P,I);add('cloth',P,nrm(P,I),U*5,C,w,I)
# bermuda
I,P,w,U=clip(TI,fshort(TP,TW),TP,TW,uv);I,P,w,U=compact(I,P,w,U)
k_=armW(w)[I].max(1)<.3;I,P,w,U=compact(I[k_],P,w,U);P,w,U,I=sub(P,I,w,U);P,edge=rimsm(P,I);P=lap(P,I,10,edge);P=P+nrm(P,I)*(.003+.008*np.clip((hip-.02-P[:,1])/.08,0,1))[:,None]
crot=hip-.07
for s,sg in(('L',1),('R',-1)):
    m=(P[:,0]*sg>0.0)&(P[:,1]<crot);A,Bn=HD[ix['thigh'+s]],HD[ix['calf'+s]]
    P[m]=envelope(P[m],lambda p:A+(Bn-A)*((p[:,1]-A[1])/(Bn[1]-A[1]))[:,None],knee,crot,.985)
P=lap(P,I,10,edge,.5);P,_=rimsm(P,I,6);N=nrm(P,I);P=fold(P,N,.0025+.004*np.clip((hip-P[:,1])/.3,0,1),34,8);P=lap(P,I,1,edge,.4);sx=np.where(P[:,0]>0,1,-1);cx=np.where(sx>0,1,-1)*HD[ix['thighL']][0]*1.1;U=np.stack([np.arctan2(P[:,2]-.0,(P[:,0]-cx)*sx)*.095/.30,P[:,1]/.30],1)
add('denim',P,nrm(P,I),U,(.62,.66,.74),w,I)
# ---------- body skin with everything hidden under the clothes removed
T=tri(F['body']);hw=W[:,ix['head']]
hid=(fshirt(v,W)>.014)|((fshort(v,W)>.02)&(armW(W)<.3));footh=(W[:,ix['footL']]+W[:,ix['footR']]+W[:,ix['toeL']]+W[:,ix['toeR']]>.5)&(v[:,1]<.065)
T=T[~(hid|footh)[T[...,0]].all(1)]
BI=tri(F['body'])[...,0];BNm=nrm(v,BI)
key_=T.reshape(-1,2);u,inv=np.unique(key_,axis=0,return_inverse=True);SI=inv.reshape(-1,3);SP,SN,SU,SW=v[u[:,0]],BNm[u[:,0]],vt[u[:,1]],W[u[:,0]]
# position map for painting
R=1024;pm=np.zeros((R,R,3),np.float32);nm=np.zeros((R,R,3),np.float32);cv=np.zeros((R,R),bool)
for a_ in SI:
    p=SU[a_]*R;lo=np.floor(p.min(0)).astype(int)-1;hi=np.ceil(p.max(0)).astype(int)+2;lo=np.maximum(lo,0);hi=np.minimum(hi,R)
    X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
    if abs(d)<1e-9:continue
    a0=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d;b0=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d;c0=1-a0-b0;m=(a0>-.12)&(b0>-.12)&(c0>-.12)
    q=a0[m,None]*SP[a_[0]]+b0[m,None]*SP[a_[1]]+c0[m,None]*SP[a_[2]];yy,xx=Y[m].astype(int),X[m].astype(int);pm[yy,xx]=q;cv[yy,xx]=True
    nm[yy,xx]=a0[m,None]*SN[a_[0]]+b0[m,None]*SN[a_[1]]+c0[m,None]*SN[a_[2]]
eyeL=np.mean([v[a] for f in F['helper-l-eye'] for a,_ in f],0);eyeR=np.mean([v[a] for f in F['helper-r-eye'] for a,_ in f],0);mouth=J['joint-mouth'] if 'joint-mouth' in J else None
teeth=np.mean([v[a] for f in F['helper-upper-teeth'] for a,_ in f],0);print('eye',eyeL,'teeth',teeth,'headtop',v[bodyv,1].max())
sk0=np.array(lin('#9a6446'));noi=lambda n,s:cv2.resize(np.random.default_rng(s).normal(0,1,(n,n)).astype(np.float32),(R,R),interpolation=cv2.INTER_CUBIC)
tx=np.tile(sk0,(R,R,1))*(1+.05*noi(60,1)+.04*noi(300,2)+.035*noi(1024,3))[...,None]
x,y,z=pm[...,0],pm[...,1],pm[...,2];ax=np.abs(x);ey=eyeL[1];ez=eyeL[2];ss=lambda a,b,q:np.clip((q-a)/(b-a),0,1)**2*(3-2*np.clip((q-a)/(b-a),0,1))
face=(y>ey-.13)&(z>ez-.06)
def mixc(m,c):global tx;tx=tx*(1-m[...,None])+np.array(c)*m[...,None]
red=np.exp(-((ax-.035)/.02)**2-((y-(ey-.035))/.02)**2)*face+np.exp(-(x/.014)**2-((y-(ey-.045))/.014)**2)*face;mixc(.28*red.clip(0,1),lin('#a35a45'))
ty=teeth[1];lip=np.exp(-(np.abs(x/.0265)**3)-(np.abs((y-(ty-.004))/.0098)**3))*face*(z>teeth[2]);mixc(.75*lip,lin('#8a4a40'));mixc(.8*np.exp(-((y-(ty-.004))/.0013)**2)*(ax<.023)*face*(z>teeth[2]),lin('#3b1c18'))
br=np.exp(-((y-(ey+.021+.006*np.sin(np.clip((ax-.014)/.045,0,1)*2.6)))/.0036)**2)*ss(.012,.018,ax)*(1-ss(.050,.060,ax))*face;mixc((br*1.05*(.8+.25*noi(500,4))).clip(0,.92),lin('#17100c'))
beard=(ss(-.03,-.05,y-ty+.0)*0+1)*((y<ty+.018)&(y>ty-.075)&(z>ez-.105))*ss(.0,.02,ty+.018-y)*(1-lip);mixc((.34*beard*(.85+.3*noi(700,5))).clip(0,.6),lin('#2a1d17'))
hair=ss(-.004,.006,(ez-.078+.25*np.clip(y-ey,-.05,.1))-z)*ss(-.085,-.07,y-ey-.0)+ss(.034,.042,y-ey)*ss(.0,.012,ez-.02-z)
hair=np.where((np.abs(x)<.12)&(y>ey-.09),hair,0).clip(0,1);mixc((hair*(.93+.06*noi(800,6))).clip(0,.97),lin('#15100d'))
for s in'L':
    sock=ss(.155,.15,y)*ss(.2,.3,(y<.3)*1.);mixc(sock,lin('#c9c5bb'))
occ=np.clip(.5+.5*0+.5*(1),0,1);tx=np.clip(tx,0,1);sr=np.where(tx<=.0031308,tx*12.92,1.055*tx**(1/2.4)-.055)*255;sr[~cv]=0
im=sr.astype(np.uint8);k=im.copy();kn=cv.astype(np.uint8)
for _ in range(6):d=cv2.dilate(k,np.ones((3,3)));nk=cv2.dilate(kn,np.ones((3,3)));k=np.where(kn[...,None]>0,k,d);kn=nk
k[kn==0]=im[cv].mean(0);k[-8:,-8:]=255;os.makedirs(OUT+'/tex',exist_ok=True);cv2.imwrite(OUT+'/tex/skin.jpg',k[::-1,:,::-1],[1,92])   # flipY=true loader
add('skin',SP,SN,SU,(1,1,1),SW,SI);WU=np.array([1-3/R,1-3/R])
# eyes (vertex painted, 2x subdivided) + lashes skipped
for s,c in(('l',eyeL),('r',eyeR)):
    T=tri(F[f'helper-{s}-eye'])[...,0];I,P=compact(T,v);P,I=sub(P,I);P,I=sub(P,I);cc=(P.max(0)+P.min(0))/2;rr=np.median(np.linalg.norm(P-cc,axis=1));P=cc+nz(P-cc)*np.minimum(np.linalg.norm(P-cc,axis=1),rr)[:,None];n=nz(P-cc);an=np.degrees(np.arccos(np.clip(n[:,2],-1,1)))
    C=np.where((an<9)[:,None],(.004,.004,.004),np.where((an<25)[:,None],lin('#4a2a16'),lin('#d8cfc6')));Wt=np.zeros((len(P),len(BN)));Wt[:,4]=1;add('skin',P,n,np.tile(WU,(len(P),1)),C,Wt,I)
# ---------- cap
T=tri(F['body'])[...,0];I,P,w=compact(T,v,W);cl=(ey+.031)+.18*(ez-P[:,2])*-1*0-.02*np.clip((ez-.02-P[:,2])/.16,0,1)
kp=(P[I][...,1].max(1)>ey);I,P,w,cl=compact(I[kp],P,w,cl);f=P[:,1]-cl;I,P,w=clip(I,f,P,w);I,P,w=compact(I,P,w)
c0=np.array([0,ey+.03,P[:,2].mean()]);P=lap(P,I,8,None,.4);P=c0+(P-c0)*np.array([1.115,1.10,1.10])+np.array([0,.006,0]);N=nrm(P,I);navy=np.array(lin('#22304a'));th=np.arctan2(P[:,0],P[:,2]-c0[2]);seam=np.abs(np.sin(th*3))<.045;C=np.tile(navy,(len(P),1));C[seam]*=.6
rim=P[:,1].min();Wt=np.zeros((len(P),len(BN)));Wt[:,4]=1;Uc=np.stack([th*.6,P[:,1]*6],1);add('cloth',P,N,Uc,C,Wt,I)
zf=P[:,2].max();hx=np.abs(P[P[:,1]<rim+.03][:,0]).max();yb=P[P[:,2]>zf-.02][:,1].min()+.004;nx,nzr=17,6;pt=[]
for lay in(0,-.004):
    for j in range(nzr):
        for i in range(nx):
            q=(i/(nx-1)*2-1);t_=j/(nzr-1);an=q*1.12;bx=math.sin(an)*hx*.93;bz=c0[2]+math.cos(an)*(zf-c0[2])*.985;ex=.072*(1-abs(q)**3.2)
            pt.append((bx*(1+.03*t_),yb+lay-.026*t_*(1-.35*q*q)-.020*q*q*(.3+t_),bz+ex*t_))
P=np.array(pt);I=[]
for L_ in(0,1):
    for j in range(nzr-1):
        for i in range(nx-1):
            a_=L_*nx*nzr+j*nx+i;q=[(a_,a_+nx,a_+1),(a_+1,a_+nx,a_+nx+1)];I+=q if L_==0 else [t_[::-1] for t_ in q]
I=np.array(I);Wt=np.zeros((len(P),len(BN)));Wt[:,4]=1;add('cloth',P,nrm(P,I),P[:,[0,2]]*5,navy*.9,Wt,I)
# ---------- sneakers
for s,sg in(('L',1),('R',-1)):
    fw=W[:,ix['foot'+s]]+W[:,ix['toe'+s]];q=v[bodyv][(fw[bodyv]>.5)&(v[bodyv,1]<.10)];d=HD[ix['toe'+s]]-HD[ix['foot'+s]];d[1]=0;d=nz(d);sd=np.array([d[2],0,-d[0]]);l=q@d;lo,hi=l.min()-.010,l.max()+.014;L=hi-lo;n=22;m=18
    cen=[];wd=[];ht=[]
    for i in range(n):
        a_=lo+L*i/(n-1);k_=np.abs(l-np.clip(a_,l.min()+.012,l.max()-.012))<.014;lat=q[k_]@sd;cen.append((lat.max()+lat.min())/2);wd.append((lat.max()-lat.min())/2+.007);ht.append(q[k_][:,1].max()+.012)
    cen,wd,ht=[gaussian_filter1d(np.array(x),1.6,mode='nearest') for x in(cen,wd,ht)];tt=np.linspace(0,1,n);endr=np.sqrt(np.clip(1-np.abs(np.clip((tt-.80)/.20,0,1))**2.3,0.02,1))*np.sqrt(np.clip(1-np.clip((.10-tt)/.10,0,1)**2.2,.06,1))
    ht=np.where(tt<.42,.088-.012*np.sin(tt/.42*np.pi),np.minimum(ht,.088));ht=np.maximum(gaussian_filter1d(ht,1.2,mode='nearest'),.045);wd*=endr
    def shell(y0,topf,ww,col,cap=True):
        P=[];C=[]
        for i in range(n):
            for j in range(m+1):
                an=math.pi*j/m;x_=math.cos(an);y_=math.sin(an);sx=np.sign(x_)*abs(x_)**.62;sy=abs(y_)**.72;p=d*(lo+L*i/(n-1))+sd*(cen[i]+sx*(wd[i]+ww))+np.array([0,y0+(topf(i)-y0)*sy,0]);P.append(p);C.append(col(i,j))
        I=[]
        for i in range(n-1):
            for j in range(m):a_=i*(m+1)+j;I+=[(a_,a_+1,a_+m+1),(a_+1,a_+m+2,a_+m+1)]
        for e,i in((0,0),(1,n-1)):
            for j in range(1,m):a_=i*(m+1);I.append((a_,a_+j+1,a_+j) if not e else (a_,a_+j,a_+j+1))
        P,I=np.array(P),np.array(I);f=np.mean(np.sum(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])*(P[I].mean(1)-P.mean(0)),1));I=I if f>0 else I[:,::-1]
        tv=((P@d)-HD[ix['toe'+s]]@d)/.03;ww_=np.clip(tv*.5+.5,0,1);Wt=np.zeros((len(P),len(BN)));Wt[:,ix['toe'+s]]=ww_;Wt[:,ix['foot'+s]]=1-ww_;add('cloth',P,nrm(P,I),P[:,[0,2]]*8,np.array(C),Wt,I)
    dk=lin('#2b2c30');wh=lin('#cfccc4')
    shell(.018,lambda i:ht[i],0,lambda i,j:np.array(wh) if (.46<i/(n-1)<.70 and 7<=j<=11 and i%2==0) else np.array(lin('#b33a2a')) if (4<=j<=5 or 13<=j<=14) and .25<i/(n-1)<.6 else np.array(dk))
    shell(-.002,lambda i:.030+.006*(tt[i]<.35),.0055,lambda i,j:np.array(wh))
# ---------- retarget CMU motion by bone directions
def bvh(f):
    ls=open(f).read().split('\n');nodes=[];st=[];i=0
    while 'MOTION' not in ls[i]:
        p=ls[i].split()
        if p and p[0] in('ROOT','JOINT'):nodes.append(dict(n=p[1],p=st[-1] if st else -1));st.append(len(nodes)-1)
        elif p and p[0]=='End':nodes.append(dict(n=nodes[st[-1]]['n']+'_end',p=st[-1],ch=[]));st.append(len(nodes)-1)
        elif p and p[0]=='OFFSET':nodes[st[-1]]['o']=np.array(p[1:4],float)
        elif p and p[0]=='CHANNELS':nodes[st[-1]]['ch']=p[2:]
        elif p and p[0]=='}':st.pop()
        i+=1
    M=np.array([[float(x) for x in l.split()] for l in ls[i+3:] if l.strip()]);G={};RR={};c=0
    for k,nd in enumerate(nodes):
        off=np.tile(nd['o'],(len(M),1));r=Ro.identity(len(M));rot=[c_ for c_ in nd['ch'] if 'rot' in c_]
        for a_ in nd['ch']:
            if 'pos' in a_:off[:,'XYZ'.index(a_[0])]+=M[:,c]
            c+=1
        if rot:r=Ro.from_euler(''.join(a_[0] for a_ in rot),M[:,c-3:c],degrees=True)
        if nd['p']<0:G[k],RR[k]=off,r
        else:G[k]=G[nd['p']]+RR[nd['p']].apply(off);RR[k]=RR[nd['p']]*r
    return {nd['n']:G[k] for k,nd in enumerate(nodes)}
def basis(x,yv):yv=nz(yv);x=nz(x-yv*np.sum(x*yv,-1,keepdims=True));return np.stack([x,yv,np.cross(x,yv)],-1)
def swing(a,b):
    c=np.cross(a,b);d=np.sum(a*b,-1);k=1/np.maximum(1+d,1e-4);K=np.zeros((len(a),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-c[:,2],c[:,1],c[:,2],-c[:,0],-c[:,1],c[:,0];return np.eye(3)+K+K@K*k[:,None,None]
rest={}
for i,n in enumerate(BN):
    ch={'uarm':'farm','farm':'hand','hand':'fina','fina':'finb','clav':'uarm','thigh':'calf','calf':'foot','foot':'toe'}.get(n[:-1]);rest[n]=nz(HD[ix[ch+n[-1]]]-HD[i]) if ch else None
def solve(d,n,root,curl=(.55,.75)):
    """d: dict of world directions/bases -> world rotations -> local quats"""
    Rw={'hips':d['hips'],'chest':d['chest'],'neck':d['neck'],'head':d['head']};q=Ro.from_matrix(d['hips']);dl=(q.inv()*Ro.from_matrix(d['chest'])).as_rotvec();Rw['spine']=(q*Ro.from_rotvec(dl*.5)).as_matrix()
    for s in'LR':
        sg=1 if s=='L' else -1
        for b,p in(('clav','chest'),('uarm','clav'),('farm','uarm'),('hand','farm'),('thigh','hips'),('calf','thigh'),('foot','calf')):
            pr=Rw[p if p in Rw else p+s];r0=np.einsum('nij,j->ni',pr,rest[b+s]);tg=d.get(b+s);Rw[b+s]=pr if tg is None else swing(r0,nz(tg))@pr
        Rw['toe'+s]=Rw['foot'+s] if d.get('toe'+s) is None else swing(np.einsum('nij,j->ni',Rw['foot'+s],nz(np.array([0,-.15,1.]))),nz(d['toe'+s]))@Rw['foot'+s]
        hd=nz(HD[ix['hand'+s]]-HD[ix['farm'+s]]);axc=nz(np.cross(hd,nz(h('finger2-1.'+s)-h('finger5-1.'+s))));palm=axc if s=='L' else -axc;kn=nz(h('finger5-1.'+s)-h('finger2-1.'+s))*sg
        for b,c in(('fina',curl[0]),('finb',curl[1])):Rw[b+s]=Rw[('hand' if b=='fina' else 'fina')+s]@Ro.from_rotvec(kn*c*FS).as_matrix()
    o=np.zeros((n,len(BN),4))
    for i,b in enumerate(BN):
        L=Rw[b] if PA[i]<0 else np.swapaxes(Rw[BN[PA[i]]],1,2)@Rw[b];q=Ro.from_matrix(L).as_quat()
        for k in range(1,n):
            if q[k]@q[k-1]<0:q[k]*=-1
        o[:,i]=q
    return o,root
FS=1.
legL=np.linalg.norm(HD[ix['calfL']]-HD[ix['thighL']])+np.linalg.norm(HD[ix['footL']]-HD[ix['calfL']])
def clipm(f,lo,hi,per,name,armk=1.):
    G=bvh(f'{S}/dl/cmu/{f}.bvh') if False else bvh(f'{S}/dl/cmu/{name}.bvh');G={k:gaussian_filter1d(x[1:],2.0,axis=0) for k,x in G.items()}
    sc=legL/(np.linalg.norm(G['LeftLeg'][50]-G['LeftUpLeg'][50])+np.linalg.norm(G['LeftFoot'][50]-G['LeftLeg'][50]));n=len(G['Hips']);G={k:x*sc for k,x in G.items()}
    tr=G['Hips'];fw=tr[int(n*.75)]-tr[int(n*.25)];ya=math.atan2(fw[0],fw[2]);Ry=Ro.from_euler('y',-ya);G={k:Ry.apply(x) for k,x in G.items()}
    # gait cycle: best matching pair of frames
    rel=np.concatenate([G[k]-G['Hips'] for k in('LeftFoot','RightFoot','LeftHand','RightHand','LeftLeg','RightLeg','Head')],1);vel=np.gradient(rel,axis=0)*8;ft=np.concatenate([rel,vel],1);best=(9e9,0,0)
    for a_ in range(int(n*lo),int(n*hi)):
        for p_ in range(*per):
            if a_+p_<n-4:
                e=np.linalg.norm(ft[a_]-ft[a_+p_])
                if e<best[0]:best=(e,a_,p_)
    _,a_,p_=best;spd=(G['Hips'][a_+p_]-G['Hips'][a_])[2]/(p_/120);idx=np.linspace(0,p_,int(round(p_/4))+1);m=len(idx)
    def smp(x):
        w_=(np.arange(p_+1)/p_)[:,None];y=x[a_:a_+p_+1];y=y-(y[-1]-y[0])*(w_-.5);return np.stack([np.interp(idx,np.arange(p_+1),y[:,k]) for k in range(3)],1)
    H=G['Hips'].copy();g0=G['Hips'];G={k:smp(x-g0) for k,x in G.items()};hy=smp(H);print(name,'cycle',p_/120,'s speed',spd,'err',best[0])
    k0=int(np.argmax(G['LeftFoot'][:-1,2]-G['RightFoot'][:-1,2]));rl=lambda x:(lambda y:np.concatenate([y,y[:1]]))(np.roll(x[:-1],-k0,0));G={k:rl(x) for k,x in G.items()};hy=rl(hy)   # phase 0 = left foot forward
    d={'hips':basis(G['LeftUpLeg']-G['RightUpLeg'],G['Spine']-(G['LeftUpLeg']+G['RightUpLeg'])/2)}
    bx=basis(G['LeftArm']-G['RightArm'],G['Neck']-G['Spine']);d['hips']=d['hips'];up=np.array([0,1.,0])
    # remove constant lean differences between skeletons
    def lean(Bm,tl):e=Bm[:,:,1].mean(0);r=swing(np.tile(nz(np.array([0,e[1],e[2]])),(m,1)),np.tile(nz(np.array([0,1,tl])),(m,1)));return r@Bm
    d['hips']=lean(d['hips'],.03);d['chest']=lean(bx,.05 if spd<2 else .2);yaw=Ro.from_matrix(d['chest']).as_rotvec()*.25;hd=Ro.from_rotvec(yaw);d['head']=hd.as_matrix();d['neck']=Ro.from_rotvec(Ro.from_matrix(d['chest']).as_rotvec()*.6).as_matrix()
    for s,L_ in(('L','Left'),('R','Right')):
        D_=lambda a_,b_:G[b_]-G[a_]
        d['uarm'+s]=D_(L_+'Arm',L_+'ForeArm');d['farm'+s]=D_(L_+'ForeArm',L_+'Hand');d['thigh'+s]=D_(L_+'UpLeg',L_+'Leg');d['calf'+s]=D_(L_+'Leg',L_+'Foot');ft_=D_(L_+'Foot',L_+'ToeBase');d['foot'+s]=ft_;d['toe'+s]=nz(D_(L_+'ToeBase',L_+'ToeBase_end'))
    root=np.tile(HD[0],(m,1));root[:,0]+=hy[:,0]-hy[:,0].mean();root[:,1]+=hy[:,1]-hy[:,1].mean()
    return *solve(d,m,root),p_/120,spd
def fk(q,root):
    n=len(q);Rw=[None]*len(BN);Pw=[None]*len(BN)
    for i in range(len(BN)):
        r=Ro.from_quat(q[:,i])
        if PA[i]<0:Rw[i],Pw[i]=r,root
        else:Rw[i]=Rw[PA[i]]*r;Pw[i]=Pw[PA[i]]+Rw[PA[i]].apply(HD[i]-HD[PA[i]])
    return Rw,Pw
def ground(q,root,fly=False):   # keep the lowest sole on the floor
    Rw,Pw=fk(q,root);lows=[]
    for s in'LR':
        for b,pt_ in(('foot',HD[ix['foot'+s]]*np.array([1,0,1])+np.array([0,0,-.045])),('toe',HD[ix['toe'+s]]*np.array([1,0,1])),('toe',HD[ix['toe'+s]]*np.array([1,0,1])+np.array([0,0,.075]))):
            i=ix[b+s];lows.append((Pw[i]+Rw[i].apply(pt_-HD[i]))[:,1])
    lw=np.min(lows,0);r=root.copy()
    if fly:r[:,1]-=np.percentile(lw,12)
    else:r[:,1]-=gaussian_filter1d(lw,1.2,mode='wrap')
    return r
# sign of finger curl: fingertips must approach the palm (toward the body when arms hang)
anim={}
q,r,T_,sp1=clipm(None,.1,.5,(115,150),'07_01');anim['walk']=(q,ground(q,r),T_)
q,r,T_,sp2=clipm(None,.05,.45,(75,105),'09_01');anim['run']=(q,ground(q,r,True),T_)
def pose(n,**k):
    d={}
    for a_ in('hips','chest','neck','head'):d[a_]=Ro.from_euler('yxz',np.broadcast_to(np.array(k.get(a_,(0,0,0)),float),(n,3)),degrees=True).as_matrix()
    for a_,x_ in k.items():
        if a_[-1] in'LR':d[a_]=np.broadcast_to(np.array(x_,float),(n,3)).copy()
    return d
n=121;ph=np.linspace(0,2*np.pi,n);br_=np.sin(ph*2);sw=np.sin(ph);z0=np.zeros(n)
ang=lambda y,x,z:np.stack([y,x,z],1)
d=pose(n,hips=ang(6+1.*sw,z0+1,1.6*sw+1.2),chest=ang(-3+1.5*sw,2-1.1*br_,-1.4*sw-.8),neck=ang(z0,4+.3*br_,z0),head=ang(-4+7*np.sin(ph+.8)*np.exp(-((np.sin(ph/2)-.8)/.5)**2),1+.8*np.sin(ph+1),z0))
for s,sg in(('L',1),('R',-1)):
    e=np.stack([sg*(.20+.008*br_),np.full(n,-1),z0-.07+.01*sw],1);d['uarm'+s]=e;d['farm'+s]=np.stack([sg*(.05+z0),np.full(n,-1.),.27+.01*br_],1);d['hand'+s]=np.stack([-sg*(.04+z0),np.full(n,-1.),.2+z0],1)
    a_=np.array([sg*(.055 if s=='L' else .09),-1,.03 if s=='L' else -.01]);d['thigh'+s]=a_-np.stack([.026*sw+.018,z0,z0],1);d['calf'+s]=np.array([sg*.02,-1,-.05])-np.stack([.026*sw+.018,z0,z0],1);d['foot'+s]=np.tile(rest['foot'+s]*np.array([1,1,1]),(n,1))
q,r=solve(d,n,np.tile(HD[0],(n,1)),(.35,.5));r=r.copy();r[:,0]+=.022*sw+.01;anim['idle']=(q,ground(q,r),8.)
d=pose(2,hips=(0,8,0),chest=(4,12,0),neck=(0,4,0),head=(0,-2,0),uarmL=(.62,-.72,.45),farmL=(.25,-.35,.95),uarmR=(-.66,-.75,-.25),farmR=(-.4,-.75,.6),handL=(.2,-.2,1),handR=(-.3,-.6,.8),thighL=(.08,-.72,.70),calfL=(.02,-.85,-.55),thighR=(-.10,-.98,-.05),calfR=(-.02,-.70,-.72),footL=(.05,-.55,.8),footR=(-.05,-.95,.45));q,r=solve(d,2,np.tile(HD[0],(2,1)),(.4,.5));anim['air']=(q,ground(q,r),.5)
# ---- climbing: hands and feet are solved onto a ledge.  Clip origin: LED below and LFW behind the ledge edge
LED,LFW=1.97,.30
from scipy.interpolate import PchipInterpolator as Pch
ln_=lambda a_,b_:np.linalg.norm(HD[ix[b_]]-HD[ix[a_]])
def ik(A,T,l1,l2,pole):   # directions of the two bones that take A to T, bending toward pole
    v_=T-A;D_=np.linalg.norm(v_,axis=1,keepdims=True);u=v_/np.maximum(D_,1e-6);D_=np.minimum(D_,(l1+l2)*.995);c=np.clip((l1*l1+D_*D_-l2*l2)/(2*l1*D_),-1,1);w_=nz(pole-u*np.sum(pole*u,1,keepdims=True));k_=A+u*l1*c+w_*l1*np.sqrt(1-c*c);return nz(k_-A),nz(A+u*D_-k_)
def ledge(n,hip,hpit,cpit,npit,hands,feet,hdir,fdir,curl=(.9,1.),fw=0.):
    d=pose(n,hips=ang(np.zeros(n),hpit,np.zeros(n)),chest=ang(np.zeros(n),cpit,np.zeros(n)),neck=ang(np.zeros(n),npit,np.zeros(n)),head=ang(np.zeros(n),npit*1.0,np.zeros(n)))
    E=np.array([0,LED,LFW]);root=hip+E;o,_=solve(d,n,root,curl);Rw,Pw=fk(o,root)
    for s in'LR':
        sg=1 if s=='L' else -1
        d['uarm'+s],d['farm'+s]=ik(Pw[ix['uarm'+s]],hands[s]+E,ln_('uarm'+s,'farm'+s),ln_('farm'+s,'hand'+s),np.tile(np.array([sg*.75,-.45,-.45]),(n,1)));d['hand'+s]=hdir
        d['thigh'+s],d['calf'+s]=ik(Pw[ix['thigh'+s]],feet[s]+E,ln_('thigh'+s,'calf'+s),ln_('calf'+s,'foot'+s),np.array([sg*1.,.3,.12])*(1-fw)+np.array([sg*.25,.25,1.])*fw);d['foot'+s]=fdir[s]
    return solve(d,n,root,curl)
def keys(t,ks):K_=np.array(ks,float);return Pch(K_[:,0],K_[:,1:])(t)
n=61;w_=np.linspace(0,2*np.pi,n);c0=lambda *a_:np.tile(np.array(a_,float),(n,1))
def hang(n,w_,hx,hz):
    s1=np.sin(w_);o_=np.zeros(n);hip=np.stack([.012*s1,-1.05+.008*np.cos(w_),-.27+.012*np.sin(w_+1)],1)
    fe={'L':np.stack([.10+.01*s1,o_-1.90,-.17+.02*np.sin(w_+.5)],1),'R':np.stack([-.10+.01*s1,o_-1.80,-.10+.02*np.sin(w_+2)],1)}
    return ledge(n,hip,o_+2,o_-4,o_-9,{k:np.stack([sg*.23+hx[k],hz[k]-.035,o_-.045],1) for k,sg in(('L',1),('R',-1))},fe,c0(0,.75,.65)[:n],{k:np.tile(np.array([0,-.75,.65]),(n,1)) for k in'LR'})
o_=np.zeros(n);q,r=hang(n,w_,{'L':o_,'R':o_},{'L':o_,'R':o_});anim['hang']=(q,r,3.)
# sideways: each hand stays on the ledge while the body travels .32 m, then reaches again
f_=np.linspace(0,1,n);hx={};hz={}
for k,o2 in(('L',0.),('R',.5)):
    g_=(f_+o2)%1;m_=g_<.65;hx[k]=np.where(m_,.10-.32*(.65/1)*(g_/.65),-.108+.208*np.clip((g_-.65)/.35,0,1));hx[k]=gaussian_filter1d(hx[k],1.2,mode='wrap');hz[k]=np.where(m_,0,.07*np.sin(np.pi*np.clip((g_-.65)/.35,0,1)))
q,r=hang(n,w_,hx,hz);anim['shimmy']=(q,r,.8)
n=43;T_=1.4;t=np.linspace(0,T_,n);hp=keys(t,[(0,0,-1.05,-.27),(.22,0,-.88,-.29),(.5,0,-.36,-.27),(.75,0,.04,-.20),(.95,0,.34,-.05),(1.15,0,.62,.07),(1.4,0,.9,.12)]);pt=keys(t,[(0,2,-4,-9),(.25,4,0,-12),(.5,10,12,-8),(.75,26,36,-14),(.95,34,48,-14),(1.15,20,26,-6),(1.4,2,2,0)])
fe={'L':keys(t,[(0,.10,-1.9,-.17),(.25,.10,-1.72,-.13),(.5,.10,-1.2,-.12),(.75,.10,-.80,-.16),(.95,.10,-.38,-.20),(1.08,.10,.14,-.02),(1.2,.10,.09,.10),(1.4,.10,.075,.12)]),'R':keys(t,[(0,-.10,-1.8,-.10),(.25,-.12,-1.32,-.10),(.5,-.12,-1.12,-.12),(.68,-.16,-.45,-.16),(.85,-.16,.14,-.02),(.95,-.13,.08,.10),(1.4,-.10,.075,.12)])}
ha={k:keys(t,[(0,sg*.23,-.035,-.045),(.55,sg*.23,-.03,-.03),(.75,sg*.23,.03,.0),(1.0,sg*.24,.05,.03),(1.15,sg*.27,.42,.12),(1.4,sg*.27,.80,.18)]) for k,sg in(('L',1),('R',-1))}
hd_=nz(keys(t,[(0,0,.75,.65),(.5,0,.5,.8),(.8,0,-.1,1),(1.05,0,-.4,.9),(1.4,0,-1,.2)]));fd={k:nz(keys(t,[(0,0,-.75,.65),(.6,0,-.6,.75),(.95 if k=='R' else 1.12,0,-.45,.9),(1.4,0,-.45,.9)])) for k in'LR'}
q,r=ledge(n,hp,pt[:,0],pt[:,1],pt[:,2],ha,fe,hd_,fd,(.6,.7),np.clip((t-.72)/.3,0,1)[:,None])
qi,ri,_=anim['idle'];b_=np.clip((t-1.1)/.3,0,1);b_=b_*b_*(3-2*b_);r=r*(1-b_[:,None])+(ri[0]+np.array([0,LED,LFW+.12]))*b_[:,None]
qt=np.tile(qi[0],(n,1,1));qt*=np.sign(np.sum(q*qt,-1,keepdims=True)+1e-9);q=q*(1-b_[:,None,None])+qt*b_[:,None,None];q/=np.linalg.norm(q,axis=-1,keepdims=True)
for k in range(1,n):q[k]*=np.sign(np.sum(q[k]*q[k-1],-1,keepdims=True)+1e-9)
anim['climb']=(q,r,T_)
# ---------- glb
buf=bytearray();bv=[];acc=[]
def acs(a_,ct,ty,norm=False,mm=False,tg=None):
    while len(buf)%4:buf.append(0)
    b=dict(buffer=0,byteOffset=len(buf),byteLength=a_.nbytes)
    if tg:b['target']=tg
    bv.append(b);buf.extend(a_.tobytes());e=dict(bufferView=len(bv)-1,componentType=ct,count=len(a_),type=ty)
    if norm:e['normalized']=True
    if mm:e['min'],e['max']=np.atleast_1d(a_.min(0)).tolist(),np.atleast_1d(a_.max(0)).tolist()
    acc.append(e);return len(acc)-1
pr=[];mt=[];tot=0
for m_,(P,N,U,C,w,I,_) in parts.items():
    P,N,U,C,w,I=[np.concatenate(x_) for x_ in(P,N,U,C,w,I)];o=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,o,1);ww/=ww.sum(1,keepdims=True);wb=np.round(ww*255).astype(int);wb[:,0]+=255-wb.sum(1);I=I.astype(np.uint16);tot+=len(I)
    at=dict(POSITION=acs(P.astype(np.float32),5126,'VEC3',mm=True,tg=34962),NORMAL=acs(N.astype(np.float32),5126,'VEC3',tg=34962),TEXCOORD_0=acs((U*np.array([1,1])).astype(np.float32),5126,'VEC2',tg=34962),COLOR_0=acs(np.concatenate([np.clip(C,0,1)*255,np.full((len(C),1),255)],1).astype(np.uint8),5121,'VEC4',True,tg=34962),JOINTS_0=acs(o.astype(np.uint8),5121,'VEC4',tg=34962),WEIGHTS_0=acs(wb.astype(np.uint8),5121,'VEC4',True,tg=34962))
    pr.append(dict(attributes=at,indices=acs(I.ravel(),5123,'SCALAR',tg=34963),material=len(mt)));mt.append(dict(name=m_,doubleSided=m_!='skin'))
nodes=[]
for i,b in enumerate(BN):
    e=dict(name=b,translation=(HD[i]-(HD[PA[i]] if PA[i]>=0 else 0)).tolist());c=[k for k,p in enumerate(PA) if p==i]
    if c:e['children']=c
    nodes.append(e)
ib=np.tile(np.eye(4,dtype=np.float32),(len(BN),1,1));ib[:,3,:3]=-HD;sk_=dict(joints=list(range(len(BN))),inverseBindMatrices=acs(ib.reshape(-1,16),5126,'MAT4'),skeleton=0)
nodes.append(dict(name='corpo',mesh=0,skin=0));an=[]
for n_,(q,r,T_) in anim.items():
    ti=acs(np.linspace(0,T_,len(q)).astype(np.float32),5126,'SCALAR',mm=True);sm=[];chn=[]
    for i in range(len(BN)):sm.append(dict(input=ti,output=acs(q[:,i].astype(np.float32),5126,'VEC4'),interpolation='LINEAR'));chn.append(dict(sampler=len(sm)-1,target=dict(node=i,path='rotation')))
    sm.append(dict(input=ti,output=acs(r.astype(np.float32),5126,'VEC3'),interpolation='LINEAR'));chn.append(dict(sampler=len(sm)-1,target=dict(node=0,path='translation')));an.append(dict(name=n_,samplers=sm,channels=chn))
j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,len(BN)])],nodes=nodes,meshes=[dict(name='corpo',primitives=pr)],skins=[sk_],materials=mt,animations=an,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(buf))])).encode();j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
open(OUT+'/personagem.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf);json.dump(dict(walk=sp1,run=sp2,led=LED,lfw=LFW),open(OUT+'/personagem.json','w'));print('tris',tot,{k:sum(len(x_) for x_ in p[5]) for k,p in parts.items()},len(buf)//1024,'KB')
for n_,src,tl in(('jersey','cotton_jersey',1),('denim','denim_fabric',1)):
    c=cv2.imread(f'{S}/dl/tex/{src}_diff.jpg').astype(np.float32);g_=c.mean(2);g_=g_/g_.mean()
    if n_=='jersey':o=np.dstack([np.clip(g_*225,0,255)]*3)
    else:o=c/c.mean((0,1))*np.array([150,108,78])
    cv2.imwrite(f'{OUT}/tex/{n_}_d.jpg',cv2.resize(np.clip(o,0,255),(512,512),interpolation=3).astype(np.uint8),[1,88]);nn=cv2.imread(f'{S}/dl/tex/{src}_nor.jpg');cv2.imwrite(f'{OUT}/tex/{n_}_n.jpg',cv2.resize(nn,(512,512),interpolation=3),[1,88])
