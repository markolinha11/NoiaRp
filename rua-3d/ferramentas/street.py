import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geo import *
S=sys.argv[1];g=Geo();SECT=[]
W0,WC,WL=3.3,3.75,6.3     # gutter, curb, wall line
Y0,Y1=-20,130
X,Y,Z=np.eye(3)
def hill(y):
    ks=np.arange(-50,171,10.);sl=np.interp(ks,[-30,10,45,75,95,120,170],[.004,.012,.03,.026,-.004,-.04,-.05]);h=np.concatenate([[0],np.cumsum((sl[1:]+sl[:-1])/2*10)]);h-=np.interp(0,ks,h)
    return np.interp(y,ks,h)
C=dict(bege='#d8c6a6',areia='#cbb89a',branco='#ece8de',gelo='#dedbd2',terra='#b9785a',ocre='#d3a55c',verde='#a9b89a',azul='#9fb6c4',rosa='#d9a796',cinza='#a5a39e',salmao='#d99c7c',amarelo='#e3c67e',creme='#e8d9b5')
C={k:srgb(v) for k,v in C.items()}
def F(s,y0):  # local frame of a lot: u along street, v into the lot, z up
    return lambda u,v,z=0.:V(s*(WL+v),y0+u,z)
SOL=[];ST=dict(no=0,open=0);KIND={}
def sol(s,y0,u0,u1,v0,v1,z0,z1,*g):
    if not ST['no']:a,b=sorted((s*(WL+v0),s*(WL+v1)));SOL.append([a,b,y0+min(u0,u1),y0+max(u0,u1),z0,z1,*g])
class Keep:   # extra pieces must not disturb the random stream of the approved street
    def __enter__(k):k.s=R.bit_generator.state
    def __exit__(k,*a):R.bit_generator.state=k.s
def split(a0,a1,z0,z1,holes):   # solid parts of a wall with openings
    o=[];u=a0
    for a,b,c,e in sorted(holes):
        if a>u:o.append((u,a,z0,z1))
        if c>z0+.02:o.append((a,b,z0,c))
        if e<z1-.02:o.append((a,b,e,z1))
        u=b
    if u<a1:o.append((u,a1,z0,z1))
    return o
def light_dens(y): return 1. if y<28 else .62 if y<55 else .34 if y<90 else .2

def wall(s,y0,u0,u1,v,z0,z1,mat,tint,holes=(),th=.15,d=1.,back=True,reveal=True,cap=None):
    p=F(s,y0);n=-s*X
    for a,b,c,e in split(u0,u1,z0,z1,holes) if ST['open'] else ((u0,u1,z0,z1),):sol(s,y0,a,b,v,v+th,c,e+(.05 if cap is not None and e==z1 else 0))
    H=[(a-u0,b-u0,c-z0,e-z0) for a,b,c,e in holes]
    g.plane(p(u0,v,z0),Y,Z,u1-u0,z1-z0,n,mat,tint,H,d)
    if back:g.plane(p(u0,v+th,z0),Y,Z,u1-u0,z1-z0,-n,mat,tint,H,d*.4)
    for a,b,c,e in holes if reveal else ():
        for o,ax,ln,nn in((p(a,v,c),Z,e-c,Y),(p(b,v,c),Z,e-c,-Y),(p(a,v,c),Y,b-a,Z),(p(a,v,e),Y,b-a,-Z)):
            if nn is Z and c<=z0+.01:continue
            if abs(nn[2])>0 and e>=z1-.01 and nn[2]<0:continue
            g.plane(o,ax,s*X,ln,th,nn,mat,tint,dens=d*.6)
    if cap is not None:   # rufo / pingadeira on top
        cs=[(u0,u1)];
        for a,b,c,e in holes:
            if e>=z1-.01: cs=[q for k0,k1 in cs for q in((k0,min(a,k1)),(max(b,k0),k1)) if q[1]-q[0]>.02]
        for a,b in cs:g.lbox(p(a,v-.03,z1),p(b,v+th+.03,z1+.05),'concrete',cap,dens=d*.6,f='xXyYZz')
def window(s,y0,a,b,c,e,v,col,bars=False,panes=2,lit=False,glass=True):
    p=F(s,y0);r=v+.09
    if glass:g.box(p(a,r+.03,c),p(b,r+.035,e),'glass',(.02,.025,.03) if not lit else (.9,.5,.2),f='x' if s>0 else 'X')
    w=.045
    for q in(((a,c),(b,c+w)),((a,e-w),(b,e)),((a,c),(a+w,e)),((b-w,c),(b,e))): g.box(p(q[0][0],r-.02,q[0][1]),p(q[1][0],r+.03,q[1][1]),'metal',col)
    for i in range(1,panes): u=a+(b-a)*i/panes;g.box(p(u-.03,r-.01,c),p(u+.03,r+.03,e),'metal',col)
    g.box(p(a-.06,v-.05,c-.06),p(b+.06,v+.1,c),'concrete',(.62,.6,.56))
    if bars:
        n=int((b-a)/.13)
        for i in range(1,n):u=a+(b-a)*i/n;g.box(p(u-.007,v-.01,c),p(u+.007,v+.004,e),'metal',col,f='xXyY')
        for zz in(c+.2,(c+e)/2,e-.2):g.box(p(a,v-.014,zz-.012),p(b,v-.004,zz+.012),'metal',col)
def gate(s,y0,a,b,h,kind,col,v=.05,z0=.03,seg=.7):
    p=F(s,y0);fr=.06;f1='xXyYzZ';sol(s,y0,a,b,v-.02,v+.14,z0,h)
    if kind!='bars':g.box(p(a,v+.131,z0),p(b,v+.15,h-.03),'metal',tuple(c*.8 for c in col),f=('X' if s>0 else 'x')+'Z',seg=1.2)
    leaves=max(1,round((b-a)/2.0)) if kind!='bars' else 2
    for i in range(leaves+1):
        u=a+(b-a)*i/leaves;q=.5 if 0<i<leaves else 0;g.box(p(u-fr*q-(fr if i==leaves else 0),v-.01,z0),p(u+fr*(1-q)-(fr if i==leaves else 0),v+.05,h),'metal',col,seg=1.2)
    for zz in(z0,h-fr):g.box(p(a,v-.01,zz),p(b,v+.05,zz+fr),'metal',col,seg=1.)
    if kind=='slat':   # horizontal slats with gaps
        st=.105;n=int((h-z0-.12)/st)
        for i in range(n):
            zz=z0+.075+i*st;m=max(1,int((b-a)/seg))
            for j in range(m):
                u0,u1=a+(b-a)*j/m,a+(b-a)*(j+1)/m
                for P,nn in(([p(u0,v,zz),p(u1,v,zz),p(u1,v,zz+.082),p(u0,v,zz+.082)],-s*X),([p(u0,v,zz+.082),p(u1,v,zz+.082),p(u1,v+.022,zz+.082),p(u0,v+.022,zz+.082)],Z),([p(u0,v,zz),p(u1,v,zz),p(u1,v+.022,zz),p(u0,v+.022,zz)],-Z)):
                    g.poly(P,'metal',col,hint=nn)
        g.box(p(a,v+.12,z0),p(b,v+.13,h-.05),'flat',(.012,.012,.012),f='x' if s>0 else 'X')
    elif kind=='lambril':   # ribbed vertical sheet
        st=.1;n=int((b-a-.1)/st);dv=.022;top=h-.42;zs=[z0+.05,z0+.9,z0+1.7,top]
        for i in range(n):
            u=a+.05+i*(b-a-.1)/n;w=(b-a-.1)/n;pr=[(u,0),(u+w*.12,dv),(u+w*.88,dv),(u+w,0)] if 1 else 0
            pr=[(u,dv),(u+w*.14,0),(u+w*.8,0),(u+w*.94,dv),(u+w,dv)]
            for (q0,r0),(q1,r1) in zip(pr,pr[1:]):
                for z_0,z_1 in zip(zs,zs[1:]):g.poly([p(q0,v+r0,z_0),p(q1,v+r1,z_0),p(q1,v+r1,z_1),p(q0,v+r0,z_1)],'metal',col,hint=-s*X)
        g.box(p(a,v-.01,top),p(b,v+.04,top+.05),'metal',col,seg=1.)
        for i in range(4):zz=top+.09+i*.075;g.box(p(a,v,zz),p(b,v+.02,zz+.04),'metal',col,seg=1.)
        g.box(p(a,v+.12,z0),p(b,v+.13,h-.05),'flat',(.012,.012,.012),f='x' if s>0 else 'X')
    else:              # vertical bars, see-through
        n=int((b-a)/.125)
        for i in range(1,n):u=a+(b-a)*i/n;g.box(p(u-.011,v,z0),p(u+.011,v+.022,h),'metal',col,f='xXyY',seg=1.1)
        for zz in(z0+.55,h-.45):g.box(p(a,v-.004,zz),p(b,v+.028,zz+.04),'metal',col,seg=1.)
        m=int((b-a)/.9);
    g.box(p((a+b)/2+.12,v-.06,1.0),p((a+b)/2+.15,v-.03,1.25),'metal',(.5,.5,.5))
def ramp(s,y0,a,b):  # driveway wedge + concrete apron
    p=F(s,y0);x0=s*WC;x1=s*(W0-.02)
    g.poly([V(x0,y0+a,.155),V(x0,y0+b,.155),V(x1,y0+b-.12,.012),V(x1,y0+a+.12,.012)],'cement',(.72,.7,.66),hint=Z)
    for u,q in((a,.12),(b,-.12)):g.poly([V(x0,y0+u,.155),V(x1,y0+u+q,.012),V(x0,y0+u,0)],'cement',(.7,.68,.64),hint=-np.sign(q)*Y)
def meter(s,y0,u,v=0.,h=1.0):
    p=F(s,y0);g.box(p(u,v-.035,h),p(u+.32,v,h+.46),'metal',(.52,.53,.54));g.box(p(u+.07,v-.04,h+.2),p(u+.25,v-.034,h+.36),'glass',(.03,.04,.04));g.box(p(u-.0,v-.045,h+.46),p(u+.32,v,h+.48),'metal',(.4,.41,.42))
def tank(c,z,r=.62,h=.85,col=(.09,.24,.5)):
    c=V(*c,z);SOL.append([c[0]-r*.85,c[0]+r*.85,c[1]-r*.85,c[1]+r*.85,z,z+h+.15]);g.lathe(c,Z,[(r*.86,0),(r*.9,.05),(r*.94,h*.5),(r*.98,h*.5+.02),(r*1.0,h),(r*1.08,h+.01),(r*1.08,h+.06),(r*.9,h+.13),(r*.4,h+.2),(0,h+.21)],'gloss',col,18)
def fence_wires(s,y0,u0,u1,z,v=.07):
    p=F(s,y0);n=max(2,int((u1-u0)/2.4)+1)
    for i in range(n):u=u0+.1+(u1-u0-.2)*i/(n-1);g.box(p(u-.008,v,z),p(u+.008,v+.016,z+.62),'metal',(.55,.55,.55),f='xXyY')
    for k in range(5):g.tube([p(u0+.1,v-.01,z+.12+k*.115),p(u1-.1,v-.01,z+.12+k*.115)],.0035,'metal',(.6,.6,.6),3)
def aircon(s,y0,u,v,z):g.ph.append(('exterior_aircon_unit','exterior_aircon_unit',F(s,y0)(u,v-.22,z),(-math.pi/2 if s>0 else math.pi/2)+(0),.9))
def gable(s,y0,u0,u1,v0,v1,z,rise,ov=.55,tint=(1,1,1),d=1.,wallmat=None,wt=None):
    """ridge parallel to street"""
    p=F(s,y0);vm=(v0+v1)/2;L=math.hypot(vm-v0,rise);k=(L+ov)/L;sol(s,y0,u0-.35,u1+.35,vm+(v0-vm)*k,vm+(v1-vm)*k,z-.3,z+rise+.05,0,s*(WL+vm),rise/(vm-v0))
    for sd,ve in((-1,v0),(1,v1)):
        e=p(u0-.35,vm+(ve-vm)*k,z+rise-rise*k);r=p(u0-.35,vm,z+rise);b=(r-e);ln=np.linalg.norm(b);b/=ln;n=nz(np.cross(Y,b));n=n if n[2]>0 else -n
        g.plane(e,Y,b,u1-u0+.7,ln,n,'roof',tint,dens=d,kind='top')
        g.plane(e-n*.09,Y,b,u1-u0+.7,ln,-n,'wood',(.5,.36,.25),dens=d*.4,kind='under')
        # scalloped eave: row of tile ends
        m=int((u1-u0+.7)/.21)
        for i in range(m if d>.5 else 0):
            q=e+Y*(i+.5)*(u1-u0+.7)/m
            for h0,h1 in((0,1),(1,2),(2,3)):
                A=lambda t:q+n*(.015+.055*math.sin(t*math.pi/3))-Y*.1*math.cos(t*math.pi/3)-b*.05
                g.poly([A(h0),A(h1),A(h1)+b*.4,A(h0)+b*.4],'roof',tuple(c*R.uniform(.7,1.1) for c in tint),hint=n);g.poly([A(h0),A(h1),A(h1)-n*.02,A(h0)-n*.02],'roof',(.6,.6,.6),hint=-b)
            g.poly([A(0),A(1),A(2),A(3)],'flat',(.03,.02,.015),hint=-b)
        g.box(p(u0-.35,vm+(ve-vm)*k-.02,e[2]-.17),p(u1+.35,vm+(ve-vm)*k+.02,e[2]-.03),'wood',(.42,.28,.18),seg=2)
    m=int((u1-u0+.7)/.38)
    for i in range(m):
        q=p(u0-.35+i*.38,vm,z+rise+.0);g.tube([q,q+Y*.41+Z*.012],[.125,.11],'roof',tuple(c*R.uniform(.75,1.1) for c in tint),7)
    if wallmat:
        for u,nn in((u0,-Y),(u1,Y)):g.poly([p(u,v0,z),p(u,v1,z),p(u,vm,z+rise)],wallmat,wt,hint=nn)
