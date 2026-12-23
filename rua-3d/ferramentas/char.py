import numpy as np,json,sys,cv2,struct,math,os
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d
S,OUT=sys.argv[1:3];D=S+'/dl/mh_src/makehuman/data/';rng=np.random.default_rng(5)
MH=S+'/dl/mha/x/usr/share/makehuman/data/'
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

from scipy.spatial import cKDTree
# ---------- blink: base with closed eyelids
vb=v.copy();ax_=v[:,1].copy()
for sd in('left','right'):
    for l in open(D+f'targets/expression/units/caucasian/eye-{sd}-closure.target'):
        if l[0]!='#' and l.strip():i,x,y,z=l.split();vb[int(i)]+=.1*np.array([float(x),float(y),float(z)])
bl=vb-v;v=v+.16*bl;bl=bl*.84
# ---------- pieces fitted on the body (MakeHuman clothes format)
def fitted(f):
    z=np.load(MH+f+'.npz');L=open(MH+f+'.mhclo').read().split('\n');sc=np.ones(3);R_=[];on=0
    for l in L:
        p=l.split()
        if not p or p[0][0]=='#':continue
        if p[0][1:]=='_scale':a,b,d_=int(p[1]),int(p[2]),float(p[3]);k='xyz'.index(p[0][0]);sc[k]=abs(v[a][k]-v[b][k])/(d_)
        elif p[0]=='verts':on=1
        elif on:
            if len(R_)==len(z['coord']):on=0;continue
            if not p[0].isdigit():continue
            R_.append((int(p[0]),0,0,1,0,0,0,0,0) if len(p)==1 else tuple(int(x) for x in p[:3])+tuple(float(x) for x in p[3:9]))
    R_=np.array(R_);ix_=R_[:,:3].astype(int);ww=R_[:,3:6,None];P=(v[ix_]*ww).sum(1)+R_[:,6:9]*sc;Bl=(bl[ix_]*ww).sum(1);Wt=(W[ix_]*ww).sum(1);Wt=np.clip(Wt,0,None);Wt/=Wt.sum(1,keepdims=True)
    f_=z['fvert'].astype(int);u_=z['fuvs'].astype(int);T_=[(f_[k,i],u_[k,i]) for k in range(len(f_)) for t in((0,1,2),(0,2,3)) if t[2]<3 or f_[k,3]!=f_[k,0] for i in t]
    u,inv=np.unique(np.array(T_),axis=0,return_inverse=True);I=inv.reshape(-1,3);I0=u[I][...,0];N=nrm(P,I0);return P[u[:,0]],N[u[:,0]],z['texco'][u[:,1]].astype(float),Wt[u[:,0]],I,Bl[u[:,0]]
# ---------- cloth simulation: garments hang on the real body
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc_=bpy.context.scene
def bob(n,P,I):me=bpy.data.meshes.new(n);me.from_pydata(P[:,[0,2,1]].tolist(),[],I[:,::-1].tolist());me.update();o=bpy.data.objects.new(n,me);sc_.collection.objects.link(o);return o
bI=tri(F['body'])[...,0]
def drape(P,I,pin,col,frames,bend=.12,shrink=0.,dist=.004,press=0.):
    for o in list(sc_.objects):bpy.data.objects.remove(o)
    for k,(cP,cI) in enumerate(col):
        c=bob(f'c{k}',cP,cI);m=c.modifiers.new('c','COLLISION');c.collision.thickness_outer=dist;c.collision.cloth_friction=8;c.collision.damping=.5
    o=bob('g',P,I);o.vertex_groups.new(name='pin').add(np.where(pin)[0].tolist(),1.,'REPLACE');m=o.modifiers.new('cl','CLOTH');q=m.settings;q.quality=8;q.mass=.18;q.pin_stiffness=1.;q.vertex_group_mass='pin';q.tension_stiffness=q.compression_stiffness=18;q.shear_stiffness=8;q.bending_stiffness=bend;q.air_damping=2;q.shrink_min=shrink
    cs=m.collision_settings;cs.distance_min=dist;cs.collision_quality=4;cs.use_self_collision=True;cs.self_distance_min=.003;m.point_cache.frame_start=1;m.point_cache.frame_end=frames;sc_.frame_end=frames
    for f_ in range(1,frames+1):sc_.frame_set(f_)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();Q=np.array([w_.co[:] for w_ in me.vertices])[:,[0,2,1]];print('drape',np.abs(Q-P).max(),np.linalg.norm(Q-P,axis=1).mean());return Q
def outside(P,Pb,Ib,d):   # never let the body show through
    t=BVHTree.FromPolygons(Pb.tolist(),Ib.tolist());o=P.copy()
    for i,p in enumerate(P):
        c,n_,_,dd=t.find_nearest(Vector(p))
        if c is None:continue
        k=(Vector(p)-c).dot(n_)
        if k<d:o[i]=np.array(c+n_*d)
    return o
