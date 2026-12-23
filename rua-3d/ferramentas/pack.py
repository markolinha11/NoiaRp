import numpy as np,pickle,cv2,json,sys,struct,shutil,os,math
S,Q,OUT,T_=sys.argv[1:5];b=np.load(S+f'/out/bake_{Q}_{T_}.npz');sc=pickle.load(open(S+f'/out/scene_{Q}_{T_}.pkl','rb'));LMS,PS=sc['LMS'],sc['PS'];R=np.random.default_rng(3)
SUNC=np.array([1.,.56,.235])*9.;ENC=5.
def noise(f,seed,oct=4):
    r=np.random.default_rng(seed);o=np.zeros((2048,2048),np.float32);a=1;t=0
    for i in range(oct):n=min(2048,f*2**i);q=r.random((n,n)).astype(np.float32);q=np.pad(q,((0,1),(0,1)),'wrap');o+=a*cv2.resize(q,(2048,2048),interpolation=cv2.INTER_CUBIC);t+=a;a*=.55
    o/=t;return np.clip((o-o.mean())/o.std()*.2+.5,0,1)
N1,N2,N3=noise(24,1),noise(90,2),noise(10,5)
def smp(N,x,y,s):return cv2.remap(N,((x*s*2048)%2047).astype(np.float32),((y*s*2048)%2047).astype(np.float32),1)
G=np.ones((LMS,LMS),np.float32);D=np.zeros((LMS,LMS),np.float32)
for q,(w,h),rt,(x,y) in zip(sc['isl'],sc['sz'],sc['rot'],sc['pos']):
    k=q['kind']
    if k in('far','under','in'):continue
    a=(np.arange(-1,w+1)/max(1,w-1));c=(np.arange(-1,h+1)/max(1,h-1));A,B_=np.meshgrid(a,c)
    if rt:A,B_=B_,A
    A=A*q['w'];B_=B_*q['h'];P=q['o'][None,None]+A[...,None]*q['a']+B_[...,None]*q['b'];X,Y,Z=P[...,0],P[...,1],P[...,2];H=X+Y
    if k=='wall':
        n=smp(N1,H,Z,.05);n2=smp(N2,H,Z,.06);st=smp(N2,H,Z*.06,.11);top=q['o'][2]+q['h']
        g=1-.20*np.clip(n-.45,0,1)*2;g*=1-.62*np.clip(st-.45,0,1)*2.2*np.exp(-np.clip(top-Z,0,9)/.75);g*=1-.42*np.exp(-np.clip(Z-.1,0,9)/.22)*(.4+n2);d=.75*np.exp(-np.clip(Z-.12,0,9)/.30)*np.clip(n2*1.7-.25,0,1)+.12*np.clip(n-.5,0,1)
    elif k=='road':
        ax=np.abs(X);n=smp(N1,X,Y,.045);n2=smp(N2,X,Y,.05);n3=smp(N3,X,Y,.03);g=.93+.32*(n3-.5)+.3*(n-.5)
        for c0,w0,s0 in((.85,.32,.10),(2.35,.32,.10)):g+=s0*np.exp(-((ax-c0)/w0)**2)
        g-=.22*np.exp(-((ax-1.6)/.28)**2)*(n2+.1);g=np.where(n2>.80,g*.72,g);d=.55*np.clip((ax-2.55)/.75,0,1)**1.5*(n2+.2)+.10*n3
    elif k in('walk','gutter','curb'):
        n=smp(N1,X,Y,.06);n2=smp(N2,X,Y,.07);g=.98+.45*(n-.5);wl=np.abs(6.3-np.abs(X));g*=1-.38*np.exp(-wl/.14)*(n2+.3)
        if k=='gutter':g*=.80-.35*np.clip(n2-.4,0,1);d=.65*n
        elif k=='curb':d=.35*n2;g*=.9
        else:d=.35*np.clip(n2-.35,0,1)*1.6*np.exp(-(np.abs(X)-3.9)/1.2)+.4*np.exp(-wl/.2)*n2
    else:
        n=smp(N1,X,Y,.06);g=1-.5*np.clip(n-.4,0,1);d=np.zeros_like(g)
    y0,x0=y-1,x-1;G[y0:y0+h+2,x0:x0+w+2]=g;D[y0:y0+h+2,x0:x0+w+2]=d
    if k=='road':  # cracks, continuous walkers in island space (drawn in texels)
        pts=G[y0:y0+h+2,x0:x0+w+2].copy();sx=w/(q['h'] if rt else q['w'])
        for _ in range(7 if q['dens']>.5 else 3):
            an0=R.choice([0,math.pi/2],p=[.35,.65])+R.normal(0,.12);p=np.array([R.uniform(0,w),R.uniform(0,h)]);v=[p.copy()]
            if rt:an0=math.pi/2-an0
            for _ in range(int(R.uniform(25,90))):an=an0+R.normal(0,.55);p=p+np.array([math.cos(an),math.sin(an)])*sx*.05;v.append(p.copy())
            ov=pts.copy();cv2.polylines(ov,[(np.array(v)*8).astype(np.int32)],False,.38,1,cv2.LINE_AA,3);pts=pts*.35+ov*.65
        G[y0:y0+h+2,x0:x0+w+2]=pts