def body(s,y0,u0,u1,v0,v1,z1,mat,tint,holes,d,win=(.75,.75,.74),slab=True,z0=.1,bars=False,cap=(.72,.7,.66),panes=2,sidemat=None,roofmat='cement'):
    p=F(s,y0);ST['no']+=1
    wall(s,y0,u0,u1,v0,z0,z1,mat,tint,holes,.15,d,back=False);ST['no']-=1
    sol(s,y0,u0,u1,v0,v1,z0,z1-(.3 if slab else 0))
    if slab:
        for a,b,c,e in((u0,u1,v0,v0+.15),(u0,u1,v1-.15,v1),(u0,u0+.15,v0,v1),(u1-.15,u1,v0,v1)):sol(s,y0,a,b,c,e,z1-.32,z1+.05)
        with Keep():
            for a,b,h in((v0+.15,Y,0),):pass
            iv=lambda o,ax,w,nn:g.plane(o,ax,Z,w,.3,nn,mat,tint,dens=d*.3)
            iv(p(u0,v0+.15,z1-.3),Y,u1-u0,s*X);iv(p(u0,v1-.15,z1-.3),Y,u1-u0,-s*X);iv(p(u0+.15,v0,z1-.3),s*X,v1-v0,Y);iv(p(u1-.15,v0,z1-.3),s*X,v1-v0,-Y)
    for a,b,c,e in holes:window(s,y0,a,b,c,e,v0,win,bars,panes) if c>.5 else door(s,y0,a,b,c,e,v0)
    sm=sidemat or mat
    g.plane(p(u0,v0,z0),s*X,Z,v1-v0,z1-z0,-Y,sm,tint,dens=d*.7);g.plane(p(u1,v0,z0),s*X,Z,v1-v0,z1-z0,Y,sm,tint,dens=d*.7);g.plane(p(u0,v1,z0),Y,Z,u1-u0,z1-z0,s*X,sm,tint,dens=d*.2)
    if slab:
        g.plane(p(u0,v0,z1-.3),Y,s*X,u1-u0,v1-v0,Z,roofmat,(.5,.48,.45),dens=d*.25,kind='top')
        for o in((u0,u1,v0,v0+.15),(u0,u1,v1-.15,v1),(u0,u0+.15,v0,v1),(u1-.15,u1,v0,v1)):g.lbox(p(o[0]-.04,o[2]-.04,z1),p(o[1]+.04,o[3]+.04,z1+.05),'concrete',cap,dens=d*.5,f='xXyYZz')
def door(s,y0,a,b,c,e,v,col=(.23,.12,.065)):
    p=F(s,y0);g.box(p(a,v+.08,c),p(b,v+.12,e),'wood',col,f='xX')
    for zz in(.25,.9,1.5):g.box(p(a+.12,v+.065,c+zz),p(b-.12,v+.08,c+min(zz+.5,e-c-.1)),'wood',tuple(q*1.2 for q in col))
def number(s,y0,u,z,txt,v=0.):g.ph.append(('#txt',txt,F(s,y0)(u,v-.012,z),s,.17))
def slabcover(s,y0,u0,u1,v0,v1,z,tint,d):
    p=F(s,y0);sol(s,y0,u0,u1,v0,v1,z,z+.16);g.lbox(p(u0,v0,z),p(u1,v1,z+.16),'concrete',tint,dens=d*.7,f='xXyYZz')
def yard(s,y0,d,mat='cement',t=(.62,.6,.57)):g.plane(F(s,y0)(0,0,.1),Y,s*X,10,7,Z,mat,t,dens=d*.4,kind='top')

# ================= HOUSES =================
SW=[]   # per lot: (side,y0,tint,holes(gates))
def lot(s,y0,gates=(),tint=None,mat='cement'):
    SW.append((s,y0,gates,tint or tuple(np.array((.78,.76,.72))*R.uniform(.82,1.08)),mat))
    for a,b in gates:
        if b-a>1.5:ramp(s,y0,a,b)
def h_muro(s,y0,col,gcol,hw=2.75,gk='slat',gu=(5.2,9.2),ped=(3.9,4.8),bc=None,bh=4.1,num='',bu=(.3,9.7),tk=True,ef=False,upper=None,mat='plaster'):
    d=light_dens(y0);p=F(s,y0);hl=[(gu[0],gu[1],.1,hw)]
    if ped:hl.append((ped[0],ped[1],.1,2.35))
    wall(s,y0,0,10,0,.1,hw,mat,col,hl,.16,d,cap=(.6,.58,.55))
    gate(s,y0,*gu,hw,gk,gcol)
    if ped:gate(s,y0,*ped,2.35,gk if gk!='bars' else 'bars',gcol)
    m=(ped[0]-.62) if ped else gu[0]-.7
    meter(s,y0,m,0,1.05);number(s,y0,m-.75,1.62,num)
    lot(s,y0,[gu]+([ped] if ped else []));yard(s,y0,d)
    bc=bc or col
    body(s,y0,bu[0],bu[1],3.6,13,bh,'plaster',bc,[(bu[0]+.9,bu[0]+2.5,1.2,2.3),(bu[0]+3.2,bu[0]+4.1,.1,2.2)],d)
    if upper: # taller volume, common 'platibanda' composition
        a,b,h,c=upper;body(s,y0,a-.02,b,3.1,8.5,h,'plaster',c,[],d)
    if tk:sol(s,y0,bu[0]+1.4,bu[0]+3,7.2,8.8,bh-.4,bh+.05);tank(p(bu[0]+2.2,8,0)[:2],bh-.3+.35);g.lbox(p(bu[0]+1.4,7.2,bh-.4),p(bu[0]+3,8.8,bh+.05),'concrete',(.6,.58,.55),dens=.3)
    if ef:fence_wires(s,y0,0,gu[0] if gu[0]>3 else 10,hw+.05)
def h_colonial(s,y0,col,gcol,num=''):
    d=light_dens(y0);p=F(s,y0);gu=(6.3,9.6);lot(s,y0,[gu,(4.7,5.6)]);yard(s,y0,d,'floor',(.75,.6,.5))
    for a,b in((0,4.7),(5.6,6.3),(9.6,10)):wall(s,y0,a,b,0,.1,1.0 if b-a>1 else 2.3,'plaster',col,[],.16,d,cap=(.75,.72,.66))
    sol(s,y0,0,4.7,0,.16,.1,2.28)
    for u in(.0,2.3,4.45):g.lbox(p(u,-.02,1.0),p(u+.25,.18,2.3),'plaster',col,dens=d*.7)
    for a,b in((.25,2.3),(2.55,4.45)):
        for zz in(1.1,2.1):g.box(p(a,.06,zz),p(b,.09,zz+.035),'metal',gcol)
        n=int((b-a)/.12)
        for i in range(1,n):
            u=a+(b-a)*i/n;g.box(p(u-.009,.065,1.04),p(u+.009,.083,2.22),'metal',gcol,f='xXyY');g.lathe(p(u,.074,2.22),Z,[(.018,0),(0,.07)],'metal',gcol,4)
    gate(s,y0,*gu,2.2,'bars',gcol);gate(s,y0,4.7,5.6,2.2,'bars',gcol);meter(s,y0,2.33,-.02,1.2);number(s,y0,.5,.62,num)
    body(s,y0,.4,6.1,4.6,12.5,3.0,'plaster',col,[(1.,2.7,1.05,2.25),(3.6,4.5,.1,2.2)],d,slab=False,bars=True,win=(.8,.8,.78))
    wall(s,y0,6.1,9.8,8.5,.1,3.0,'plaster',col,[(7,7.9,.1,2.2)],.15,d,back=False);door(s,y0,7,7.9,.1,2.2,8.5);sol(s,y0,9.72,9.88,4.6,12.6,.1,3.)
    with Keep():g.plane(p(6.1,8.66,.1),Y,Z,3.7,2.9,s*X,'plaster',col,[(.9,1.8,0,2.1)],d*.3)
    g.plane(p(9.8,4.6,.1),s*X,Z,8,2.9,Y,'plaster',col,dens=d*.5);g.plane(p(9.8,4.6,.1),s*X,Z,8,2.9,-Y,'plaster',col,dens=d*.3)
    gable(s,y0,.4,9.8,2.6,12.6,2.95,1.75,tint=(1,.92,.85),d=d,wallmat='plaster',wt=col)
    for u in(.6,3.1,6.1,9.55):sol(s,y0,u,u+.22,2.7,2.92,.1,2.9);g.lbox(p(u,2.7,.1),p(u+.22,2.92,2.9),'plaster',(.85,.8,.7),f='xXyY',dens=d*.7)
    g.box(p(.4,2.7,2.72),p(9.8,2.9,2.92),'wood',(.45,.3,.19),seg=1.5)
    # parabolic dish
    c=p(8.2,6.2,4.3);g.tube([c,c+V(0,0,1.)],.025,'metal',(.5,.5,.5),6);n=nz(V(-.3,.7,.8));g.lathe(c+V(0,0,1.0),n,[(0,0),(.25,.02),(.5,.08),(.72,.17)],'metal',(.55,.55,.53),16);g.lathe(c+V(0,0,1.0)-n*.01,-n,[(0,0),(.25,-.02),(.5,-.08),(.72,-.17)],'metal',(.4,.4,.4),16)
    g.ph.append(('plastic_monobloc_chair_01','plastic_monobloc_chair_01',p(2.,3.6,.1),1.1,1))
    g.ph.append(('potted_plant_02','*',p(3.4,3.2,.1),.3,1.1))
def h_sobrado(s,y0,col,col2,gcol,num='',facade=True):
    d=light_dens(y0);p=F(s,y0);gu=(4.4,9.6);lot(s,y0,[gu,(3.1,4.0)]);yard(s,y0,d)
    hw=2.7;wall(s,y0,0,10,0,.1,hw,'facade' if facade else 'plaster',(1,.97,.9) if facade else col,[(*gu,.1,hw),(3.1,4.0,.1,2.35)],.16,d,cap=(.3,.29,.28))
    gate(s,y0,*gu,hw,'lambril',gcol);gate(s,y0,3.1,4.0,2.35,'lambril',gcol);meter(s,y0,2.4,0,1.);number(s,y0,.55,1.7,num)
    body(s,y0,.2,9.8,3.4,12,6.6,'plaster',col,[(1.1,3.,4.1,5.4),(5.6,8.4,3.3,5.45)],d,panes=4,win=(.08,.08,.08))
    # balcony slab with glass guard, pillars
    slabcover(s,y0,4.4,9.8,.9,3.4,2.95,(.75,.73,.7),d)
    sol(s,y0,4.45,9.8,.94,1.02,3.1,4.13);sol(s,y0,3.4,4.5,3.15,3.42,3.,7.1)
    for u in(4.5,9.55):sol(s,y0,u,u+.2,1.,1.2,.1,2.95);g.lbox(p(u,1.,.1),p(u+.2,1.2,2.95),'plaster',col2,f='xXyY',dens=d*.6)
    for u in np.arange(4.5,9.85,1.05):g.box(p(u-.02,.96,3.1),p(u+.02,1.,4.1),'metal',(.6,.6,.6))
    g.box(p(4.45,.94,4.08),p(9.8,1.02,4.13),'metal',(.6,.6,.6),seg=1)
    for k in range(5):g.box(p(4.45,.97,3.25+k*.16),p(9.8,.985,3.265+k*.16),'metal',(.6,.6,.6),seg=1.5)
    g.lbox(p(3.4,3.15,3.),p(4.5,3.42,7.1),'facade',(1,.95,.88),dens=d);tank(p(7,8,0)[:2],6.7,.7,.95);aircon(s,y0,1.6,3.4,3.35)
def h_obra(s,y0,num=''):  # unfinished two-storey block house
    d=light_dens(y0);p=F(s,y0);B=(1,.86,.76);K=(.6,.58,.55);lot(s,y0,[(6.2,9.4)],(.62,.55,.47));yard(s,y0,d,'dirt',(1,.95,.9))
    v0=2.6;ST['open']=1;sol(s,y0,0,6.15,0,.06,.05,2.1)
    for z0,z1,H in((.1,3.0,[(1.4,2.9,1.2,2.3),(4.4,5.3,.1,2.2),(6.3,9.2,.1,2.5)]),(3.25,6.0,[(1.4,2.9,4.3,5.4),(4.2,7.,3.25,5.5)])):
        wall(s,y0,.2,9.8,v0,z0,z1,'brick',B,H,.17,d);
        for sd,nn in((.2,-Y),(9.8,Y)):g.plane(p(sd,v0,z0),s*X,Z,8,z1-z0,nn,'brick',B,dens=d*.7)
        g.plane(p(.2,v0+3.2,z0),Y,Z,9.6,z1-z0,-s*X,'brick',tuple(c*.7 for c in B),dens=.4)
        sol(s,y0,.1,.22,v0,v0+8,z0,z1);sol(s,y0,9.78,9.9,v0,v0+8,z0,z1);sol(s,y0,.2,9.8,v0+3.2,v0+3.3,z0,z1)
        with Keep():
            for u_,nn in((.21,Y),(9.79,-Y)):g.plane(p(u_,v0,z0),s*X,Z,8,z1-z0,nn,'brick',tuple(c*.85 for c in B),dens=d*.35)
            g.plane(p(.2,v0+3.31,z0),Y,Z,9.6,z1-z0,s*X,'brick',tuple(c*.85 for c in B),dens=d*.3)
        for a,b,c,e in H:g.box(p(a-.25,v0-.012,e),p(b+.25,v0+.18,e+.2),'concrete',K)
    ST['open']=0
    for z in(3.,6.):sol(s,y0,.1,9.9,v0-(.25 if z>4 else 1.),v0+8,z,z+.25);g.lbox(p(.1,v0-.25 if z>4 else v0-1.,z),p(9.9,v0+8,z+.25),'concrete',K,f='xXyYZz',dens=d*.7)
    for u in(.18,3.4,7.4,9.6):
        g.lbox(p(u,v0-.03,.1),p(u+.22,v0+.2,6.),'concrete',K,dens=d*.6,f='xXyY')
        for a,b in((.05,.05),(.17,.05),(.05,.15),(.17,.15)):g.tube([p(u+a,v0+b,6.2),p(u+a+R.normal(0,.03),v0+b+R.normal(0,.03),7.1+R.uniform(-.1,.1))],.007,'metal',(.22,.1,.05),4)
    tank(p(7,6.5,0)[:2],6.65,.6,.8);g.box(p(6.4,5.9,6.25),p(7.6,7.1,6.65),'brick',B)
    # rusty sheet fence
    u=0.
    while u<6.1:
        w=min(R.uniform(.75,.95),6.15-u);h=R.uniform(1.95,2.25);t=R.uniform(.6,1.25);k=6
        for i in range(k*2):
            a,b=u+w*i/(k*2),u+w*(i+1)/(k*2);va,vb=(.03 if i%2 else 0),(0 if i%2 else .03)
            for z_0,z_1 in((.08,1.),(1.,h)):
                q=[p(a,va,z_0),p(b,vb,z_0),p(b,vb,z_1),p(a,va,z_1)];g.poly(q,'rust',(t,t*.95,t*.9),hint=-s*X);g.poly(q,'rust',(t*.6,)*3,hint=s*X)
        u+=w
    for u in(0.,2.,4.1,6.1):g.box(p(u,.05,.05),p(u+.08,.13,2.3),'wood',(.4,.3,.22))
    number(s,y0,2.2,1.65,num)