BN0=nrm(v,bI);bodyP=v+BN0*.001
# shorts: loose, black
fshort=lambda P,w:np.minimum(P[:,1]-(knee-.005),(hip+.055)-P[:,1])
I,P,w,U=clip(TI,fshort(TP,TW),TP,TW,uv);I,P,w,U=compact(I,P,w,U);k_=armW(w)[I].max(1)<.3;I,P,w,U=compact(I[k_],P,w,U);P,w,U,I=sub(P,I,w,U);P,edge=rimsm(P,I);P=lap(P,I,10,edge);P=P+nrm(P,I)*(.0025+.0125*np.clip((hip+.02-P[:,1])/.12,0,1))[:,None];crot=hip-.07
for s,sg in(('L',1),('R',-1)):
    m=(P[:,0]*sg>0.0)&(P[:,1]<crot);A_,Bn=HD[ix['thigh'+s]],HD[ix['calf'+s]];ax_f=lambda p:A_+(Bn-A_)*((p[:,1]-A_[1])/(Bn[1]-A_[1]))[:,None];P[m]=envelope(P[m],ax_f,knee-.02,crot,.99);q_=P[m];c_=ax_f(q_);k_=1+.035*np.clip((crot-q_[:,1])/.3,0,1);q_[:,[0,2]]=c_[:,[0,2]]+(q_-c_)[:,[0,2]]*k_[:,None];q_[:,0]=np.where(q_[:,0]*sg<.004,.004*sg,q_[:,0]);P[m]=q_
P=lap(P,I,8,edge,.5);P,_=rimsm(P,I,6);pin=P[:,1]>hip+.015;P=drape(P,I,pin,[(bodyP,bI)],40,.10);P=outside(P,v,bI,.005);P=lap(P,I,1,edge,.3);P=outside(P,v,bI,.0045)
sx=np.where(P[:,0]>0,1,-1);U=np.stack([np.arctan2(P[:,2],(P[:,0]-sx*HD[ix['thighL']][0]*1.1)*sx)*.095/.14,P[:,1]/.14],1);C=np.tile(np.array([.017,.017,.0185]),(len(P),1));G_short=[P,U,C,w,I];hem=P[:,1].min()
P=P-nrm(P,I)*(.004*np.clip((P[:,1]-hip)/.03,0,1))[:,None];P=outside(P,v,bI,.002);SO=(P.copy(),I.copy());WS=w.copy()
# T-shirt
I,P,w,U=clip(TI,fshirt(TP,TW),TP,TW,uv);I,P,w,U=compact(I,P,w,U);P,w,U,I=sub(P,I,w,U);a=armW(w);P,edge=rimsm(P,I);P=lap(P,I,14,edge);N=nrm(P,I)
P=P+N*np.where(a>.5,.016+.016*np.clip(armt(P),0,1),.014+.020*np.clip((neck-.12-P[:,1])/.3,0,1))[:,None];ch=HD[ix['uarmL']][1]-.07;P=lap(P,I,8,edge,.5);P,_=rimsm(P,I,8)
pin=(np.abs(P[:,0])<.085)&(P[:,1]>neck-.035);m_=(P[:,1]<hip+.10)&(a<.4);P[m_]=outside(P[m_],*SO,.010);P=drape(P,I,pin,[(bodyP,bI),SO],36,.05);P=outside(P,v,bI,.005);P,_=rimsm(P,I,10);P=lap(P,I,1,edge,.3)
sst=lambda e0,e1,q:np.clip((q-e0)/(e1-e0),0,1)**2*(3-2*np.clip((q-e0)/(e1-e0),0,1))
for it in range(7):
    P=outside(P,v,bI,.0045);m_=(P[:,1]<hip+.05)&(a<.4);P[m_]=outside(P[m_],*SO,.006)
    if it in(1,3):
        from scipy.spatial import ConvexHull
        ref=np.concatenate([SO[0],P[a<.4]])
        for y0 in np.arange(hip-.10,hip+.16,.01):
            k=np.where((a<.4)&(np.abs(P[:,1]-y0)<=.0051))[0];h_=ref[np.abs(ref[:,1]-y0)<.012][:,[0,2]]
            if len(k)<1 or len(h_)<8:continue
            H2=ConvexHull(h_).equations;c_=h_.mean(0);d_=P[k][:,[0,2]]-c_;r_=np.linalg.norm(d_,axis=1);d_/=r_[:,None];den=d_@H2[:,:2].T;num=-(H2[:,2]+H2[:,:2]@c_);t_h=np.where(den>1e-6,num/np.maximum(den,1e-6),9).min(1);t_n=np.maximum(r_,r_+(t_h-r_)*.92*(1-sst(hip+.06,hip+.15,y0)));P[k,0]=c_[0]+d_[:,0]*t_n;P[k,2]=c_[1]+d_[:,1]*t_n
    if it<6:q_=((1-sst(hip+.10,hip+.24,P[:,1]))*(a<.4))[:,None];P=P*(1-q_)+lap(P,I,6,edge,.5)*q_;P,_=rimsm(P,I,4);N=nrm(P,I);a=armW(w)