def den(a,it):   # edge aware, in sqrt space
    a=np.sqrt(np.clip(a,0,None)).astype(np.float32)
    for s,c in it:a=cv2.bilateralFilter(a,0,c,s)
    return a*a
Ls=np.sqrt(np.clip(b['Lsky'],0,None)).astype(np.float32)
for q,(w,h),(x,y) in zip(sc['isl'],sc['sz'],sc['pos']):   # rooms: lamp light is smooth, remove speckles
    if q.get('kind')=='in' and min(w,h)>16:
        t=(slice(y//2,(y+h+1)//2),slice(x//2,(x+w+1)//2));a=Ls[t].copy();a=cv2.medianBlur(cv2.medianBlur(a,5),5)
        for c in(.3,.2):a=cv2.bilateralFilter(a,0,c,3.2)
        Ls[t]=a
b_sky=Ls*Ls
ind=den(b_sky,[(1.6,.10),(1.2,.06)])+den(b['Lbounce'],[(2.2,.12),(1.6,.08)])*SUNC
e8=lambda v:np.clip(np.sqrt(np.clip(v/ENC,0,1))*255+.5,0,255).astype(np.uint8)
os.makedirs(OUT+'/tex',exist_ok=True)
fl=lambda a:np.ascontiguousarray(a[::1])   # row 0 = v 0  (texture.flipY = false)
cv2.imwrite(OUT+'/tex/lm_ind_'+T_+'.webp',fl(e8(ind)[...,::-1]),[cv2.IMWRITE_WEBP_QUALITY,95])
sun=cv2.GaussianBlur(b['Lsun'].astype(np.float32),(0,0),.55)
cv2.imwrite(OUT+'/tex/lm_mask_'+T_+'.webp',fl(np.dstack([np.clip(D,0,1)*255,np.clip(G*.72,0,1)*255,np.clip(sun,0,1)*255]).astype(np.uint8)),[cv2.IMWRITE_WEBP_QUALITY,93])
Pi=e8(b['Psky']+b['Pbounce']*SUNC).reshape(-1,3);Ps=(np.clip(b['Psun'],0,1)*255).astype(np.uint8).ravel()
gx_,gy_,fx_,fy_,nh=b['gs']
A=(b['Asky']+b['Abounce']*SUNC).reshape(5,nh,gx_,gy_,3);Bs=b['Bsun'].reshape(nh,fx_,fy_);bad=~b['Aok']
def fill(a,bad):
    a=a.copy();bd=bad.copy()
    for _ in range(4):
        for ax,sh in((1,1),(1,-1),(2,1),(2,-1),(0,-1),(0,1)):
            sb=np.roll(bd,sh,ax);sa=np.roll(a,sh,ax);m=bd&~sb;a[m]=sa[m];bd=bd&~m
    return a
side=fill(A[1:].mean(0),bad);up=fill(A[0],bad);ims=[]
for k in range(nh):ims.append(np.hstack([cv2.resize(e8(side[k])[...,::-1],(fy_,fx_),interpolation=1),cv2.resize(e8(up[k])[...,::-1],(fy_,fx_),interpolation=1),np.repeat((np.clip(Bs[k],0,1)*255).astype(np.uint8)[...,None],3,2)]))
cv2.imwrite(OUT+'/tex/ar_'+T_+'.webp',np.vstack(ims),[cv2.IMWRITE_WEBP_QUALITY,90]);print('ar',np.vstack(ims).shape,'bad',bad.mean())
# ---- glb
buf=bytearray();bv=[];acc=[]
def add(a,ct,ty,norm=False,tgt=34962,mm=False):
    while len(buf)%4:buf.append(0)
    bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=tgt));buf.extend(a.tobytes());d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
    if norm:d['normalized']=True
    if mm:d['min'],d['max']=a.min(0).tolist(),a.max(0).tolist()
    acc.append(d);return len(acc)-1