def h_vazio(s,y0):
    KIND[(s,y0)]=2;d=light_dens(y0);p=F(s,y0);lot(s,y0,[],(.6,.52,.44),'dirt');g.plane(p(0,0,.12),Y,s*X,10,16,Z,'dirt',(1,.92,.86),dens=d*.5,kind='top')
    wall(s,y0,0,3.4,0,.1,.75,'brick',(1,.86,.76),[],.14,d)
    wall(s,y0,0,10,16,.1,2.4,'brick',(1,.86,.76),[],.14,.3)
    for i in range(130):
        u,v=R.uniform(.2,9.8),R.uniform(-.1,1)**1*12;tuft(p(u,v,.12),R.uniform(.35,1.15),4 if R.random()<.45 else 5)
    for i in range(6):shrub(p(R.uniform(1,9),R.uniform(2,9),.1),R.uniform(.7,1.3),1)
def h_frente(s,y0,col,gcol,num='',conc=False,tk='caixa',casa=False):  # built up to the street line, garage + slab
    d=light_dens(y0);p=F(s,y0);gu=(4.8,9.4);lot(s,y0,[gu,(.6,1.5)]);m='concrete' if conc else 'plaster'
    ST['open']=casa;KIND[(s,y0)]=1;wall(s,y0,0,10,0,.1,3.45,m,col,[(*gu,.1,2.7),(.6,1.5,.1,2.3),(2.4,4.,1.3,2.35)],.2,d,back=False);ST['open']=0
    sol(s,y0,0,10,-.12,13,3.2 if casa else .1,3.6);sol(s,y0,3,6,3,6,3.6,5.1)
    with Keep():g.plane(p(0,13,.1),Y,Z,10,3.35,s*X,m,col,[(2.7,4.6,0,2.3)] if casa else [],d*.3)
    gate(s,y0,*gu,2.7,'lambril',gcol,.1);casa or door(s,y0,.6,1.5,.1,2.3,0,(.35,.36,.37));window(s,y0,2.4,4.,1.3,2.35,0,(.75,.75,.74),True,glass=not casa)
    for u,nn in((0,-Y),(10,Y)):g.plane(p(u,0,.1),s*X,Z,13,3.35,nn,m,col,dens=d*.7)
    g.lbox(p(-.0,-.12,3.45),p(10,13,3.6),'concrete',(.62,.6,.56),dens=d*.5,f='xXyYZz')
    g.lbox(p(3.,3.,3.6),p(6.,6.,5.1),m,col,dens=d*.6);tank(p(4.5,4.5,0)[:2],5.1,.75,1.,(.72,.75,.78));meter(s,y0,1.75,0,1.05);number(s,y0,1.7,1.95,num)
    for u in(.3,9.6):   # clothes line on the slab
        g.box(p(u,6.5,3.6),p(u+.05,6.55,5.3),'metal',(.5,.5,.5))
    for k in(0,1):g.tube(sag(p(.3,6.5+k*.05,5.2),p(9.6,6.5+k*.05,5.2),.12,6),.004,'metal',(.7,.7,.7),3)
    u=.8
    for c in((.35,.35,.36),(.02,.04,.12),(.2,.02,.02),(.24,.17,.05),(.35,.35,.36),(.05,.1,.07)):
        w=R.uniform(.4,.7);h=R.uniform(.45,.8);zz=5.2-.1;P=[p(u,6.5,zz),p(u+w,6.5,zz),p(u+w*.94,6.56,zz-h),p(u+w*.05,6.54,zz-h*.97)]
        g.poly(P,'flat',c,hint=-s*X);g.poly(P,'flat',tuple(q*.7 for q in c),hint=s*X);u+=w+R.uniform(.15,.5)

LAMPS=[];HOME={}
# ================= THE CHARACTER'S HOUSE (inside of lot 115) =================
def wallv(s,y0,v0,v1,u,z0,z1,mat,tint,holes=(),th=.12,d=.8):   # inner wall going into the lot
    p=F(s,y0);H=[(a-v0,b-v0,c-z0,e-z0) for a,b,c,e in holes]
    for a,b,c,e in split(v0,v1,z0,z1,holes):sol(s,y0,u,u+th,a,b,c,e)
    g.plane(p(u,v0,z0),s*X,Z,v1-v0,z1-z0,-Y,mat,tint,H,d);g.plane(p(u+th,v0,z0),s*X,Z,v1-v0,z1-z0,Y,mat,tint,H,d)
    for a,b,c,e in holes:
        for o,ax,ln,nn in((p(u,a,c),Z,e-c,s*X),(p(u,b,c),Z,e-c,-s*X),(p(u,a,e),s*X,b-a,-Z)):g.plane(o,ax,Y,ln,th,nn,mat,tint,dens=d*.6)
def casa_dentro(s,y0):
    p=F(s,y0);d=.8;H=3.2;cr=srgb('#e6dcc4');az=srgb('#9fbfc4');vd=srgb('#b9c9a6');br=srgb('#e9e7e0');W=(.32,.17,.08);W2=(.5,.33,.19)
    def fb(u0,u1,v0,v1,z0,z1,mat,col,solid=True,seg=.35):
        g.box(p(u0,v0,z0),p(u1,v1,z1),mat,col,seg=seg)
        if solid:sol(s,y0,u0,u1,v0,v1,z0,z1)
    g.plane(p(.0,.0,.112),Y,s*X,10,13.,Z,'floor',(.95,.86,.74),dens=d,kind='top');g.plane(p(.1,.1,H),Y,s*X,9.8,12.9,-Z,'plaster',br,dens=.35,kind='under')
    # shell seen from inside; colours per room
    fh=[(.6,1.5,.1,2.3),(2.4,4.,1.3,2.35)]
    g.plane(p(.15,.2,.1),Y,Z,4.6,H-.1,s*X,'plaster',cr,[(a-.15,b-.15,c-.1,e-.1) for a,b,c,e in fh],d);g.plane(p(4.75,.2,.1),Y,Z,5.1,H-.1,s*X,'plaster',br,[(.05,4.65,0,2.6)],d*.6)
    for v0,v1,c in((.2,5.05,cr),(5.05,8.65,vd),(8.65,13,br)):g.plane(p(.15,v0,.1),s*X,Z,v1-v0,H-.1,Y,'plaster',c,dens=d)
    for v0,v1,c in((.2,5.05,br),(5.05,9.65,az)):g.plane(p(9.85,v0,.1),s*X,Z,v1-v0,H-.1,-Y,'plaster',c,dens=d*.8)
    sol(s,y0,0,.15,0,13,0,3.3);sol(s,y0,9.85,10,0,13,0,3.3);sol(s,y0,.15,2.5,11,13,0,3.3);sol(s,y0,4.82,9.85,9.6,13,0,3.3)
    ST['open']=1
    wall(s,y0,.15,4.75,5.,.1,H,'plaster',cr,[(1.4,2.9,.1,2.35)],.12,d);wall(s,y0,4.75,9.85,5.,.1,H,'plaster',br,[],.12,d*.8)
    wall(s,y0,.15,4.75,8.6,.1,H,'plaster',vd,[(.9,1.7,.1,2.2),(3.,3.9,.1,2.2)],.12,d);wall(s,y0,.15,2.55,11,.1,H,'plaster',br,[],.12,d*.6);wall(s,y0,4.75,9.85,9.6,.1,H,'plaster',az,[],.12,d*.8)
    ST['open']=0
    wallv(s,y0,.2,5.,4.7,.1,H,'plaster',cr,[(3.5,4.4,.1,2.2)]);wallv(s,y0,5.12,13,4.7,.1,H,'plaster',az,[(6.9,7.8,.1,2.2)]);wallv(s,y0,8.72,13,2.5,.1,H,'plaster',br)
    for a,b,v,e in((1.4,2.9,5.,2.35),(.9,1.7,8.6,2.2),(3.,3.9,8.6,2.2)):   # door frames
        for q in((a,a+.05,.1,e),(b-.05,b,.1,e),(a,b,e-.05,e)):g.box(p(q[0],v-.02,q[2]),p(q[1],v+.14,q[3]),'wood',W2,seg=1)
    # living room
    so_=(.17,.035,.03)
    fb(2.45,4.45,.5,1.35,.1,.5,'flat',so_);fb(2.45,4.45,.32,.56,.1,.98,'flat',so_);fb(2.25,2.47,.32,1.35,.1,.7,'flat',(.14,.03,.025));fb(4.43,4.65,.32,1.35,.1,.7,'flat',(.14,.03,.025))
    for u in(2.52,3.47):g.box(p(u,.6,.5),p(u+.9,1.33,.61),'flat',(.22,.05,.04),seg=.3)
    g.box(p(3.,.58,.6),p(3.42,.74,.98),'flat',(.6,.42,.12),seg=.3)
    fb(3.1,4.6,4.55,4.98,.1,.58,'wood',W);g.box(p(3.18,4.72,.74),p(4.5,4.78,1.5),'gloss',(.015,.015,.017),seg=.4);g.box(p(3.21,4.715,.77),p(4.47,4.719,1.47),'glass',(.02,.03,.045),seg=.4);g.box(p(3.7,4.7,.58),p(4.,4.84,.75),'flat',(.02,.02,.02))
    g.box(p(2.35,1.75,.113),p(4.35,3.95,.123),'flat',(.28,.05,.04),seg=.35)
    for k in range(5):g.box(p(2.5+k*.38,1.85,.1235),p(2.62+k*.38,3.85,.1245),'flat',(.55,.42,.2),f='Z',seg=.4)
    fb(2.95,3.75,2.45,3.05,.46,.5,'wood',W2);[g.box(p(u,v,.12),p(u+.05,v+.05,.46),'wood',W2) for u in(3.,3.65) for v in(2.5,2.95)]
    g.lathe(p(3.35,2.75,.5),Z,[(.0,0),(.05,0),(.075,.1),(.05,.2),(.06,.24)],'gloss',(.1,.25,.4),12)
    def quadro(u,v,z,w,h,cs):   # pictures on the side wall
        g.box(p(u,v,z),p(u+.03,v+w,z+h),'wood',W);n=len(cs)
        for i,c in enumerate(cs):g.box(p(u+.031,v+.05,z+.05+(h-.1)*i/n),p(u+.034,v+w-.05,z+.05+(h-.1)*(i+1)/n),'flat',c)
    quadro(.152,2.2,1.35,.95,.65,((.05,.16,.06),(.12,.25,.3),(.65,.38,.15),(.35,.45,.6)));quadro(.152,3.5,1.45,.45,.55,((.5,.42,.3),(.25,.1,.06)))
    fb(.17,.55,2.1,3.6,.1,.85,'wood',W2);g.lathe(p(.36,2.4,.85),Z,[(0,0),(.09,0),(.11,.12),(.07,.2)],'gloss',(.5,.16,.05),12);g.ph.append(('potted_plant_02','*',p(.5,4.55,.112),.3,1.))
    # kitchen
    fb(.15,.74,5.3,7.45,.1,.93,'metal',(.62,.61,.58));g.box(p(.15,5.28,.93),p(.77,7.45,.97),'gloss',(.05,.05,.055),seg=.35);g.box(p(.3,6.1,.971),p(.62,6.6,.974),'metal',(.35,.36,.37));g.tube([p(.22,6.35,.97),p(.22,6.35,1.2),p(.4,6.35,1.22),p(.42,6.35,1.14)],.014,'metal',(.6,.6,.62),8)
    fb(.15,.76,7.5,8.12,.1,.93,'gloss',(.68,.68,.66));g.box(p(.15,7.5,.93),p(.76,8.12,.945),'metal',(.3,.31,.32));[g.lathe(p(u,v,.945),Z,[(.0,.012),(.085,.012),(.09,0)],'flat',(.02,.02,.02),14) for u in(.32,.6) for v in(7.66,7.96)];g.box(p(.762,7.58,.25),p(.768,8.04,.7),'glass',(.02,.02,.022))
    fb(.15,.5,5.3,7.3,1.65,2.3,'wood',W2);[g.box(p(.502,5.3+k*.5,1.67),p(.506,5.31+k*.5,2.28),'flat',(.05,.03,.02)) for k in range(1,4)]
    fb(3.98,4.66,5.2,5.88,.1,1.85,'gloss',(.72,.73,.73));g.box(p(3.975,5.2,1.3),p(3.979,5.88,1.312),'flat',(.05,.05,.05));g.box(p(3.95,5.27,.9),p(3.975,5.29,1.25),'metal',(.4,.4,.4))
    fb(2.1,3.3,6.45,7.35,.8,.84,'wood',W2);[g.box(p(u,v,.11),p(u+.06,v+.06,.8),'wood',W2,seg=.5) for u in(2.15,3.19) for v in(6.5,7.24)];sol(s,y0,2.15,3.25,6.5,7.3,.1,.84)
    g.ph+=[('plastic_monobloc_chair_01','plastic_monobloc_chair_01',p(1.75,6.9,.112),math.pi*1.02,1),('plastic_monobloc_chair_01','plastic_monobloc_chair_01',p(2.7,7.85,.112),1.6 if s>0 else -1.6,1)]
    sol(s,y0,1.5,2.,6.65,7.15,.1,.85);sol(s,y0,2.45,2.95,7.6,8.1,.1,.85)
    # bedroom
    fb(7.6,9.75,6.4,8.,.1,.38,'wood',W);fb(7.62,9.7,6.43,7.97,.38,.62,'flat',(.62,.6,.55));g.box(p(7.6,6.41,.5),p(9.0,7.99,.645),'flat',(.05,.1,.26),seg=.3);[g.box(p(9.2,v,.62),p(9.62,v+.6,.75),'flat',(.68,.66,.62),seg=.3) for v in(6.5,7.3)];fb(9.75,9.84,6.35,8.05,.1,1.15,'wood',W)
    fb(4.86,5.45,8.05,9.55,.1,2.25,'wood',W2);[g.box(p(5.452,v,.2),p(5.456,v+.012,2.2),'flat',(.04,.025,.015)) for v in(8.55,9.05)];fb(9.35,9.8,5.75,6.2,.1,.6,'wood',W);g.lathe(p(9.57,5.97,.6),Z,[(.0,0),(.07,0),(.02,.03),(.02,.2),(.12,.2),(.08,.36)],'flat',(.65,.5,.28),14)
    fb(6.2,7.4,5.15,5.7,.72,.76,'wood',W2);[g.box(p(u,5.2,.11),p(u+.05,5.65,.72),'wood',W2) for u in(6.22,7.33)];g.box(p(6.5,5.2,.98),p(7.15,5.24,1.36),'gloss',(.02,.02,.022));g.box(p(6.78,5.2,.76),p(6.88,5.35,.99),'flat',(.02,.02,.02))
    g.box(p(7.9,9.585,1.4),p(9.1,9.598,2.2),'flat',(.02,.22,.06));q=p(8.5,9.583,1.8);g.poly([q+Y*.5,q+Z*.32,q-Y*.5,q-Z*.32],'flat',(.75,.58,.03),hint=-s*X);g.lathe(q-s*X*.002,-s*X,[(0,.001),(.17,0)],'flat',(.02,.05,.25),24)
    # bathroom, laundry
    g.lathe(p(.6,10.4,.1),Z,[(.13,0),(.12,.2),(.2,.36),(.21,.4),(.15,.4),(.1,.3)],'gloss',(.75,.75,.73),18);fb(.17,.4,10.15,10.65,.4,.82,'gloss',(.75,.75,.73));fb(.16,.55,9.1,9.65,.75,.9,'gloss',(.75,.75,.73));g.box(p(.155,9.1,1.3),p(.165,9.65,1.95),'glass',(.25,.28,.3))
    fb(4.05,4.68,9.4,10.05,.1,1.0,'gloss',(.68,.69,.7));g.lathe(p(4.048,9.72,.55),-Y if s<0 else -Y,[(0,0)],'glass',(.03,.03,.04),3) if 0 else None;fb(4.1,4.68,10.3,11.,.1,.88,'cement',(.8,.78,.74))
    # garage
    fb(9.3,9.8,.6,3.2,.1,.95,'wood',W2);fb(9.35,9.8,3.5,4.85,.1,2.,'metal',(.3,.31,.33));[g.box(p(9.4,3.6+k*.42,1.98),p(9.75,3.95+k*.42,2.25+.06*k),'wood',(.55,.4,.25)) for k in range(3)]
    for k in range(3):g.lathe(p(5.35,4.5,.1+k*.19),Z,[(.18,0),(.29,.0),(.31,.05),(.31,.13),(.29,.18),(.18,.18)],'flat',(.02,.02,.02),20)
    sol(s,y0,5.05,5.65,4.2,4.8,.1,.67);g.lathe(p(5.3,.75,.1),Z,[(0,0),(.28,0),(.29,.3),(.28,.6),(.29,.88),(0,.88)],'gloss',(.04,.1,.3),18);sol(s,y0,5.03,5.57,.48,1.02,.1,.98)
    for u,v,e in((2.3,2.7,52),(2.6,6.9,48),(7.2,7.2,75),(7.3,2.6,40),(1.3,9.8,24),(3.6,10.8,16)):
        q=p(u,v,H);g.lathe(q,-Z,[(.05,0),(.05,.05),(.02,.06),(.02,.2)],'flat',(.5,.5,.48),10);g.lathe(q-Z*.2,-Z,[(.02,0),(.055,.05),(.05,.1),(0,.13)],'flat',(1,.93,.75),12);LAMPS.append([float(q[0]),float(q[1]),H-.42,e])
    HOME.update(porta=[p(.6,.1,.1).tolist(),p(1.5,.1,.1).tolist(),2.2],centro=p(1.05,0,0).tolist()[:2])