_d,k_=cKDTree(SO[0]).query(P,k=6);ww=1/(_d+.004);ww/=ww.sum(1,keepdims=True);wS=(WS[k_]*ww[...,None]).sum(1);q_=((1-sst(hip+.05,hip+.14,P[:,1]))*(a<.4))[:,None];w=w*(1-q_)+wS*q_
yel=np.array(lin('#d9a728'));grn=np.array(lin('#1f6b43'));C=np.tile(yel,(len(P),1));e_=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u_,c_=np.unique(e_,axis=0,return_counts=True);rim=np.unique(u_[c_==1])
rn=rim[(P[rim,1]>ch)&(np.abs(P[rim,0])<.14)];rs=rim[np.abs(P[rim,0])>.2];dn=cKDTree(P[rn]).query(P)[0];ds=cKDTree(P[rs]).query(P)[0];N=nrm(P,I);f_=np.minimum(dn-.017,ds-.015);q1=clip(I,f_,P,U*5,C,w,N);q2=clip(I,-f_,P+N*.0012,U*5,np.tile(grn,(len(P),1)),w,N);o_=[compact(*q) for q in(q1,q2)]
G_shirt=[np.concatenate([o_[0][k],o_[1][k]]) for k in(1,2,3,4)]+[np.concatenate([o_[0][0],o_[1][0]+len(o_[0][1])])];NS=np.concatenate([o_[0][5],o_[1][5]])
P,I=SO;w=WS;k_=(P[I][...,1].min(1)<hip+.025);G_short[4]=I[k_]
# white mark on the left leg: a curved tick, cut out and laid on the cloth
bz=lambda *c:[np.array(c[0])*(1-t)**3+3*np.array(c[1])*t*(1-t)**2+3*np.array(c[2])*t*t*(1-t)+np.array(c[3])*t**3 for t in np.linspace(0,1,16)[:-1]]
L_=.118
def rs_(c,n):c=np.array(c);d_=np.append(0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1)));t=np.linspace(0,d_[-1],n);return np.stack([np.interp(t,d_,c[:,k]) for k in(0,1)],1)
nu,nv=56,6;ou=rs_(bz((0,.36),(-.11,.06),(.10,-.13),(.30,-.04))+bz((.30,-.04),(.55,.06),(.80,.22),(1.02,.37))+[np.array((1.02,.37))],nu);inn=rs_(bz((0,.36),(.02,.19),(.10,.10),(.27,.125))+bz((.27,.125),(.46,.155),(.72,.26),(1.02,.37))+[np.array((1.02,.37))],nu)
q_=np.concatenate([np.column_stack([(ou*(1-f)+inn*f)*L_,np.zeros(nu)]) for f in np.linspace(0,1,nv)]);tI=np.array([t for a_ in range(nv-1) for b_ in range(nu-1) for k in[a_*nu+b_] for t in((k,k+1,k+nu+1),(k,k+nu+1,k+nu))])
t_=BVHTree.FromPolygons(P.tolist(),I.tolist());A_=HD[ix['thighL']];c0=np.array([A_[0]*1.12,hem+.085,A_[2]]);th0=.30;LP=[];LW=[];LN=[]
for x_,y_,_ in q_:
    th=th0+(x_-L_/2)/.105;d_=np.array([math.sin(th),0,math.cos(th)]);o__=c0+np.array([0,y_-.02,0]);co,n_,k,_d=t_.ray_cast(Vector(o__+d_*.4),Vector(-d_))
    if co is None:raise SystemExit('logo fora do pano')
    f_=I[k];b_=np.linalg.lstsq(np.vstack([P[f_].T,[1,1,1]]),np.append(np.array(co),1),rcond=None)[0].clip(0);b_/=b_.sum();n_=np.array(n_);n_=n_ if n_@d_>0 else -n_;LP.append(np.array(co)+n_*.0026);LW.append(b_@w[f_]);LN.append(n_)
LP,LW,LN=map(np.array,(LP,LW,LN));
if (np.cross(LP[tI[:,1]]-LP[tI[:,0]],LP[tI[:,2]]-LP[tI[:,0]])*LN[tI[:,0]]).sum()<0:tI=tI[:,::-1]
G_logo=[LP,LP[:,:2]*7,np.tile([.80,.80,.78],(len(LP),1)),LW,tI]
# ---------- light that does not reach folds, armpits, neck (stored per vertex)
allP=[G_shirt,G_short];oP=np.concatenate([v]+[g_[0] for g_ in allP]);oI=np.concatenate([bI,G_shirt[4]+len(v),G_short[4]+len(v)+len(G_shirt[0])]);occT=BVHTree.FromPolygons(oP.tolist(),oI.tolist())
sph=np.random.default_rng(2).normal(size=(56,3));sph=nz(sph)
def ao(P,N,reach=.35):
    r=np.zeros(len(P))
    for i,(p,n_) in enumerate(zip(P,N)):
        h_=0;m_=0;o__=Vector(p+n_*.004)
        for d_ in sph:
            d1=d_+n_*1.02;k=np.sqrt(d1@d1)
            if k<1e-3:continue
            m_+=1;h_+=occT.ray_cast(o__,Vector(d1/k),reach)[0] is not None
        r[i]=1-h_/max(1,m_)
    return r