sw=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1);i8=lambda n:np.concatenate([np.round(np.clip(n,-1,1)*127),np.zeros((len(n),1))],1).astype(np.int8);u8=lambda t:np.concatenate([np.clip(t,0,1)*255,np.full((len(t),1),255)],1).astype(np.uint8)
meshes,nodes,mats=[],[],[];tri=0;o=0
for kind,D_ in(('L',sc['LM']),('V',sc['VL'])):
    for m,d in D_.items():
        n=len(d['P']);at=dict(POSITION=add(sw(d['P']).astype(np.float32),5126,'VEC3',mm=True),NORMAL=add(i8(sw(d['N'])),5120,'VEC4',True),TEXCOORD_0=add(d['U'].astype(np.float32),5126,'VEC2'),COLOR_0=add(u8(d['T']),5121,'VEC4',True))
        acc[at['NORMAL']]['type']='VEC3';bv[acc[at['NORMAL']]['bufferView']]['byteStride']=4
        if kind=='L':at['TEXCOORD_1']=add((d['L']*65535).astype(np.uint16),5123,'VEC2',True)
        else:at['_LIGHT']=add(np.concatenate([Pi[o:o+n],Ps[o:o+n,None]],1),5121,'VEC4',True);o+=n
        I=d['I'].astype(np.uint32);tri+=len(I)//3;I=I.astype(np.uint16) if n<65536 else I;ix=add(I,5123 if n<65536 else 5125,'SCALAR',tgt=34963)
        mats.append(dict(name=f'{kind}_{m}'));meshes.append(dict(name=f'{kind}_{m}',primitives=[dict(attributes=at,indices=ix,material=len(mats)-1)]));nodes.append(dict(name=f'{kind}_{m}',mesh=len(meshes)-1))
j=json.dumps(dict(asset=dict(version='2.0',generator='rua-brasileira'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(buf))])).encode();j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
open(OUT+'/rua_'+T_+'.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf)
for f in os.listdir(S+'/out/tex'):shutil.copy(S+'/out/tex/'+f,OUT+'/tex/'+f)
im=cv2.imread(S+'/out/foliage.png',-1);cv2.imwrite(OUT+'/tex/leaf_d.webp',im,[cv2.IMWRITE_WEBP_QUALITY,90]);shutil.copy(S+'/out/env.hdr',OUT+'/env.hdr');shutil.copy(S+'/out/cidade.json',OUT+'/cidade.json');cv2.imwrite(OUT+'/tex/bola.jpg',cv2.resize(cv2.imread(S+'/dl/mod/football/textures/football_diff_1k.jpg'),(256,256),interpolation=3))
s=sc['SUN'];json.dump(dict(g0=b['g0'].tolist(),h=int(nh)),open(OUT+'/ar_'+T_+'.json','w'));json.dump(dict(sun=[s[0],s[2],-s[1]],sunColor=(SUNC*math.pi).tolist(),enc=ENC),open(OUT+'/scene.json','w'));print(T_,'tris',tri,'draws',len(meshes))