# ================= VEGETATION =================
def tuft(p,h,cell=4):
    a=R.uniform(0,3.1)
    for k in range(2):
        q=a+k*1.5;sd=V(math.cos(q),math.sin(q),0);g.card(p,Z+V(*R.normal(0,.12,2),0),sd,h,h*1.1,cell,nz(Z+V(*R.normal(0,.3,2),0)),tuple(np.array((1,1,1))*R.uniform(.7,1.1)))
def shrub(p,h,cell,n=16,w=None):
    w=w or h
    for i in range(n):
        q=R.uniform(0,6.28);t=R.uniform(.15,1.1);d=V(math.cos(q)*math.sin(t),math.sin(q)*math.sin(t),math.cos(t));o=p+V(d[0]*w*.15,d[1]*w*.15,0)+Z*h*R.uniform(0,.3)
        sd=nz(np.cross(d,V(*R.normal(0,1,3))));g.card(o,d,sd,h*R.uniform(.55,.8),h*R.uniform(.55,.75),cell,nz(d+Z*.3),tuple(np.array((1,1,1))*R.uniform(.7,1.15)),.12,R.random()<.5)
def hedge(s,y0,u0,u1,z,h,cells,v=.15,th=.7,n=60,dv=-1):
    p=F(s,y0)
    for i in range(n):
        u=R.uniform(u0,u1);a=R.uniform(-.9,.9);b=R.uniform(-.2,1.2);d=nz(V(-s*math.cos(b)*.9,a*.8,math.sin(b)+.25));o=p(u,v,z+R.uniform(0,h*.55))
        g.card(o,d,nz(np.cross(d,V(*R.normal(0,1,3)))),h*R.uniform(.5,.8),h*R.uniform(.45,.7),cells[R.integers(len(cells))],nz(d+Z*.2),tuple(np.array((1,1,1))*R.uniform(.7,1.15)),.12,R.random()<.5)
def tree(p,H,cells,rad,weep=0.,n=150,trunk=.08,lean=(0,0),low=.42,size=.85,tint=1.):
    if size<1:n,size=int(n*2.1),size*.66
    p=np.array(p,float);L=V(lean[0],lean[1],0);bark=tuple(np.array((.8,.72,.66))*R.uniform(.7,1.));fork=p+Z*H*low+L*.5
    g.tube([p-Z*.05,p+Z*.12,p+Z*H*low*.5+L*.15+V(*R.normal(0,.04,2),0),fork],[trunk*1.35,trunk,trunk*.85,trunk*.75],'bark',bark,8)
    c=p+Z*H*(low+1)/2+L;tips=[]
    nb=6
    for i in range(nb):
        q=i*2.399+R.uniform(-.3,.3);r=rad*R.uniform(.35,1.0);e=c+V(math.cos(q)*r,math.sin(q)*r,H*(1-low)*R.uniform(-.22,.45));m=fork+(e-fork)*.5+Z*.15*H*(1-low)*R.uniform(.2,.8)+V(*R.normal(0,.08,3))
        g.tube([fork-Z*.05,m,e],[trunk*.55,trunk*.35,.012],'bark',bark,5);tips+= [(m,e)]
        for k in range(2):
            a=m+(e-m)*R.uniform(.1,.6);b=a+V(*R.normal(0,.5,2),R.uniform(-.1,.5))*rad*.6;g.tube([a,b],[trunk*.22,.008],'bark',bark,4);tips.append((a,b))
    for i in range(n):
        a,b=tips[R.integers(len(tips))];t=R.uniform(.25,1.05);o=a+(b-a)*t+V(*R.normal(0,.12,3))*rad;out=nz((o-c)/V(rad,rad,H*(1-low)/2)+V(0,0,.12))
        d=nz(out+V(*R.normal(0,.45,3))+Z*(.25-weep*1.7*R.uniform(.5,1.2)));z=size*R.uniform(.7,1.2)
        g.card(o,d,nz(np.cross(d,V(*R.normal(0,1,3)))),z*(1+weep*.5),z*(.92-weep*.25),cells[R.integers(len(cells))],nz(out*1.2+Z*.35),tuple(np.array((1,1,1))*tint*R.uniform(.72,1.15)),.13,R.random()<.5)
BEDS=[]
def bed(s,y,L=.9,W=.8):
    BEDS.append((s,y,L,W));x=s*(WC+.2);a,b=x,x+s*W
    for q in((a-s*.0,a+s*.07,y-L/2,y+L/2),(b-s*.07,b,y-L/2,y+L/2),(a,b,y-L/2,y-L/2+.07),(a,b,y+L/2-.07,y+L/2)):g.box(V(q[0],q[2],.1),V(q[1],q[3],.2),'cement',(.72,.7,.66),f='xXyYZ')
    g.box(V(min(a,b),y-L/2,.1),V(max(a,b),y+L/2,.172),'dirt',(.7,.55,.48),f='Z')
    for i in range(7):tuft(V(R.uniform(min(a,b)+.1,max(a,b)-.1),R.uniform(y-L/2+.1,y+L/2-.1),.17),R.uniform(.14,.34),4)
    return V(x+s*W/2,y,.16)

# ================= STREET FURNITURE =================
def pole(s,y,lamp=True,trafo=False):
    x=s*4.12;con=(.72,.7,.66);g.tube([V(x,y,.1),V(x,y,3),V(x,y,6),V(x,y,9.3)],[.17,.15,.125,.1],'concrete',con,12,True)
    g.box(V(x-.95,y-.05,8.75),V(x+.95,y+.05,8.87),'wood',(.5,.42,.35));
    for dx in(-.85,.3,.85):g.lathe(V(x+dx,y,8.87),Z,[(.02,0),(.05,.03),(.03,.06),(.055,.09),(.03,.12),(.045,.15),(0,.19)],'gloss',(.35,.2,.13),8)
    for k in range(4):zz=7.0+k*.2;g.box(V(x-s*.1,y-.02,zz-.015),V(x-s*.2,y+.02,zz+.015),'metal',(.4,.4,.4));g.lathe(V(x-s*.2,y,zz-.05),Z,[(.02,0),(.04,.02),(.025,.05),(.04,.08),(.02,.1)],'gloss',(.75,.73,.7),8)
    for zz in(7.7,6.9,5.7):g.lathe(V(x,y,zz),Z,[(.135,0),(.14,.0),(.14,.05),(.13,.05)],'metal',(.45,.45,.45),12)
    # telecom clutter
    g.box(V(x-s*.12,y-.12,5.35),V(x-s*.27,y+.12,5.62),'flat',(.03,.03,.03));g.lathe(V(x-s*.16,y+.55,5.45),X,[(.17,-.02),(.2,0),(.17,.02),(.15,0),(.17,-.02)],'flat',(.02,.02,.02),16)
    if lamp:
        pts=[V(x-s*.1,y,6.35),V(x-s*.7,y,6.95),V(x-s*1.6,y,7.35),V(x-s*2.3,y,7.45)];g.tube(pts,.03,'metal',(.55,.56,.57),8);q=pts[-1]
        g.lathe(q+V(s*.05,0,0),V(-s,0,.08),[(.03,-.02),(.07,.05),(.12,.2),(.13,.42),(.09,.6),(0,.66)],'metal',(.5,.52,.54),10);g.lathe(q+V(-s*.33,0,-.06),-Z,[(.12,0),(.1,.08),(0,.12)],'glass',(.5,.48,.4),10)
    if trafo:
        c=V(x+s*0,y-.52,6.35)
        g.lathe(c,Z,[(0,0),(.3,.0),(.31,.05),(.31,.85),(.33,.86),(.33,.92),(.0,.98)],'metal',(.42,.45,.46),16)
        for a in np.linspace(0,6.28,13)[:-1]:d=V(math.cos(a),math.sin(a),0);t=V(-d[1],d[0],0)*.01;g.box(c+d*.3-V(.012,.012,-.12),c+d*.42+V(.012,.012,.75),'metal',(.36,.39,.4),f='xXyYZ') if 0 else g.poly([c+d*.3+Z*.12,c+d*.42+Z*.12,c+d*.42+Z*.74,c+d*.3+Z*.74],'metal',(.36,.39,.4)) or g.poly([c+d*.3+Z*.12,c+d*.3+Z*.74,c+d*.42+Z*.74,c+d*.42+Z*.12],'metal',(.36,.39,.4))
        for dx in(-.15,0,.15):g.lathe(c+V(dx,0,.95),Z,[(.03,0),(.05,.04),(.03,.08),(.05,.12),(.03,.16),(.045,.2),(0,.27)],'gloss',(.35,.2,.13),8);g.tube(sag(c+V(dx,0,1.2),V(x+dx*4,y,8.95),-.1,5),.006,'flat',(.02,.02,.02),3)
        g.box(V(x-.05,y-.3,6.4),V(x+.05,y,6.46),'metal',(.4,.4,.4));g.box(V(x-.05,y-.3,7.),V(x+.05,y,7.06),'metal',(.4,.4,.4))