for g_ in(G_shirt,G_short,G_logo):N=nz(NS) if g_ is G_shirt else nrm(g_[0],g_[4]);k=.30+.70*lap(ao(g_[0],N)[:,None],g_[4],2)[:,0];add('cloth',g_[0],N,g_[1],g_[2]*k[:,None],g_[3],g_[4])

# ---------- skin: photographic textures, blended to a brown Brazilian tone
T=tri(F['body']);BI=T[...,0];BNm=nrm(v,BI)
hid=(armW(W)<.3)&(v[:,1]<hip+.03)&(v[:,1]>knee+.075);a_=armW(W);hid|=(a_<=.5)&(v[:,1]>hip-.02)&(v[:,1]<neck-.035)&(np.abs(v[:,0])<.2);hid|=(a_>.5)&(armt(v)<.42)&(v[:,1]<neck);footh=(W[:,ix['footL']]+W[:,ix['footR']]+W[:,ix['toeL']]+W[:,ix['toeR']]>-1)&(v[:,1]<.205)
T=T[~(hid|footh)[T[...,0]].all(1)];key_=T.reshape(-1,2);u,inv=np.unique(key_,axis=0,return_inverse=True);SI=inv.reshape(-1,3);SP,SN,SU,SW,SB=v[u[:,0]],BNm[u[:,0]],vt[u[:,1]],W[u[:,0]],bl[u[:,0]]
R=2048;pm=np.zeros((R,R,3),np.float32);cv=np.zeros((R,R),bool)
for a_ in SI:
    p=SU[a_]*R;lo=np.maximum(np.floor(p.min(0)).astype(int)-1,0);hi=np.minimum(np.ceil(p.max(0)).astype(int)+2,R);X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
    if abs(d)<1e-9:continue
    a0=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d;b0=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d;c0=1-a0-b0;m=(a0>-.08)&(b0>-.08)&(c0>-.08);yy,xx=Y[m].astype(int),X[m].astype(int);pm[yy,xx]=a0[m,None]*SP[a_[0]]+b0[m,None]*SP[a_[1]]+c0[m,None]*SP[a_[2]];cv[yy,xx]=True
