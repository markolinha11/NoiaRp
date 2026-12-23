"""Drivable car: same shape as the parked ones, wheels apart. Vertex colour = colour, uv = (is paint, roughness)."""
import sys,os,json,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
S,OUT=sys.argv[1:3];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'street.py')).read().split('COL=dict(c=[]')[0]
exec(src)
PAINT=(.4001,.4002,.4003);car(0,0,math.pi,PAINT);wr=.285
RO=dict(gloss=.3,glass=.08,flat=.75,metal=.42);parts={}
def wheel(P):
    P=np.array(P)
    for iy,y in enumerate((1.17,-1.2)):      # front of the car looks to -y here
        for ix,x in enumerate((-1,1)):
            if np.all(np.hypot(P[:,1]-y,P[:,2]-wr)<wr+.003) and np.all(P[:,0]*x>1.62/2-.21):return iy,ix
    return None
for m,t,P,uv,N in g.vl:
    w=wheel(P);k='corpo' if w is None else 'roda' if w==(1,1) else None
    if k is None:continue
    P=np.array(P,float);N=np.array(N,float)
    if k=='roda':P-=V(1.62/2-.09,-1.2,wr)
    ix=[0,1,2] if len(P)==3 else [0,1,2,0,2,3];pt=t==PAINT;d=parts.setdefault(k,[[],[],[],[]])
    d[0].append(P[ix]);d[1].append(N[ix]);d[2].append(np.tile([1. if pt else .95 if t[0]>.3 and m=='gloss' and t[1]<.3 else 0.,RO[m]],(len(ix),1)));d[3].append(np.tile((1,1,1) if pt else t,(len(ix),1)))
    d[2][-1][:,0]=1. if pt else 0.
buf=bytearray();bv=[];acc=[];me=[];no=[]
def add(a,ct,ty,norm=False,tgt=34962,mm=False):
    while len(buf)%4:buf.append(0)
    bv.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=tgt));buf.extend(a.tobytes());d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=ty)
    if norm:d['normalized']=True
    if mm:d['min'],d['max']=a.min(0).tolist(),a.max(0).tolist()
    acc.append(d);return len(acc)-1
sw=lambda v:np.stack([v[:,0],v[:,2],-v[:,1]],1).astype(np.float32)
for k,d in parts.items():
    P,N,U,C_=[np.concatenate(x) for x in d];N/=np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True));A=np.round(np.concatenate([P,N,U,C_],1),4);A,inv=np.unique(A,axis=0,return_inverse=True)
    at=dict(POSITION=add(sw(A[:,:3]),5126,'VEC3',mm=True),NORMAL=add(sw(A[:,3:6]),5126,'VEC3'),TEXCOORD_0=add(A[:,6:8].astype(np.float32),5126,'VEC2'),COLOR_0=add(np.concatenate([A[:,8:11],np.ones((len(A),1))],1).astype(np.float32),5126,'VEC4'))
    me.append(dict(name=k,primitives=[dict(attributes=at,indices=add(inv.ravel().astype(np.uint16),5123,'SCALAR',tgt=34963))]));no.append(dict(name=k,mesh=len(me)-1));print(k,len(A),'verts',len(inv)//3,'tris',sw(A[:,:3]).min(0),sw(A[:,:3]).max(0))
j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(buf))])).encode();j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
open(OUT+'/carro.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf)