def bin_(s,y):  # typical raised wire bin
    x=s*4.15;b=(.03,.03,.032);g.box(V(x-.025,y-.025,.1),V(x+.025,y+.025,1.12),'metal',b,seg=.5);z=1.12;a,c=.24,.38
    for h in(0,.11,.22):
        k=1+h*.5
        for q in((-a*k,-a*k+.014,-c*k,c*k),(a*k-.014,a*k,-c*k,c*k),(-a*k,a*k,-c*k,-c*k+.014),(-a*k,a*k,c*k-.014,c*k)):g.box(V(x+q[0],y+q[2],z+h),V(x+q[1],y+q[3],z+h+.014),'metal',b)
    for i in range(7):dy=-c+2*c*i/6;g.box(V(x-a,y+dy-.006,z),V(x+a,y+dy+.006,z+.012),'metal',b)
    for dx in(-a,a):
        for i in range(5):dy=-c+2*c*i/4;g.tube([V(x+dx,y+dy,z),V(x+dx*1.11,y+dy*1.11,z+.23)],.006,'metal',b,3)
    for sx in(-1,1):g.tube([V(x,y,.8),V(x,y+sx*.3,z)],.01,'metal',b,4)
def car(cx,cy,ang,col,L=3.85,W=1.62,H=1.40,seed=0):
    """boxy 80s/90s hatch, generic design, no brand"""
    M=rotz(ang);T=lambda x,y,z:V(cx,cy,0)+M@V(x,y,z);TN=lambda n:nz(M@np.array(n,float));hl=L/2
    wy=(-1.17,1.2);wr=.285
    # side profile (y along length, rear=-, front=+) : belt height and half width
    ys=np.unique(np.round(np.concatenate([np.linspace(-hl,hl,30),*[np.linspace(w-.37,w+.37,13) for w in wy]]),3))
    belt=lambda y:np.interp(y,[-hl,-hl+.05,-hl+.3,.55,.75,hl-.25,hl-.06,hl],[.82,.875,.89,.875,.865,.78,.73,.62])
    half=lambda y:W/2*np.interp(y,[-hl,-hl+.12,-hl+.45,hl-.6,hl-.18,hl],[.86,.945,1,1,.935,.8])
    def bot(y):
        b=np.interp(y,[-hl,-hl+.25,hl-.3,hl],[.34,.23,.23,.33])
        for w in wy:
            if abs(y-w)<.345:b=max(b,wr+math.sqrt(.345**2-(y-w)**2))
        return b
    lv=[0,.22,.45,.62,.68,.86,1.];bul=[.955,.985,1.,1.,.992,.982,.94]
    def ring(y):
        b,t,h=bot(y),belt(y),half(y);zz=[.23+(t-.23)*l for l in lv];return [(h*bu,y,max(z,min(b,t-.02))) for z,bu in zip(zz,bul)]
    rg=[ring(y) for y in ys]
    for sg in(-1,1):
        for i in range(len(ys)-1):
            for j in range(len(lv)-1):
                a,b,c,d=rg[i][j],rg[i+1][j],rg[i+1][j+1],rg[i][j+1]
                if abs(a[2]-d[2])<1e-4 and abs(b[2]-c[2])<1e-4:continue
                def N(q,i,j):
                    e0,e1=max(i-1,0),min(i+1,len(ys)-1);dx=(half(ys[e1])-half(ys[e0]))/(ys[e1]-ys[e0]);return TN((sg,-dx*sg*sg,[-.12,-.08,0,.05,.12,.25,.7][j]))
                g.poly([T(sg*q[0],q[1],q[2]) for q in(a,b,c,d)],'gloss',col,[N(a,i,j),N(b,i+1,j),N(c,i+1,j+1),N(d,i,j+1)],hint=TN((sg,0,0)))
        for yy in(-.42,.72):   # door gaps
            g.poly([T(sg*(half(yy)*1.003),yy-.005,.3),T(sg*(half(yy)*1.003),yy+.005,.3),T(sg*(half(yy)*.975),yy+.005,.88),T(sg*(half(yy)*.975),yy-.005,.88)],'flat',(.01,.01,.01),hint=TN((sg,0,0)))
        g.box(V(0,0,0),V(0,0,0),'flat') if 0 else None
        P=[T(sg*(W/2*1.012),y,z) for y,z in((-.82,.5),(.83,.5),(.83,.56),(-.82,.56))];g.poly(P,'flat',(.025,.025,.025),hint=TN((sg,0,0)))
        P=[T(sg*(W/2*1.01),y,z) for y,z in((-.32,.72),(-.16,.72),(-.16,.75),(-.32,.75))];g.poly(P,'flat',(.02,.02,.02),hint=TN((sg,0,0)))
    # hood/tail caps
    nx=8
    for i in range(len(ys)-1):
        if -hl+.3<ys[i] and ys[i+1]<.72:continue
        for k in range(nx):
            f=lambda y,k:(half(y)*.94*(2*k/nx-1),y,belt(y)+.035*(1-(2*k/nx-1)**2)*(1 if y>0 else 0));q=[f(ys[i],k),f(ys[i+1],k),f(ys[i+1],k+1),f(ys[i],k+1)]
            nn=lambda c:TN(((c[0]/(W/2))*.25,.10 if c[1]<hl-.25 else .8,1));g.poly([T(*c) for c in q],'gloss',col,[nn(c) for c in q],hint=Z)
    for sg in(-1,1):   # front / rear faces
        y=sg*hl;b=ring(y)
        for (x0,_,z0),(x1,_,z1) in zip(b,b[1:]):
            if z1-z0<1e-4:continue
            for k in range(8):
                f0,f1=k/4-1,(k+1)/4-1;g.poly([T(f0*x0,y,z0),T(f1*x0,y,z0),T(f1*x1,y,z1),T(f0*x1,y,z1)],'gloss',col,hint=TN((0,sg,0)))
    # greenhouse: (y,z) at belt and roof
    wb=W/2*.925;wt=W/2*.76;B0,B1=-hl+.045,.72;T0,T1=-hl+.52,.02;zb,zt=.875,H
    bp=lambda s_,y:(s_*wb,y,belt(y)-.004);tp=lambda s_,y:(s_*wt,y,zt)
    n0=5
    roof=lambda a,b:(wt*(2*a-1),T0+(T1-T0)*b,zt+.04*math.sin(math.pi*a)*math.sin(math.pi*b)**.5+.012*math.sin(math.pi*b))
    for i in range(6):
        for j in range(n0):
            q=[roof(i/6,j/n0),roof((i+1)/6,j/n0),roof((i+1)/6,(j+1)/n0),roof(i/6,(j+1)/n0)];g.poly([T(*c) for c in q],'gloss',col,[TN((c[0]/wt*.45,(c[1]-(T0+T1)/2)/1.6*.3,1)) for c in q],hint=Z)
    def panel(A,B,Cc,D,nn,glass):   # painted frame + inset glass panes; A,B bottom, C,D top
        A,B,Cc,D=[np.array(v,float) for v in(A,B,Cc,D)];f=lambda u,v:(A*(1-u)+B*u)*(1-v)+(D*(1-u)+Cc*u)*v
        us=sorted({0,1,*[x for q in glass for x in q[:2]]});vs=sorted({0,1,*[x for q in glass for x in q[2:]]});inn=-np.array(nn)*.012
        for u0,u1 in zip(us,us[1:]):
            for v0,v1 in zip(vs,vs[1:]):
                G=any(q[0]<=u0 and u1<=q[1] and q[2]<=v0 and v1<=q[3] for q in glass);q=[f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)]
                g.poly([T(*(c+(inn if G else 0))) for c in q],'glass' if G else 'gloss',(.012,.015,.017) if G else col,hint=TN(nn))
                if G:
                    for a,b in((0,1),(1,2),(2,3),(3,0)):g.poly([T(*q[a]),T(*q[b]),T(*(q[b]+inn)),T(*(q[a]+inn))],'flat',(.01,.01,.01));g.poly([T(*q[a]),T(*(q[a]+inn)),T(*(q[b]+inn)),T(*q[b])],'flat',(.01,.01,.01))
    for sg in(-1,1):panel(bp(sg,B0),bp(sg,B1),tp(sg,T1),tp(sg,T0),(sg,0,.32),[(.1,.37,.09,.86),(.42,.93,.09,.86)])
    panel(bp(-1,B0),bp(1,B0),tp(1,T0),tp(-1,T0),(0,-1,.8),[(.07,.93,.12,.88)]);panel(bp(-1,B1),bp(1,B1),tp(1,T1),tp(-1,T1),(0,.6,.8),[(.05,.95,.06,.92)])
    blk=(.028,.028,.03)
    def rb(lo,hi,mat,c,f='xXyYzZ'):
        g_=len(g.vl);g.box(V(*lo),V(*hi),mat,c,f)
        for k in range(g_,len(g.vl)):m,t,P,uv,N=g.vl[k];g.vl[k]=(m,t,[T(*q) for q in P],uv,[TN(n) for n in N])
    for sg in(-1,1):   # bumpers
        y=sg*hl;hw=W/2*.93;rb((-hw,y-.05,.33),(hw,y+.05,.53),'flat',blk);rb((-hw*.9,y+sg*.05,.36),(hw*.9,y+sg*.085,.5),'flat',blk)
        rb((-.2,y+sg*.086,.40 if sg>0 else .40),(.2,y+sg*.09,.51),'flat',(.55,.56,.56)) if sg>0 else rb((-.2,y-.02,.62),(.2,y-.006,.75),'flat',(.55,.56,.56))
        for sx in(-1,1):
            if sg<0:rb((sx*.44,y-.012,.58),(sx*W/2*.84,y+.02,.72),'gloss',(.35,.012,.01));rb((sx*.44,y-.013,.72),(sx*W/2*.84,y+.02,.755),'gloss',(.55,.2,.02))
            else:rb((sx*.42,y-.02,.545),(sx*W/2*.78,y+.012,.665),'glass',(.55,.56,.55))
    rb((-.4,hl-.01,.55),(.4,hl+.008,.655),'flat',(.02,.02,.02));rb((-W/2*.8,-hl+.1,.18),(W/2*.8,hl-.1,.34),'flat',(.01,.01,.01))
    for sx in(-1,1):rb((sx*wb,.5,.9),(sx*(wb+.16),.58,1.01),'flat',blk)
    for w in wy:      # wheel wells and wheels
        for sx in(-1,1):
            c=T(sx*(W/2-.09),w,wr);ax=TN((sx,0,0))
            g.lathe(c-ax*.1,ax,[(wr*.7,-.0),(wr*.96,0),(wr,.03),(wr,.13),(wr*.95,.16),(wr*.68,.165)],'flat',(.018,.018,.018),22);g.lathe(c-ax*.1,ax,[(wr*.68,.165),(wr*.64,.135),(wr*.5,.12),(wr*.3,.15),(wr*.16,.16),(0,.16)],'metal',(.42,.43,.44),22)
            for k in range(8):
                q=k*math.pi/4;d=nz(np.cross(ax,Z));e=math.cos(q)*d+math.sin(q)*Z;h=c+ax*.045+e*wr*.47;t=np.cross(ax,e);g.poly([h+(e*.03+t*.02),h+(e*.03-t*.02),h+(-e*.03-t*.02),h+(-e*.03+t*.02)],'flat',(.012,.012,.012),hint=ax)
            rb((sx*(W/2-.36),w-.35,.25),(sx*(W/2-.3),w+.35,.62),'flat',(.008,.008,.008))

COL=dict(c=[],b=[]);CARS=[]
def _w(f,rec):
    def q(*a,**k):rec(*a,**k);return f(*a,**k)
    return q
pole=_w(pole,lambda s,y,*a:COL['c'].append([s*4.12,y,.17]));bin_=_w(bin_,lambda s,y:COL['c'].append([s*4.15,y,.22]))
tree=_w(tree,lambda p,H,c,r,w=0,n=0,t=.08,*a,**k:COL['c'].append([float(p[0]),float(p[1]),.13]))
car_geo=car
def car(x,y,a,col,*r):CARS.append([x,y,a,list(col)])     # cars are real objects in the game now, not part of the street
mk=lambda:(len(g.lm),len(g.isl),len(g.vl),len(g.ph),len(COL['c']))
def cut(m):
    for l,n in zip((g.lm,g.isl,g.vl,g.ph,COL['c']),m):del l[n:]