rd=lambda f:np.where((q:=cv2.imread(MH+'skins/textures/'+f+'.png')[::-1,:,::-1].astype(np.float32)/255)<=.04045,q/12.92,((q+.055)/1.055)**2.4)
dk,lt=rd('young_darkskinned_male_diffuse'),rd('young_lightskinned_male_diffuse');x,y,z=pm[...,0],pm[...,1],pm[...,2];ss=lambda a,b,q:np.clip((q-a)/(b-a),0,1)**2*(3-2*np.clip((q-a)/(b-a),0,1))
eyeL=np.mean([v[a] for f in F['helper-l-eye'] for a,_ in f],0);eyeR=np.mean([v[a] for f in F['helper-r-eye'] for a,_ in f],0);teeth=np.mean([v[a] for f in F['helper-upper-teeth'] for a,_ in f],0);ey,ez=eyeL[1],eyeL[2];ax=np.abs(x)
tx=np.exp(np.log(dk+.004)*.52+np.log(lt+.004)*.48)-.004;head=(y>neck+.02)&(ax<.13)
noi=lambda n,s:cv2.resize(np.random.default_rng(s).normal(0,1,(n,n)).astype(np.float32),(R,R),interpolation=cv2.INTER_CUBIC)
def mixc(m,c):global tx;tx=tx*(1-m[...,None])+np.array(c)*m[...,None]
# scalp under the hair, sideburns, close beard
hr=(ss(-.004,.014,(ez-.080+.25*np.clip(y-ey,-.05,.1))-z)*ss(-.075,-.045,y-ey)+ss(.050,.062,y-ey)*ss(.0,.014,ez-.025-z)).clip(0,1)*head;ear=(ax>.076)&(y<ey+.015)&(y>ey-.06);hr=hr*(1-ear);mixc((hr*(.80+.10*noi(900,6))).clip(0,.93),lin('#17110e'))
ty=teeth[1];lipm=np.exp(-(ax/.028)**4-((y-(ty-.004))/.0125)**4)*(z>teeth[2]);bd=head*ss(.055,.02,np.abs(y-(ty-.030)))*ss(ez-.110,ez-.085,z)*(1-lipm)*ss(ty+.024,ty+.012,y)+head*np.exp(-((y-(ty+.0125))/.006)**2-(ax/.030)**4)*(z>teeth[2]);bn=(.42+.30*noi(1024,5)+.16*noi(2048,7)).clip(0,1);mixc((bd.clip(0,1)*bn*.62).clip(0,.7),lin('#1c1411'))
mixc((lipm*.22).clip(0,1),lin('#8d4a40'));tx*=(1+.03*noi(1400,3))[...,None]
sock=(y<-9)&cv;rib=.86+.14*np.sin(np.arctan2(z-HD[ix['calfL']][2],ax-HD[ix['footL']][0])*44);tx[sock]=(np.array(lin('#d9d7d0'))*rib[...,None])[sock]
avg=tx[cv&~head&~sock].mean(0);tx[~cv]=avg;tx=np.clip(tx,0,1);sr=np.where(tx<=.0031308,tx*12.92,1.055*tx**(1/2.4)-.055)*255;im=sr.astype(np.uint8)
k=im.copy();k[~cv]=0;kn=cv.astype(np.uint8)
for _ in range(8):d=cv2.dilate(k,np.ones((3,3)));nk=cv2.dilate(kn,np.ones((3,3)));k=np.where(kn[...,None]>0,k,d);kn=nk
k[kn==0]=(np.where(avg<=.0031308,avg*12.92,1.055*avg**(1/2.4)-.055)*255);os.makedirs(OUT+'/tex',exist_ok=True);cv2.imwrite(OUT+'/tex/skin.jpg',k[::-1,:,::-1],[1,86])
g_=cv2.GaussianBlur(cv2.cvtColor(k,cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),.8);g_=g_-cv2.GaussianBlur(g_,(0,0),9);g_=np.clip(g_,-22,22)+4*noi(1024,11)*cv;gx,gy=cv2.Sobel(g_,5,1,0)*.0032,cv2.Sobel(g_,5,0,1)*.0032;n_=nz(np.dstack([-gx,-gy,np.ones_like(gx)]));cv2.imwrite(OUT+'/tex/skin_n.jpg',cv2.resize(((n_*.5+.5)*255).astype(np.uint8)[::-1,:,::-1],(1024,1024),interpolation=3),[1,88])
k=.45+.55*ao(SP,SN);MORPH={};add('skin',SP,SN,SU,np.tile(k[:,None],3),SW,SI);MORPH['skin']=SB
# eyes
e_=cv2.imread(MH+'eyes/materials/brown_eye.png',-1);print('eye tex',e_.shape);cv2.imwrite(OUT+'/tex/olho.jpg',cv2.resize(e_[...,:3],(512,512),interpolation=3),[1,90])
P,N,U,w,I,_=fitted('eyes/low-poly/low-poly');print('eyes y',P[:,1].mean(),ey,'r',P[P[:,0]>0].std(0));add('olho',P,N,U,(1,1,1),w,I)
# hair, brows, lashes share one picture
H_=1024;at=np.zeros((1536,1024,4),np.float32);hd_=cv2.imread(MH+'hair/short01/short01_diffuse.png',-1).astype(np.float32);at[:1024]=cv2.resize(hd_,(1024,1024),interpolation=3);bw=cv2.resize(cv2.imread(MH+'eyebrows/eyebrow012/eyebrow012.png',-1).astype(np.float32),(512,512),interpolation=3);la=cv2.resize(cv2.imread(MH+'eyelashes/eyelashes01/eyelashes01.png',-1).astype(np.float32),(512,512),interpolation=3);at[1024:,:512]=bw;at[1024:,512:]=la
at[-14:,:60]*=1;a_=at[...,3:]/255;c_=at[...,:3];bl_=cv2.GaussianBlur(c_*a_,(0,0),12)/np.maximum(cv2.GaussianBlur(a_,(0,0),12)[...,None],1e-3);at[...,:3]=np.where(a_>.05,c_,np.where(bl_>1,bl_,22));at[...,:3]=at[...,:3]*.95+np.array([6,8,12]);cv2.imwrite(OUT+'/tex/cabelo.webp',np.clip(at,0,255).astype(np.uint8),[64,88])
hm=[]
for f,(ox,oy,sx_,sy_) in(('hair/short01/short01',(0,1/3,1,2/3)),('eyebrows/eyebrow012/eyebrow012',(0,0,.5,1/3)),('eyelashes/eyelashes01/eyelashes01',(.5,0,.5,1/3))):
    P,N,U,w,I,B_=fitted(f)
    if f[0]=='h':cc=np.array([0,ey+.02,P[:,2].mean()]);N=nz(N*.45+nz(P-cc)*.75);k=.55+.45*np.clip((P[:,1]-ey)/.09,0,1)
    else:k=np.ones(len(P));P=P+N*.0004;N=nz(N*.3+np.array([0,.2,1]))
    print(f,len(I),U.min(0),U.max(0));add('cabelo',P,N,U*np.array([sx_,sy_])+np.array([ox,oy]),np.tile(k[:,None],3),w,I);hm.append(B_)
