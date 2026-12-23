"""Mesh builder. Two groups: LM (big flat surfaces, lightmapped islands) and VL (details, light stored per vertex)."""
import numpy as np, math
R=np.random.default_rng(11)
V=lambda *a:np.array(a,float)
def nz(v): return v/max(1e-9,np.linalg.norm(v))
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
TILE=dict(asphalt=3.2,asphalt2=3,cement=3,concrete=2.4,plaster=2.6,worn=3,brick=2.45,roof=4.2,fibro=1.9,rust=2.2,dirt=3.5,sand=2.2,facade=1.5,floor=2.4,grass=3,grama=3.2,mato=3.2,placa=1,ramos=1,grade=1,metal=1.6,flat=1,gloss=1,glass=1,bark=1.2,wood=1.5,leaf=1)
class Geo:
    def __init__(s):
        s.lm=[];s.isl=[];s.vl=[];s.ph=[]
    # ---- lightmapped plane, optionally with rectangular holes
    def plane(s,o,a,b,w,h,n,mat,tint=(1,1,1),holes=(),dens=1.,cuts=(),kind='wall',rot=False):
        o,a,b,n=map(lambda x:np.array(x,float),(o,a,b,n));flip=np.dot(np.cross(a,b),n)<0
        k=len(s.isl);s.isl.append(dict(o=o,a=a,b=b,w=w,h=h,dens=dens,kind=kind,n=n))
        xs=sorted({0.,w,*[min(max(x,0),w) for q in holes for x in q[:2]],*cuts});ys=sorted({0.,h,*[min(max(y,0),h) for q in holes for y in q[2:]]})
        t=TILE[mat];off=R.random(2)*(1 if mat not in('brick','facade','roof') else 0)
        for x0,x1 in zip(xs,xs[1:]):
            for y0,y1 in zip(ys,ys[1:]):
                cx,cy=(x0+x1)/2,(y0+y1)/2
                if x1-x0<1e-4 or y1-y0<1e-4 or any(q[0]<cx<q[1] and q[2]<cy<q[3] for q in holes):continue
                P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
                if flip:P=P[::-1]
                uv=[((y/t+off[1],x/t+off[0]) if rot else (x/t+off[0],y/t+off[1])) for x,y in P]
                s.lm.append((mat,tint,k,[o+a*x+b*y for x,y in P],uv,P,n))
    def lbox(s,lo,hi,mat,tint=(1,1,1),f='xXyYZ',dens=1.,top=None,toptint=None,kind='wall'):
        lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float);d=hi-lo;X,Y,Z=np.eye(3)
        if 'x' in f:s.plane(lo,Y,Z,d[1],d[2],-X,mat,tint,dens=dens,kind=kind)
        if 'X' in f:s.plane(V(hi[0],lo[1],lo[2]),Y,Z,d[1],d[2],X,mat,tint,dens=dens,kind=kind)
        if 'y' in f:s.plane(lo,X,Z,d[0],d[2],-Y,mat,tint,dens=dens,kind=kind)
        if 'Y' in f:s.plane(V(lo[0],hi[1],lo[2]),X,Z,d[0],d[2],Y,mat,tint,dens=dens,kind=kind)
        if 'Z' in f:s.plane(V(lo[0],lo[1],hi[2]),X,Y,d[0],d[1],Z,top or mat,toptint or tint,dens=dens,kind='top')
        if 'z' in f:s.plane(lo,X,Y,d[0],d[1],-Z,mat,tint,dens=dens,kind='under')
    # ---- vertex-lit
    def poly(s,P,mat,tint=(1,1,1),N=None,uv=None,hint=None,card=False):
        P=[np.array(p,float) for p in P];n=nz(np.cross(P[1]-P[0],P[2]-P[0]))
        if np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))<1e-12 and len(P)>3:n=nz(np.cross(P[2]-P[0],P[3]-P[0]))
        if hint is not None and np.dot(n,hint)<0:
            P=P[::-1];n=-n;uv=uv[::-1] if uv else uv;N=N[::-1] if N is not None else N
        if uv is None:
            t=TILE[mat];ax=int(np.argmax(np.abs(n)));i,j=[(1,2),(0,2),(0,1)][ax];uv=[(p[i]/t,p[j]/t) for p in P]
        s.vl.append((mat,tint,P,uv,N if N is not None else [n]*len(P)))
    def box(s,lo,hi,mat,tint=(1,1,1),f='xXyYzZ',seg=0,rot=None,org=None):
        lo,hi=np.minimum(lo,hi).astype(float),np.maximum(lo,hi).astype(float);d=hi-lo
        T=(lambda p:p) if rot is None else (lambda p:org+rot@(p-org))
        for ax in range(3):
            i,j=[k for k in range(3) if k!=ax]
            for sg,c in((0,'xyz'[ax]),(1,'XYZ'[ax])):
                if c not in f:continue
                n=np.zeros(3);n[ax]=1 if sg else -1;nn=n if rot is None else rot@n
                ni=max(1,int(d[i]/seg)) if seg else 1;nj=max(1,int(d[j]/seg)) if seg else 1
                for a in range(ni):
                    for b in range(nj):
                        P=[]
                        for u,w in((a,b),(a+1,b),(a+1,b+1),(a,b+1)):
                            p=lo.copy();p[ax]=hi[ax] if sg else lo[ax];p[i]=lo[i]+d[i]*u/ni;p[j]=lo[j]+d[j]*w/nj;P.append(T(p))
                        s.poly(P,mat,tint,hint=nn)
    def tube(s,pts,r,mat,tint=(1,1,1),k=6,cap=False):
        pts=[np.array(p,float) for p in pts];rs=r if hasattr(r,'__len__') else [r]*len(pts);rings=[];ln=0;ls=[]
        up=None
        for i,p in enumerate(pts):
            d=nz(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
            if up is None: up=V(0,0,1) if abs(d[2])<.9 else V(1,0,0)
            x=nz(np.cross(up,d));y=np.cross(d,x);up=y if abs(d[2])<.9 else up
            if i:ln+=np.linalg.norm(p-pts[i-1])
            ls.append(ln);rings.append([(p+rs[i]*(math.cos(q)*x+math.sin(q)*y),math.cos(q)*x+math.sin(q)*y) for q in np.linspace(0,2*math.pi,k,endpoint=False)])
        t=TILE[mat]
        for i in range(len(pts)-1):
            for j in range(k):
                a,b,c,d=rings[i][j],rings[i][(j+1)%k],rings[i+1][(j+1)%k],rings[i+1][j]
                uv=[(j/k*.5,ls[i]/t),((j+1)/k*.5,ls[i]/t),((j+1)/k*.5,ls[i+1]/t),(j/k*.5,ls[i+1]/t)]
                s.poly([a[0],b[0],c[0],d[0]],mat,tint,[a[1],b[1],c[1],d[1]],uv,hint=a[1]+b[1]+c[1]+d[1])
        if cap:
            for e,g in((0,pts[0]-pts[1]),(-1,pts[-1]-pts[-2])):
                q=[p for p,_ in rings[e]]
                for j in range(1,k-1): s.poly([q[0],q[j],q[j+1]],mat,tint,hint=g)
    def lathe(s,o,ax,prof,mat,tint=(1,1,1),k=20,smooth=True):
        """prof: list of (r,h) along ax"""
        o=np.array(o,float);ax=nz(np.array(ax,float));x=nz(np.cross(ax,V(0,0,1) if abs(ax[2])<.9 else V(1,0,0)));y=np.cross(ax,x)
        for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
            sl=nz(V(h1-h0,-(r1-r0),0))
            for j in range(k):
                q0,q1=2*math.pi*j/k,2*math.pi*(j+1)/k;d0=math.cos(q0)*x+math.sin(q0)*y;d1=math.cos(q1)*x+math.sin(q1)*y
                P=[o+d0*r0+ax*h0,o+d1*r0+ax*h0,o+d1*r1+ax*h1,o+d0*r1+ax*h1];N=[nz(d*sl[0]+ax*sl[1]) for d in(d0,d1,d1,d0)]
                if r1<1e-5:P,N=P[:3],N[:3]
                elif r0<1e-5:P,N=[P[0],P[2],P[3]],[N[0],N[2],N[3]]
                s.poly(P,mat,tint,N if smooth else None,hint=N[0]+N[1])
    def card(s,p,up,side,h,w,cell,N,tint=(1,1,1),bend=0.,flip=False):
        """foliage quad pair with a slight fold; root at p"""
        cx,cy=cell%4,cell//4;e=.006;u0,u1=(cx+e)/4,(cx+1-e)/4;v0,v1=(1-cy+e)/2,(2-cy-e)/2
        if flip:u0,u1=u1,u0
        up,side=nz(up),nz(side);f=np.cross(side,up);m=(u0+u1)/2
        q=[p-side*w/2-f*bend*w,p,p+side*w/2-f*bend*w];t=[a+up*h for a in q];U=[u0,m,u1]
        for i in(0,1): s.vl.append(('leaf',tint,[q[i],q[i+1],t[i+1],t[i]],[(U[i],v0),(U[i+1],v0),(U[i+1],v1),(U[i],v1)],[nz(N+side*(d)*.35+up*g*.25) for d,g in((i-1,0),(i,0),(i,1),(i-1,1))]))
def sag(a,b,s,n=10):
    a,b=np.array(a,float),np.array(b,float);return [a+(b-a)*t-V(0,0,4*s*t*(1-t)) for t in np.linspace(0,1,n+1)]
def rotz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c.real]])

_ks=np.arange(-960,261,10.);_sl=np.interp(_ks,[-960,-820,-720,-600,-500,-400,-320,-240,-170,-110,-60,-30,10,45,75,95,120,170,200],[0,0,-.009,.011,.006,-.007,.0,-.006,.012,.02,.012,.004,.012,.03,.026,-.004,-.04,-.05,-.01]);_h=np.concatenate([[0],np.cumsum((_sl[1:]+_sl[:-1])/2*10)]);_h-=np.interp(0,_ks,_h)
def hill(y):return np.interp(y,_ks,_h)