if __name__!='__main__':raise SystemExit
# ================= LAYOUT =================
L,Rr=-1,1
wht=(.78,.79,.8);brn=(.055,.035,.028);blk=(.025,.025,.028);gry=(.2,.21,.22);wt2=(.7,.7,.69)
# left side
h_muro(L,-10,C['areia'],brn,2.7,gu=(1,5),ped=None,num='112',bh=4)
h_muro(L,0,C['bege'],brn,2.85,'slat',(5.4,9.4),(4.1,5.),C['terra'],4.3,'128',upper=(.3,4.6,5.1,C['creme']))
h_colonial(L,10,C['amarelo'],wht,'136')
h_muro(L,20,C['gelo'],gry,2.6,'lambril',(1.,5.2),(5.9,6.8),C['cinza'],4.0,'150',ef=True)
h_sobrado(L,30,C['branco'],C['terra'],blk,'162')
h_frente(L,40,C['salmao'],wt2,'170')
h_muro(L,50,C['verde'],wht,2.7,'bars',(5.4,9.2),(4.,4.9),C['branco'],4.2,'184')
h_colonial(L,60,C['branco'],brn,'196')
h_muro(L,70,C['azul'],gry,2.7,num='204',bh=4.5)
h_sobrado(L,80,C['ocre'],C['branco'],gry,'216',False)
h_muro(L,90,C['bege'],brn,2.7,num='228');h_colonial(L,100,C['rosa'],wht);h_muro(L,110,C['gelo'],gry,2.7);h_muro(L,120,C['areia'],brn)
# right side
h_frente(Rr,-10,C['cinza'],gry,'115',casa=True)
with Keep():
    _n=len(g.isl);casa_dentro(Rr,-10)
    for q in g.isl[_n:]:q['kind']='in'
h_frente(Rr,0,(.56,.53,.48),gry,'127',True)
h_obra(Rr,10,'139')
h_vazio(Rr,20)
h_muro(Rr,30,C['branco'],gry,2.7,'lambril',(1.2,5.2),(6.1,7.),C['ocre'],4.2,'161',ef=True)
h_colonial(Rr,40,C['verde'],wht,'173')
h_sobrado(Rr,50,C['creme'],C['cinza'],blk,'185')
h_muro(Rr,60,C['rosa'],brn,2.6,num='199');h_frente(Rr,70,C['amarelo'],wt2,'207');h_muro(Rr,80,C['branco'],gry,num='219')
h_colonial(Rr,90,C['areia'],brn);h_sobrado(Rr,100,C['branco'],C['terra'],gry);h_muro(Rr,110,C['azul'],gry);h_muro(Rr,120,C['bege'],brn)
# lots before the camera (only block light / reflections)
R.random(20)

# ---- road, gutters, sidewalks
for y in range(Y0,Y1,10):
    d=light_dens(y)*1.05
    for s in(L,Rr):
        g.plane(V(0,y,.045),s*X,Y,W0,10,Z,'asphalt',(.6,.585,.565),dens=d,kind='road');g.isl[-1]['cr']=1
        g.plane(V(s*W0,y,.0),s*X,Y,WC-W0,10,Z,'cement',(.7,.68,.63),dens=d,kind='gutter')
for s,y0,gates,t,mat in SW:
    d=light_dens(y0)*1.05;n=2 if mat=='cement' else 1
    g.plane(V(s*(WC+.13),y0,.15),s*X,Y,WL-WC-.13,10,Z,mat,t,dens=d,kind='walk')
    for k in range(5):  # curb stones
        a=y0+k*2;g.lbox(V(s*WC,a,0),V(s*(WC+.13),a+1.985,.158),'concrete',tuple(np.array((.8,.78,.73))*R.uniform(.85,1.1)),f=('x' if s>0 else 'X')+'Z',dens=d*.9,kind='curb')
    if mat=='cement':
        for k in range(1,5):g.box(V(s*(WC+.13),y0+k*2-.006,.15),V(s*WL,y0+k*2+.006,.1512),'flat',(.05,.045,.04),f='Z')
g.plane(V(-100,-110,-.35),X,Y,250,320,Z,'dirt',(.8,.8,.7),dens=.03,kind='far')
# patches of newer asphalt, manholes, cracks sealed with tar
def zr(x):return .046*(1-abs(x)/W0)
for cx,cy,w,h in((-1.5,9.5,1.1,2.6),(1.2,19.5,1.5,1.3),(-.6,27,.8,3.4),(1.6,38,1.6,2.2),(-1.8,47,1.4,1.5),(.9,3.2,.7,1.1)):
    k=22;q=[]
    for i in range(k):
        a=2*math.pi*i/k;f=(abs(math.cos(a))**5+abs(math.sin(a))**5)**(-1/5);x,y=cx+w/2*f*math.cos(a)+R.normal(0,.02),cy+h/2*f*math.sin(a)+R.normal(0,.02);q.append((x,y))
    for i in range(k):
        t=[(cx,cy),q[i],q[(i+1)%k]];g.poly([V(x,y,zr(x)+.004) for x,y in t],'asphalt2',(.95,.93,.92),hint=Z)
for x,y in((.35,7.2),(-.5,33),(.4,58)):g.ph.append(('water_manhole_cover','*',V(x,y,zr(x)-.045),R.uniform(0,3),1))
# ---- poles and wires (left side, as in most Brazilian streets)
PY=[-14,13.2,40.3,66.6,93.5,120]
for i,y in enumerate(PY):pole(L,y,True,i==2)
bl=(.018,.018,.02)
for a,b in zip(PY,PY[1:]):
    x=-4.12;ha,hb=hill(a)*0,0
    n=9
    for dx in(-.85,.3,.85):g.tube(sag(V(x+dx,a,9.05),V(x+dx,b,9.05),.42,n),.0085,'flat',bl,3)
    for k in range(4):g.tube(sag(V(x+.2,a,7.+k*.2),V(x+.2,b,7.+k*.2),.5+.03*k,n),.009,'flat',bl,3)
    for k,(z,sg,r) in enumerate(((5.75,.62,.02),(5.62,.8,.014),(5.55,.95,.011),(5.45,.7,.016))):g.tube(sag(V(x+.14,a,z),V(x+.16+k*.02,b,z+R.uniform(-.05,.05)),sg,n),r,'flat',bl,4)
def drop(y,s,u,v,z,zp=7.2):g.tube(sag(V(-3.95,y,zp),V(s*(WL+v),u,z),.35,9),.009,'flat',bl,3)
for y,s,u,v,z in((13.2,1,8,.3,3.7),(13.2,1,12.5,2.7,5.9),(13.2,-1,5,3.2,4.9),(13.2,-1,22,3.7,3.9),(40.3,1,34,3.7,4.),(40.3,1,45,2.9,3.1),(40.3,-1,37,3.5,6.3),(40.3,1,53,3.5,6.2),(40.3,-1,47,.2,3.5),(66.6,1,62,3.7,4),(66.6,1,74,.2,3.5)):drop(y,s,u,v,z)
# kite caught on the wires
k=V(-3.6,20.5,6.85);a=nz(V(.5,-.2,.84));b=nz(np.cross(a,V(.3,-1,.1)));D=[k+a*.34,k+b*.27,k-a*.3,k-b*.27]
for i,c in((0,(.75,.05,.04)),(1,(.85,.6,.03)),(2,(.75,.05,.04)),(3,(.85,.6,.03))):g.poly([k,D[i],D[(i+1)%4]],'flat',c,hint=V(.3,-1,-.2));g.poly([k,D[i],D[(i+1)%4]],'flat',c,hint=V(-.3,1,.2))
g.tube([k-a*.3,k-a*.6+V(.1,0,0),k-a*.9+V(-.05,.05,0),k-a*1.3+V(.12,0,0)],.012,'flat',(.8,.8,.75),3)
# ---- vegetation
q=bed(L,3.6);tree(q,4.3,[2],1.45,.75,190,.07,(.15,-.1),.42,.8)
q=bed(L,17.3);tree(q,3.7,[3,3,1],1.35,0,130,.065,(.1,.1),.45,.75)
q=bed(Rr,18.6);tree(q,3.9,[1,1,3],1.5,.1,150,.07,(-.1,0),.4,.8)
q=bed(L,26.5);tree(q,4.6,[0],1.7,0,150,.09)
q=bed(Rr,33.2);tree(q,4.2,[0,1],1.7,0,140,.09)
q=bed(L,36.);tree(q,4.,[3],1.5,0,110,.08)
q=bed(Rr,46.5);tree(q,4.6,[2],1.5,.7,120,.08)
for s,y,h,c in((L,50.5,4.6,[0]),(Rr,57,4.4,[3,1]),(L,63.8,4.8,[1]),(Rr,70,4.6,[0]),(L,76,4.4,[3]),(Rr,83,5,[1]),(L,88,5,[0]),(Rr,97,5,[1]),(L,103,4.8,[0]),(L,113,5,[1]),(Rr,116,5,[0])):tree(V(s*4.5,y,.1),h,c,1.7,0,60,.09,size=1.15)
hedge(L,0,.1,3.9,2.55,1.0,[6,6,0],.25,n=42);hedge(L,10,.4,4.2,.95,1.05,[7,1],.45,n=40)
for u in(.7,1.6,2.6,3.3):shrub(V(-5.95,u,.14),R.uniform(.8,1.25),[7,6,1,7][int(u)%4],16)
g.box(V(-6.29,.2,.1),V(-5.5,3.8,.165),'dirt',(.62,.48,.4),f='XyYZ');
for i in range(12):tuft(V(R.uniform(-6.2,-5.55),R.uniform(.3,3.7),.15),R.uniform(.15,.35),4)
for u in(41,42.2,43.5):shrub(V(5.9,u,.14),1.,6,12)
q=V(9.4,43.2,.1);tree(q,6.2,[0,1],2.1,0,150,.12)
for x,y,h in((-21.2,8,7),(-21,27,7.5),(21.3,25,7),(-21.2,46,8),(21.4,62,8),(-21,72,8),(21.4,87,8),(21.4,-2.2,7)):tree(V(x,y,0),h,[int(R.integers(0,2))],2.6,0,70,.16,size=1.6)
# fallen leaves and petals
for i in range(520):
    ty,sx,red=[(3.6,-1,1),(17.3,-1,0),(18.6,1,0),(26.5,-1,0),(33.2,1,0)][int(R.integers(5))];x,y=sx*4.4+R.normal(0,1.1)-sx*.5,ty+R.normal(0,1.7);ax_=abs(x)
    if ax_>6.2 or 3.72<ax_<3.92:continue
    z=.158 if ax_>3.9 else max(.006,zr(x)+.006);a=R.uniform(0,6.28);l=R.uniform(.02,.045);e=V(math.cos(a),math.sin(a),R.uniform(0,.25))*l;f=V(-math.sin(a),math.cos(a),R.uniform(0,.3))*l*.42;c=V(x,y,z)
    g.poly([c-e,c+f,c+e+V(0,0,.008),c-f],'flat',[(.32,.02,.02),(.4,.05,.04)][i%2] if red and R.random()<.6 else [(.22,.13,.045),(.13,.075,.03),(.35,.24,.05),(.1,.12,.03)][i%4],hint=Z)
# weeds along curbs and wall feet
for i in range(150):
    s=R.choice([-1,1]);y=R.uniform(-3,62)**1;c=R.random();x=s*(WC-.03 if c<.45 else WL-.05 if c<.85 else R.uniform(4.1,6));tuft(V(x,y,.0 if c<.45 else .145),R.uniform(.07,.24),4 if R.random()<.65 else 5)
# ---- construction site (as in the reference photo)
def sandpile(c,r,h):
    n=14;m=9;H=lambda a,t:(1-t)**1.15*h*(1+.12*math.sin(3*a+1)+.06*math.sin(7*a))
    pt=lambda i,j:(lambda a,t:np.array(c)+V(math.cos(a)*r*t*(1+.12*math.sin(2*a)),math.sin(a)*r*1.25*t,H(a,t)+.02*math.sin(i*5.1+j*3.7)*(0<j<m)))(2*math.pi*(i%n)/n,j/m)
    P={(i,j):pt(i,j) for i in range(n+1) for j in range(m+1)}
    def Nn(i,j):
        a=2*math.pi*i/n;return nz(V(math.cos(a)*h/r,math.sin(a)*h/r,1 if j else 3)+V(math.sin(i*9.1+j)*.12,math.cos(j*7.3+i)*.12,0))
    for i in range(n):
        for j in range(m):
            I=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];I=I[:3] if j==0 else I;g.poly([P[a] for a in I],'sand',(1.15,1.0,.8),[Nn(*a) for a in I],hint=Z)
sandpile((5.25,12.3,.14),.95,.62)
def block(o,ax=0,dark=1.):   # hollow ceramic block 9x19x29
    lo=np.array(o,float);d=V(.19,.29,.19) if ax==0 else V(.29,.19,.19);t=tuple(np.array((1.,.42,.22))*R.uniform(.62,.85)*dark);g.box(lo,lo+d,'plaster',t,f='xXyYZ')
    for sg in(0,1):
        for i in range(2):
            for j in range(2):
                a,b=.035+i*.07,.03+j*.072
                q=[lo+(V(a+u*.05,d[1]*sg+(.001 if sg else -.001),b+w*.052) if ax==0 else V(d[0]*sg+(.001 if sg else -.001),a+u*.05,b+w*.052)) for u,w in((0,0),(1,0),(1,1),(0,1))]
                g.poly(q,'flat',(.045,.012,.006),hint=(V(0,1 if sg else -1,0) if ax==0 else V(1 if sg else -1,0,0)))
for z in range(5):
    for i in range(5):
        for j in range(4-(z>3)):
            if z==4 and R.random()<.35:continue
            block((4.75+i*.196+R.normal(0,.004),14.2+j*.297+R.normal(0,.006),.15+z*.192))