MORPH['cabelo']=np.concatenate(hm)
# sneakers
P,N,U,w,I,_=fitted('clothes/shoes05/shoes05');sh=cv2.imread(MH+'clothes/shoes05/shoes05_diffuse.png')[...,:3];q=sh.astype(np.float32);lil=((q[...,0]-q[...,1]>6)&(q[...,0]-q[...,1]<60)&(np.abs(q[...,2]-q[...,1])<22)&(q.mean(2)>60))[...,None];gr=q.mean(2,keepdims=True);sh=np.where(lil,np.clip(gr*1.35+12,0,238),q).astype(np.uint8);cv2.imwrite(OUT+'/tex/tenis.jpg',cv2.resize(sh,(1024,1024),interpolation=3),[1,86]);print('shoe',P.min(0),P.max(0),sh.shape,len(I));SHY=P[:,1].min();add('tenis',P,N,U,(1,1,1),w,I)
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
    e=np.stack([sg*(.185+.008*br_),np.full(n,-1),z0-.07+.01*sw],1);d['uarm'+s]=e;d['farm'+s]=np.stack([sg*(.05+z0),np.full(n,-1.),.27+.01*br_],1);d['hand'+s]=np.stack([-sg*(.04+z0),np.full(n,-1.),.2+z0],1)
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