for a,b in((4.5,13.6),(5.9,13.7),(4.35,14.6)):block((a,b,.15),int(R.integers(2)))
# concrete mixer
def mixer(c):
    c=np.array(c,float);O=(.75,.17,.02);A=nz(V(-.62,-.35,.55));q=c+Z*.78
    g.lathe(q-A*.42,A,[(0,0),(.2,.01),(.3,.08),(.36,.24),(.36,.46),(.33,.56),(.22,.82),(.2,.84),(.18,.82),(.28,.5)],'gloss',O,22);g.lathe(q-A*.42,A,[(.362,.3),(.40,.31),(.40,.37),(.362,.38)],'metal',(.12,.1,.09),26);g.lathe(q-A*.42,A,[(.17,.78),(0,.7)],'flat',(.01,.01,.01),16)
    for sx in(-1,1):
        t=nz(np.cross(A,Z))*sx;g.tube([q+t*.42,c+t*.42+V(.0,0,.35),c+t*.42+V(.3,.1,.02)],.025,'gloss',O,6);g.tube([c+t*.42+Z*.4,c+t*.42+V(-.35,-.15,.02)],.025,'gloss',O,6)
        g.lathe(c+t*.45+V(.3,.1,.14),t,[(.0,-.03),(.14,-.03),(.15,0),(.14,.03),(0,.03)],'flat',(.02,.02,.02),14)
    g.box(q+V(.28,.1,-.2),q+V(.62,.42,.14),'gloss',O);w=q+nz(np.cross(A,Z))*.5;g.lathe(w,nz(np.cross(A,Z)),[(.26,-.012),(.28,0),(.26,.012),(.24,0),(.26,-.012)],'metal',O,18)
    for k in range(3):e=nz(math.cos(k*2.09)*A+math.sin(k*2.09)*np.cross(nz(np.cross(A,Z)),A));g.tube([w,w+e*.26],.01,'metal',O,4)
mixer((5.1,16.5,.14))
g.ph+= [('cement_bag','cement_bag',V(5.85,15.75,.14),.2,1),('cement_bag','cement_bag',V(5.87,15.78,.31),.5,1),('cement_bag','cement_bag',V(5.82,15.72,.48),.05,1),('trashbag','trashbag',V(-4.12,8.9,.15),1,.9),
 ('trashbag','trashbag',V(4.3,31.6,.15),2,.9),('plastic_monobloc_chair_01','plastic_monobloc_chair_01',V(-5.75,21.6,.15),1.75,1),('plastic_monobloc_chair_01','plastic_monobloc_chair_01',V(-5.7,22.5,.15),1.35,1),
('covered_car','*',V(2.55,25.6,0.),.02,1),('wooden_ladder','*',V(6.1,17.7,.15),1.2,1)]
bin_(L,8.2);bin_(Rr,7.6);bin_(L,24);bin_(Rr,36.5);bin_(L,45);bin_(L,55)
# ---- cars
car(2.72,9.7,0.015,(.62,.62,.6));car(-2.75,21.2,math.pi+.01,(.13,.013,.012));car(2.7,34.5,0,(.02,.024,.03));car(2.7,40.2,-.01,(.62,.62,.6),4.1,1.66,1.42);car(-2.7,58,math.pi,(.3,.31,.32));car(2.7,64,0,(.05,.09,.2))
# ---- second row of the neighbourhood (silhouettes)
for s in(-1,1):
    for y in range(-10,130,10):
        _m=mk();x=s*(WL+18+R.uniform(0,5));h=R.choice([3.6,4.2,6.4,7]);c=list(C.values())[R.integers(len(C))];g.lbox(V(x,y+.5,0),V(x+s*8,y+9.5,h),'plaster',c,dens=.12);
        if R.random()<.6:tank((x+s*3,y+4),h,.7,1.)
        if s>0:cut(_m)
_m=mk()
for x in range(-20,21,9):g.lbox(V(x,134,-.5),V(x+8.5,142,3.4+R.uniform(0,1.5)),'plaster',list(C.values())[R.integers(len(C))],dens=.12)
for i in range(7):tree(V(-15+i*5+R.uniform(-1,1),131.5,-.3),R.uniform(4.5,7.5),[int(R.integers(0,2))],2.2,0,55,.13,size=1.5)
cut(_m)
# ---- south end of the street (dead end), own random stream so the approved view does not change
import geo
_st=R.bit_generator.state;n0=len(SW)
h_sobrado(L,-20,C['gelo'],C['cinza'],gry,'104');h_muro(L,-30,C['verde'],brn,2.7,num='96');h_colonial(Rr,-20,C['ocre'],brn,'103');h_muro(Rr,-30,C['branco'],gry,2.7,'lambril',(1.2,5.2),(6.1,7.),C['salmao'],num='91');h_muro(L,-40,C['areia'],gry,2.6,num='88');h_muro(L,130,C['creme'],brn,2.7,num='252')
for y in(-42.6,140):wall(L,y,0,2.6,0,.1,2.6,'plaster',C['bege'],[],.16,.62,cap=(.6,.58,.55))
d=.62
for s in(L,Rr):
    g.plane(V(0,-30,.045),s*X,Y,W0,10,Z,'asphalt',(.6,.585,.565),dens=d,kind='road');g.isl[-1]['cr']=1;g.plane(V(s*W0,-30,.0),s*X,Y,WC-W0,10,Z,'cement',(.7,.68,.63),dens=d,kind='gutter')
for s,y0,gates,t,mat in SW[n0:]:
    g.plane(V(s*(WC+.13),y0,.15),s*X,Y,WL-WC-.13,10,Z,mat,t,dens=d,kind='walk')
    for k in range(5):a=y0+k*2;g.lbox(V(s*WC,a,0),V(s*(WC+.13),a+1.985,.158),'concrete',(.76,.74,.69),f=('x' if s>0 else 'X')+'Z',dens=d*.9,kind='curb')
    for k in range(1,5):g.box(V(s*(WC+.13),y0+k*2-.006,.15),V(s*WL,y0+k*2+.006,.1512),'flat',(.05,.045,.04),f='Z')
for s,y,h_,c in((L,-14.5,4.4,[3]),(Rr,-23,4.3,[1]),(L,-26,4.5,[0])):tree(V(s*4.5,y,.1),h_,c,1.6,0,90,.08)
R.bit_generator.state=_st
COL['b']+=[[5.25,14.95,.55,.75,0],[-5.75,21.6,.3,.3,0],[-5.7,22.5,.3,.3,0],[2.55,25.6,.92,2.25,.02],[6.1,17.7,.4,.35,0],[-5.95,2,.42,1.9,0]];COL['c']+=[[5.25,12.3,.75],[5.1,16.5,.62],[5.85,15.75,.36],[-4.12,8.9,.28],[4.3,31.6,.28]]
# islands far from the start of the street get finer light now that the player walks everywhere
for q in g.isl:
    y=q['o'][1]+(q['a'][1]*q['w']+q['b'][1]*q['h'])/2
    if q['kind']!='far':q['dens']*=(1 if y<28 else .64 if y<55 else .52)/light_dens(y)
BX=47.4;SY,NY=-36.3,136.3
def wsol(q,M,t):
    x0,x1,y0,y1,z0,z1,*gb=q
    if M[0,0]:o=[x0+t[0],x1+t[0],y0+t[1],y1+t[1],z0,z1]+([0,gb[1]+t[0],gb[2]] if gb else [])
    else:o=[y0+t[0],y1+t[0],t[1]-x1,t[1]-x0,z0,z1]+([1,t[1]-gb[1],gb[2]] if gb else [])
    return [round(float(v),3) for v in o]
def done(name,M,t,ends,seg,grid):
    global g,SW,COL,CARS,SOL,KIND
    M=np.array(M,float);an=math.atan2(M[1,0],M[0,0]);w=lambda x,y:(M@V(x,y)+V(*t)).tolist()
    SECT.append(dict(name=name,M=M,t=V(*t),ends=ends,grid=grid,lm=g.lm,isl=g.isl,vl=g.vl,ph=g.ph,
        col=dict(circles=[[*w(x,y),r] for x,y,r in COL['c']],boxes=[[*w(x,y),a,b,c+an] for x,y,a,b,c in COL['b']],cars=[[*w(x,y),a+an,c] for x,y,a,c in CARS],solids=[wsol(q,M,t) for q in SOL],
        street=dict(o=list(t),rot=int(M[0,0]==0),ends=list(ends),seg=seg,ramps=[[s,y0+a,y0+b] for s,y0,gt,_,_ in SW for a,b in gt if b-a>1.5]))))
    print(name,'lm',len(g.lm),'vl',len(g.vl),'ph',len(g.ph),'cars',len(CARS))
    g=Geo();SW=[];SOL=[];KIND={};COL['c'],COL['b'],CARS=[],[],[]
def backyards(runs):
    '''ground, dividing walls and back walls behind the houses. runs: side, start, end, depth, build the back wall'''
    with Keep():
        for s,a,b,D,bw in runs:
            y=a
            while y<b-.01:
                n=min(b,math.floor((y-a0_(a))/10+1e-6)*10+a0_(a)+10);p=F(s,0);k=KIND.get((s,round(y,2)));kb=KIND.get((s,round(y-10,2)))
                if k!=2:g.plane(p(y,6.98 if k!=1 else 12.9,.085),Y,s*X,n-y,D-(6.98 if k!=1 else 12.9),Z,'dirt' if int(y)%3 else 'cement',(.86,.8,.74) if int(y)%3 else (.6,.58,.55),dens=.16,kind='top')
                h=2.1+.13*(int(abs(y)*3)%4)
                if y>a+.01 and not(k and kb):
                    v=.16 if not(k or kb) else 12.9 if 1 in(k,kb) else 16
                    g.lbox(p(y-.06,v,.02),p(y+.06,D,h),'brick' if int(y)%2 else 'plaster',(1,.86,.76) if int(y)%2 else C['gelo'],dens=.22,f='xXyYZ');sol(s,0,y-.06,y+.06,v,D,0,h)
                if k==2 and D>16.4:pass
                if bw and k!=2:g.lbox(p(y,D,.02),p(n,D+.14,2.35),'brick',(1,.86,.76),dens=.22,f='xXyYZ');sol(s,0,y,n,D,D+.14,0,2.35)
                y=n
            for y in(a,b) if bw!=2 else ():g.lbox(p(y-.07,.16,.02),p(y+.07,D,2.4),'plaster',C['bege'],dens=.2,f='xXyYZ');sol(s,0,y-.07,y+.07,.16,D,0,2.4)
def a0_(a):return a if abs(a+42.6)>.01 else -50
def horizon(s,ys):   # roofs further away, seen from the top of the houses
    with Keep():
        for v in(33,46,60):
            for y in ys:h=R.choice([3.4,3.8,6.2,6.8]);x=s*(WL+v+R.uniform(-2,2));g.lbox(V(x,y+R.uniform(.2,1),-.3),V(x+s*9,y+9.4,h),'plaster',list(C.values())[R.integers(len(C))],dens=.05,f='xXyYZ')
backyards([(L,-42.6,142.6,16.4,1),(Rr,-30,130,17.4,2)]);horizon(L,range(-70,170,10))
done('A',[[1,0],[0,1]],(0,0),(-30,130),10,(-24,24.01,-42.5,142.6))