# ---------- more recorded movement: free clips, root taken from the recording
def rec(f,a,b,fps=30,curl=(.55,.75),smooth=1.6,loop=False,per=None,flat=False,keepx=False,head=.8,yaw0=None,fit=True):
    G=bvh(f'{S}/dl/cmu/{f}.bvh');l0=lambda i:np.linalg.norm(G['LeftLeg'][i]-G['LeftUpLeg'][i])+np.linalg.norm(G['LeftFoot'][i]-G['LeftLeg'][i]);sc=legL/l0(5);G={k:gaussian_filter1d(x[1:],smooth,axis=0)*sc for k,x in G.items()}
    d0=(G['LeftUpLeg']-G['RightUpLeg'])[a if yaw0 is None else yaw0];ya=math.atan2(-d0[2],d0[0]);Ry=Ro.from_euler('y',-ya);G={k:Ry.apply(x) for k,x in G.items()}
    if per:   # closed loop: the pair of frames that match best
        rel=np.concatenate([G[k]-G['Hips'] for k in('LeftFoot','RightFoot','LeftHand','RightHand','LeftLeg','RightLeg','Head')],1);ft=np.concatenate([rel,np.gradient(rel,axis=0)*6],1);best=min((np.linalg.norm(ft[i]-ft[i+p_]),i,p_) for i in range(a,b-per[0],2) for p_ in range(per[0],min(per[1],b-i),2));_,a,p_=best;b=a+p_;print(f,'loop',best)
    m=max(2,int(round((b-a)/120*fps))+1);t=np.linspace(a,b,m);H={k:np.stack([np.interp(t,np.arange(len(x)),x[:,k_]) for k_ in range(3)],1) for k,x in G.items()}
    if loop:
        q_=(np.arange(m)/(m-1))[:,None];z_=np.clip((q_-.8)/.2,0,1);z_=z_*z_*(3-2*z_);rel={k:x-H['Hips'] for k,x in H.items()};hh=H['Hips'];hh=hh-(hh[-1]-hh[0])*q_;H={k:hh+x*(1-z_)+(x[:1]+0*x)*z_ if per is None else hh+x-(x[-1]-x[0])*(q_-.5) for k,x in rel.items()}
    G=H;root=G['Hips'].copy();root[:,[0,2]]-=root[0,[0,2]]
    if not keepx:root[:,[0,2]]*=0 if flat else 1
    d={'hips':basis(G['LeftUpLeg']-G['RightUpLeg'],G['Spine']-(G['LeftUpLeg']+G['RightUpLeg'])/2),'chest':basis(G['LeftArm']-G['RightArm'],G['Neck']-G['Spine'])}
    hdv=nz(G['Head_end']-G['Neck']);u=d['chest'];hb=basis(u[:,:,0],hdv);tilt=Ro.from_euler('x',-14,degrees=True).as_matrix();hb=hb@tilt;d['head']=hb;d['neck']=Ro.from_matrix(np.stack([(Ro.from_matrix(u[i])*Ro.from_rotvec((Ro.from_matrix(u[i]).inv()*Ro.from_matrix(hb[i])).as_rotvec()*.5)).as_matrix() for i in range(m)])).as_matrix()
    for s,L_ in(('L','Left'),('R','Right')):
        D_=lambda a_,b_:G[b_]-G[a_]
        d['uarm'+s]=D_(L_+'Arm',L_+'ForeArm');d['farm'+s]=D_(L_+'ForeArm',L_+'Hand');d['thigh'+s]=D_(L_+'UpLeg',L_+'Leg');d['calf'+s]=D_(L_+'Leg',L_+'Foot');d['foot'+s]=D_(L_+'Foot',L_+'ToeBase');d['toe'+s]=nz(D_(L_+'ToeBase',L_+'ToeBase_end'));hv=D_(L_+'Hand',L_+'HandIndex1') if L_+'HandIndex1' in G else D_(L_+'Hand',L_+'Hand_end') if L_+'Hand_end' in G else None
        if hv is not None and np.linalg.norm(hv,axis=1).min()>1e-3:d['hand'+s]=nz(hv)*.6+nz(d['farm'+s])*.4
    q,r=solve(d,m,root,curl);Rw,Pw=fk(q,r);low=np.min([solep(Rw,Pw)]+[np.min([Pw[ix[n+s]][:,1]-k for n,k in(('hand',.035),('finb',.02),('farm',.045),('calf',.06))],0) for s in'LR' for _ in(0,)]+[Pw[0][:,1]-.10,Pw[ix['chest']][:,1]-.10,Pw[ix['head']][:,1]-.07],0)
    off=np.median(solep(Rw,Pw)[:max(3,m//20)]) if fit is True else fit;r=r.copy();r[:,1]-=off;lw=low-off;r[:,1]+=gaussian_filter1d(np.maximum(0,-lw),1.2);return q,r,(b-a)/120
def solep(Rw,Pw):
    l_=[]
    for s in'LR':
        for b,p in(('foot',HD[ix['foot'+s]]*np.array([1,0,1])+np.array([0,0,-.045])),('toe',HD[ix['toe'+s]]*np.array([1,0,1])),('toe',HD[ix['toe'+s]]*np.array([1,0,1])+np.array([0,0,.075]))):i=ix[b+s];l_.append((Pw[i]+Rw[i].apply(p-HD[i]))[:,1])
    return np.min(l_,0)
def seam(q):
    for k in range(1,len(q)):q[k]*=np.sign(np.sum(q[k]*q[k-1],-1,keepdims=True)+1e-9)
    return q
def ease(name,a=.0,b=.0,bq=None):   # start and end in the resting pose
    q,r,T_=anim[name];qi,ri,_=anim['idle'];n=len(q);t=np.linspace(0,T_,n)
    for tb,w_ in((a,1-np.clip(t/max(a,1e-6),0,1)),(b,np.clip((t-T_+b)/max(b,1e-6),0,1))):
        if not tb:continue
        w_=w_*w_*(3-2*w_);k=np.tile(qi[0],(n,1,1));k*=np.sign(np.sum(q*k,-1,keepdims=True)+1e-9);q=q*(1-w_[:,None,None])+k*w_[:,None,None];q/=np.linalg.norm(q,axis=-1,keepdims=True);r=r*(1-w_[:,None])+ri[0]*w_[:,None]
    anim[name]=(seam(q),r,T_)
q,r,T_,sp4=clipm(None,.42,.7,(110,240),'136_09');anim['agacha']=(q,ground(q,r),T_)
anim['pulo']=rec('13_11',232,288,60,smooth=2.5,flat=True)
q,r,T_=anim['pulo'];anim['pulo']=(q,ground(q,r),T_)
anim['queda']=rec('13_11',288,360,30,smooth=2.5,flat=True);ease('queda',0,.22)
anim['chute']=rec('11_01',388,500,60,smooth=2,flat=True,yaw0=428);ease('chute',.10,.30)
anim['mortal']=rec('88_01',12,190,60,smooth=1,flat=False);ease('mortal',.08,.35)
anim['acenar']=rec('141_16',2,235,curl=(.12,.12),flat=True);ease('acenar',.2,.25)
anim['dancar']=rec('113_04',30,960,smooth=2);ease('dancar',.25,.3)
anim['salsa']=rec('61_01',380,1300,smooth=2);ease('salsa',.3,.3)
anim['break']=rec('85_14',1150,2790,smooth=1.5,curl=(.3,.35));ease('break',.25,.3)
anim['boxe']=rec('13_17',150,1290,smooth=2,curl=(1.45,1.5));ease('boxe',.25,.3)
anim['polichinelo']=rec('22_16',40,420,smooth=1.5,curl=(.2,.2),flat=True,loop=True,per=(130,200))
anim['alongar']=rec('111_32',2,640,smooth=2.5,flat=True);ease('alongar',.25,.3)
anim['celular']=rec('79_36',20,500,smooth=2.5,curl=(.95,.8),flat=True);ease('celular',.25,.3)
anim['sentar']=rec('114_16',330,1040,smooth=2.5);ease('sentar',.25,0)
def legs(name):
    q,r,T_=anim[name];qi,ri,_=anim['idle'];q=q.copy();m=len(q);k=np.arange(m)%len(qi)
    hw=Ro.from_quat(q[:,0]).as_matrix()
    for b in['hips']+[n+s_ for n in('thigh','calf','foot','toe') for s_ in'LR']:q[:,ix[b]]=qi[0][ix[b]]
    d_=Ro.from_quat(q[:,0]).inv()*Ro.from_matrix(hw);yw=d_.as_rotvec();yw[:,1]*=.5;q[:,ix['spine']]=(Ro.from_rotvec(yw)*Ro.from_quat(q[:,ix['spine']])).as_quat();anim[name]=(seam(q),np.tile(ri[0],(m,1)),T_)
legs('acenar');legs('celular')
def under(name,k0=0):   # keep the figure over its own origin
    q,r,T_=anim[name];r=r.copy();c=gaussian_filter1d(r[:,[0,2]],20,axis=0,mode='nearest');r[:,[0,2]]-=c*.85;anim[name]=(q,r,T_)
for n_ in('dancar','salsa','boxe','break','mortal'):under(n_)
q,r,T_=anim['sentar'];m=61;w_=np.linspace(0,2*np.pi,m);qq=np.tile(q[-1],(m,1,1));rr=np.tile(r[-1],(m,1));br=Ro.from_rotvec(np.stack([.018*np.sin(w_),0*w_,0*w_],1));qq[:,ix['chest']]=(Ro.from_quat(qq[:,ix['chest']])*br).as_quat();lk=Ro.from_rotvec(np.stack([0*w_,.35*np.sin(w_),0*w_],1));qq[:,ix['neck']]=(Ro.from_quat(qq[:,ix['neck']])*lk).as_quat();anim['sentado']=(seam(qq),rr,6.)
qa,ra,Ta=anim['agacha'];d_=ang(z0[:61],z0[:61],z0[:61]);k=int(np.argmin(np.abs(fk(qa,ra)[1][ix['footL']][:,2]-fk(qa,ra)[1][ix['footR']][:,2])));m=61;qq=np.tile(qa[k],(m,1,1));rr=np.tile(ra[k],(m,1));qq[:,ix['chest']]=(Ro.from_quat(qq[:,ix['chest']])*br).as_quat()
for s in'LR':   # both feet flat while waiting
    o=ix['thigh'+s];
anim['agachado']=(seam(qq),rr,4.)
print('fim',{k:np.round(x[1][int(len(x[1])*.8)]-x[1][0],2).tolist() for k,x in anim.items() if k in('mortal','break','alongar','polichinelo','sentar','chute')});print('velocidades',sp1,sp2,sp4,{k:(len(x[0]),round(x[2],2)) for k,x in anim.items()})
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
    if m_ in MORPH:pd=MORPH[m_].astype(np.float32);assert len(pd)==len(P)
    else:pd=np.zeros((len(P),3),np.float32)
    pr.append(dict(targets=[dict(POSITION=acs(pd,5126,'VEC3',mm=True,tg=34962))],attributes=at,indices=acs(I.ravel(),5123,'SCALAR',tg=34963),material=len(mt)));mt.append(dict(name=m_,doubleSided=m_ in('cloth','cabelo')))
nodes=[]
for i,b in enumerate(BN):
    e=dict(name=b,translation=(HD[i]-(HD[PA[i]] if PA[i]>=0 else 0)).tolist());c=[k for k,p in enumerate(PA) if p==i]
    if c:e['children']=c
    nodes.append(e)
ib=np.tile(np.eye(4,dtype=np.float32),(len(BN),1,1));ib[:,3,:3]=-HD;sk_=dict(joints=list(range(len(BN))),inverseBindMatrices=acs(ib.reshape(-1,16),5126,'MAT4'),skeleton=0)
nodes.append(dict(name='corpo',mesh=0,skin=0));an=[]
for n_,(q,r,T_) in anim.items():
    ti=acs(np.linspace(0,T_,len(q)).astype(np.float32),5126,'SCALAR',mm=True);sm=[];chn=[]
    for i in range(len(BN)):sm.append(dict(input=ti,output=acs(np.round(np.clip(q[:,i],-1,1)*32767).astype(np.int16),5122,'VEC4',True),interpolation='LINEAR'));chn.append(dict(sampler=len(sm)-1,target=dict(node=i,path='rotation')))
    sm.append(dict(input=ti,output=acs(r.astype(np.float32),5126,'VEC3'),interpolation='LINEAR'));chn.append(dict(sampler=len(sm)-1,target=dict(node=0,path='translation')));an.append(dict(name=n_,samplers=sm,channels=chn))
j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0,len(BN)])],nodes=nodes,meshes=[dict(name='corpo',primitives=pr,weights=[0])],skins=[sk_],materials=mt,animations=an,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(buf))])).encode();j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
open(OUT+'/personagem.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf);json.dump(dict(walk=sp1,run=sp2,agacha=sp4,led=LED,lfw=LFW),open(OUT+'/personagem.json','w'));print('tris',tot,{k:sum(len(x_) for x_ in p[5]) for k,p in parts.items()},len(buf)//1024,'KB')