light_dens=lambda y:.62
def h_comercio(s,y0,col,band,name,sub='',num=''):
    KIND[(s,y0)]=1;sol(s,y0,0,10,-.1,13,.1,4.05);d=.62;p=F(s,y0);D=(.8,4.),(5.2,8.6);lot(s,y0,[]);wall(s,y0,0,10,0,.1,3.9,'plaster',col,[(a,b,.1,2.6) for a,b in D],.2,d,back=False)
    for a,b in D:gate(s,y0,a,b,2.6,'slat',(.33,.35,.37),.1)
    for u,nn in((0,-Y),(10,Y)):g.plane(p(u,0,.1),s*X,Z,13,3.8,nn,'plaster',col,dens=d*.7)
    g.lbox(p(-.0,-.1,3.9),p(10,13,4.05),'concrete',(.62,.6,.56),dens=d*.5,f='xXyYZz');g.lbox(p(.25,-.09,2.95),p(9.75,0,3.75),'plaster',band,dens=d)
    g.ph.append(('#txt',name,p(5,-.1,3.27),s,.30,(.85,.83,.76)));sub and g.ph.append(('#txt',sub,p(5,-.1,3.04),s,.11,(.85,.83,.76)))
    n=16
    for i in range(n):   # striped awning
        a,b=.5+9*i/n,.5+9*(i+1)/n;c=(.5,.5,.47) if i%2 else tuple(q*.8 for q in band);P=[p(a,-.02,2.9),p(b,-.02,2.9),p(b,-1.05,2.5),p(a,-1.05,2.5)]
        g.poly(P,'flat',c,hint=Z);g.poly(P,'flat',tuple(q*.7 for q in c),hint=-Z);Q=[P[3],P[2],P[2]-Z*.17,P[3]-Z*.17]
        for h in(1,-1):g.poly(Q,'flat',c,hint=-s*X*h)
    for i,(u,v) in enumerate(((1.5,-.55),(2.5,-.5),(3.3,-.62))):
        q=p(u,v,.15);g.ph.append(('plastic_monobloc_chair_01','plastic_monobloc_chair_01',q,(-math.pi/2 if s>0 else math.pi/2)+R.uniform(-.5,.5),1));COL['b'].append([q[0],q[1],.28,.28,0])
    with Keep():
        g.plane(p(0,13,.1),Y,Z,10,3.8,s*X,'plaster',col,dens=d*.3)
        if 'BARBEARIA' in name:   # striped pole
            q=p(4.75,-.16,1.55);g.lathe(q,Z,[(.0,0),(.1,.0),(.1,.07),(.075,.09)],'metal',(.6,.6,.6),14);g.lathe(q+Z*.67,Z,[(.075,0),(.1,.02),(.1,.09),(0,.12)],'metal',(.6,.6,.6),14);g.box(q+V(-.03,-.02,.02),q+V(.03,.02,.06)+s*X*.16,'metal',(.4,.4,.4));K_=((.8,.8,.78),(.55,.03,.03),(.8,.8,.78),(.03,.07,.35))
            for i in range(16):
                for j in range(12):
                    A=lambda a,b:q+V(.075*math.cos(a*math.pi/8),.075*math.sin(a*math.pi/8),.09+b*.58/12);g.poly([A(i,j),A(i+1,j),A(i+1,j+1),A(i,j+1)],'gloss',K_[((i+j)//2)%4],hint=V(math.cos((i+.5)*math.pi/8),math.sin((i+.5)*math.pi/8),0))
    tank(p(7,6,0)[:2],4.05,.7,1.);meter(s,y0,4.4,0,1.05);number(s,y0,9.2,1.8,num);aircon(s,y0,9.3,0,2.35) if 0 else None
def house(k,s,y0,rc,num):
    c=C[rc[0]];c2=C[rc[1]];gc=(wht,brn,gry,blk,wt2)[int(R.integers(5))]
    if k=='m':h_muro(s,y0,c,gc,R.uniform(2.5,2.85),R.choice(['slat','lambril','bars']),bc=c2,bh=R.uniform(3.9,4.4),num=num,ef=R.random()<.4,upper=(.3,4.6,5.1,c2) if R.random()<.3 else None)
    elif k=='c':h_colonial(s,y0,c,gc,num)
    elif k=='s':h_sobrado(s,y0,c,c2,gc,num,R.random()<.5)
    elif k=='f':h_frente(s,y0,c,gc,num,R.random()<.3)
    elif k=='o':h_obra(s,y0,num)
def seq(plan,s,ys,n0):
    ks=[k for k in C if k not in('terra',)]
    for i,(k,y) in enumerate(zip(plan,ys)):
        a=ks[(i*5+(3 if s>0 else 0))%len(ks)];b=ks[(i*7+4)%len(ks)];num=str(n0+i*12+int(R.integers(5))*2)
        if k in COM:h_comercio(s,y,C[a],*COM[k],num)
        else:house(k,s,y,(a,b),num)
COM={'1':(srgb('#a3281c'),'MERCADO SETVALLEY','FRIOS   BEBIDAS   HORTIFRUTI'),'2':(srgb('#1f5a3a'),'BAR DO PORTUGUÊS','PORÇÕES E CERVEJA GELADA'),'3':(srgb('#1d3f78'),'BORRACHARIA SETVALLEY','24 HORAS'),'4':(srgb('#17191d'),'RAMOS BARBEARIA','CORTE   BARBA   SOBRANCELHA')}
def walks():
    d=.65
    for s,y0,gates,t,mat in SW:
        g.plane(V(s*(WC+.13),y0,.15),s*X,Y,WL-WC-.13,10,Z,mat,t,dens=d,kind='walk')
        for k in range(5):a=y0+k*2;g.lbox(V(s*WC,a,0),V(s*(WC+.13),a+1.985,.158),'concrete',tuple(np.array((.8,.78,.73))*R.uniform(.85,1.1)),f=('x' if s>0 else 'X')+'Z',dens=d*.9,kind='curb')
        if mat=='cement':
            for k in range(1,5):g.box(V(s*(WC+.13),y0+k*2-.006,.15),V(s*WL,y0+k*2+.006,.1512),'flat',(.05,.045,.04),f='Z')
def road(a,n,seg):
    for i in range(n):
        for s in(L,Rr):
            g.plane(V(0,a+i*seg,.045),s*X,Y,W0,seg,Z,'asphalt',(.6,.585,.565),dens=.65,kind='road');g.isl[-1]['cr']=1;g.plane(V(s*W0,a+i*seg,.0),s*X,Y,WC-W0,seg,Z,'cement',(.7,.68,.63),dens=.65,kind='gutter')
def patches(l):
    for cx,cy,w,h in l:
        k=20;q=[]
        for i in range(k):
            a=2*math.pi*i/k;f=(abs(math.cos(a))**5+abs(math.sin(a))**5)**(-1/5);q.append((cx+w/2*f*math.cos(a)+R.normal(0,.02),cy+h/2*f*math.sin(a)+R.normal(0,.02)))
        for i in range(k):g.poly([V(x,y,zr(x)+.004) for x,y in((cx,cy),q[i],q[(i+1)%k])],'asphalt2',(.95,.93,.92),hint=Z)
def poles(PY,s=-1):
    for i,y in enumerate(PY):pole(s,y,True,i==len(PY)//2)
    for a,b in zip(PY,PY[1:]):
        x=s*4.12;n=9
        for dx in(-.85,.3,.85):g.tube(sag(V(x+dx,a,9.05),V(x+dx,b,9.05),.42,n),.0085,'flat',bl,3)
        for k in range(4):g.tube(sag(V(x-s*.2,a,7.+k*.2),V(x-s*.2,b,7.+k*.2),.5+.03*k,n),.009,'flat',bl,3)
        for k,(z,sg,r) in enumerate(((5.75,.62,.02),(5.62,.8,.014),(5.45,.7,.016))):g.tube(sag(V(x-s*.14,a,z),V(x-s*(.16+k*.02),b,z+R.uniform(-.05,.05)),sg,n),r,'flat',bl,4)
def weeds(n,y0,y1):
    for i in range(n):
        s=R.choice([-1,1]);y=R.uniform(y0,y1);c=R.random();tuft(V(s*(WC-.03 if c<.45 else WL-.05),y,.0 if c<.45 else .145),R.uniform(.07,.26),4 if R.random()<.65 else 5)
def leaves(spots,n):
    for i in range(n):
        sx,ty=spots[int(R.integers(len(spots)))];x,y=sx*4.4+R.normal(0,1.1)-sx*.5,ty+R.normal(0,1.7);ax_=abs(x)
        if ax_>6.2 or 3.72<ax_<3.92:continue
        z=.158 if ax_>3.9 else max(.006,zr(x)+.006);a=R.uniform(0,6.28);l=R.uniform(.02,.045);e=V(math.cos(a),math.sin(a),.1)*l;f=V(-math.sin(a),math.cos(a),.15)*l*.42;c=V(x,y,z)
        g.poly([c-e,c+f,c+e+V(0,0,.008),c-f],'flat',[(.22,.13,.045),(.13,.075,.03),(.35,.24,.05),(.1,.12,.03)][i%4],hint=Z)
def trees(l,n=105):
    for i,(s,y) in enumerate(l):q=bed(s,y);k=[([0],0),([2],.7),([1,3],0),([3],0),([0,1],.1)][(i*3+int(R.integers(2)))%5];tree(q,R.uniform(3.8,4.9),k[0],R.uniform(1.35,1.75),k[1],n,.08,(R.uniform(-.15,.15),R.uniform(-.1,.1)))
    leaves(l,26*len(l))
def rows(s,ys):
    for y in ys:
        x=s*(WL+18+R.uniform(0,4));h=R.choice([3.6,4.2,6.4,7]);g.lbox(V(x,y+.5,0),V(x+s*8,y+9.5,h),'plaster',list(C.values())[R.integers(len(C))],dens=.12)
        if R.random()<.5:tank((x+s*3,y+4),h,.7,1.)
        if R.random()<.35:tree(V(s*(WL+15.5),y+R.uniform(0,9),0),R.uniform(6,7.5),[int(R.integers(0,2))],2.4,0,50,.15,size=1.6)
def junction(cy,sg,sb):
    q=lambda u,v,z=0.:V(sb*u,cy+sg*v,z);A,B=sb*X,sg*Y;ga=(.7,.68,.63)
    g.plane(q(-3.3,-3.3),A,B,9.6,9.6,Z,'asphalt',(.6,.585,.565),dens=.65,kind='road');g.plane(q(-3.75,-3.75),A,B,10.05,.45,Z,'cement',ga,dens=.65,kind='gutter');g.plane(q(-3.75,-3.3),A,B,.45,9.6,Z,'cement',ga,dens=.65,kind='gutter')
    g.plane(q(-6.3,-6.3,.1475),A,B,2.6,2.6,Z,'cement',(.74,.72,.68),dens=.5,kind='top');n=12;rs=(0,.6,1.2,1.8,2.42)
    f=lambda r,i,z:q(6.3-r*math.cos(i/n*math.pi/2),6.3-r*math.sin(i/n*math.pi/2),z)
    for i in range(n):
        for a,b in zip(rs,rs[1:]):g.poly([f(a,i,.15),f(b,i,.15),f(b,i+1,.15)]+([f(a,i+1,.15)] if a else []),'cement',(.76,.74,.7),hint=Z)
        g.poly([f(2.42,i,.158),f(2.55,i,.158),f(2.55,i+1,.158),f(2.42,i+1,.158)],'concrete',(.78,.76,.71),hint=Z);g.poly([f(2.55,i,0),f(2.55,i+1,0),f(2.55,i+1,.158),f(2.55,i,.158)],'concrete',(.76,.74,.69),hint=f(2.55,i,0)-f(0,0,0))
def cross(name,cy,sb,seed,plan,mural,n0):   # street along world x; sb = side of the block
    R.bit_generator.state=np.random.default_rng(seed).bit_generator.state;so=-sb
    seq(plan,so,[-6.3+10*i for i in range(6)],n0);walks();road(6.3,4,8.7);junction(0,1,sb);junction(BX,-1,sb)
    g.plane(V(sb*(WC+.13),6.3,.15),sb*X,Y,WL-WC-.13,34.8,Z,'cement',(.74,.72,.68),dens=.65,kind='walk')
    for k in range(17):a=6.3+k*34.8/17;g.lbox(V(sb*WC,a,0),V(sb*(WC+.13),a+2.035,.158),'concrete',tuple(np.array((.8,.78,.73))*R.uniform(.85,1.1)),f=('x' if sb>0 else 'X')+'Z',dens=.6,kind='curb');g.box(V(sb*(WC+.13),a-.006,.15),V(sb*WL,a+.006,.1512),'flat',(.05,.045,.04),f='Z')
    W=((0,11.4,2.6,'plaster',C[mural[0]]),(11.4,23.2,3.05,'brick',(1,.86,.76)),(23.2,34.8,2.75,'plaster',C[mural[1]]))
    for a,b,h,m,c in W:wall(sb,6.3,a,b,0,.1,h,m,c,[(a+4,a+7.2,.1,2.5)] if m=='brick' else [],.16,.62,cap=(.6,.58,.55))
    gate(sb,6.3,15.4,18.6,2.5,'lambril',gry);g.ph.append(('#txt',mural[2],F(sb,6.3)(5.6,-.012,1.35),sb,.42,mural[3]));hedge(sb,6.3,24,32,2.5,1.,[6,6,0],.25,n=60)
    poles([-1.,20.,45.5] if sb<0 else [1.,24.,46.],so)
    trees([(sb,17.4),(sb,33.),(so,13.95 if so>0 else 6.2),(so,36.2)]);weeds(60,6.6,40.8);patches([(1.3,14,1.2,2.2),(-1.4,30,1.,3.)]);g.ph.append(('water_manhole_cover','*',V(.3,22.,zr(.3)-.045),1.,1));bin_(so,3.9);bin_(so,23.9)
    rows(so,range(-26,70,10));backyards([(so,-6.3,53.7,16.4,1)]);horizon(so,range(-46,100,10))
import json
cross('S',SY,-1,21,['m','2','c','f','m','m'],('azul','creme','VENDE-SE',(.12,.02,.02)),12);car(2.7,19,0,(.45,.3,.03));car(-2.7,29.,math.pi,(.62,.62,.6))
done('S',[[0,1],[-1,0]],(0,SY),(6.3,41.1),8.7,(-6.25,24.01,-6.5,54.))
cross('N',NY,1,22,['m','s','4','m','c','m'],('verde','rosa','JESUS TE AMA',(.03,.05,.2)),14);car(-2.7,22,math.pi,(.02,.05,.13));car(2.7,33,.01,(.3,.31,.32))
done('N',[[0,1],[-1,0]],(0,NY),(6.3,41.1),8.7,(-24.,6.26,-6.5,54.))
R.bit_generator.state=np.random.default_rng(23).bit_generator.state
seq('mcfmsmocm1mcsfmm',L,range(-30,130,10),21);seq('mfmc3smmcofmscmfcm',Rr,range(-40,140,10),18);walks();road(-30,16,10)
for y in(-42.6,140):wall(Rr,y,0,2.6,0,.1,2.6,'plaster',C['bege'],[],.16,.62,cap=(.6,.58,.55))
poles([-28,0,30,60,90,127.8]);trees([(s,y+2.5) for s,y in((L,-20),(Rr,-10),(L,10),(Rr,30),(L,40),(Rr,50),(L,70),(Rr,80),(L,100),(Rr,110))],95);weeds(170,-30,130)
patches([(1.4,-12,1.1,2.4),(-1.2,24,1.6,1.4),(.7,57,.8,3.6),(-1.6,93,1.3,2.2)]);[g.ph.append(('water_manhole_cover','*',V(.3,y,zr(.3)-.045),1.,1)) for y in(-5,48,101)]
for s,y in((Rr,-20),(L,20),(Rr,40),(L,80),(Rr,100)):bin_(s,y-.1)
g.ph.append(('covered_car','*',V(2.6,64,0),.02,1));COL['b'].append([2.6,64,.92,2.25,.02])
for x,y,a,c in((2.72,-3,0,(.13,.013,.012)),(-2.72,16,math.pi,(.5,.5,.5)),(-2.7,47,math.pi,(.05,.09,.2)),(2.72,86,0,(.62,.62,.6)),(-2.72,112,math.pi,(.02,.09,.05))):car(x,y,a,c)
rows(Rr,range(-40,140,10));backyards([(Rr,-42.6,142.6,16.4,1),(L,-30,130,17.4,0)]);horizon(Rr,range(-70,170,10))
done('B',[[1,0],[0,1]],(BX,0),(-30,130),10,(-23.75,24.01,-42.5,142.6))
ky=np.arange(-65,167.6,2.5);json.dump(dict(home=HOME,BX=BX,SY=SY,NY=NY,hill=[float(ky[0]),2.5,[round(float(q),4) for q in hill(ky)]],sectors={q['name']:q['col'] for q in SECT}),open(S+'/out/cidade.json','w'))
import pickle;pickle.dump((SECT,LAMPS),open(S+'/out/geo.pkl','wb'))
