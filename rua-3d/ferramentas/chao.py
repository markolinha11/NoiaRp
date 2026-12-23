# ================= THE NEIGHBOURHOOD GROUND (from the site plan), empty lots, park, trees =================
import mapbox_earcut as ec,cv2,shapely
from shapely.geometry import Polygon,Point,LineString,MultiPolygon,box as Bx
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
_D=pickle.load(open(S+'/out/mapa2.pkl','rb')) if 'pickle' in globals() else __import__('pickle').load(open(S+'/out/mapa2.pkl','rb'))
import pickle
QB,QG,LIM,K_=_D['B'],_D['G'],_D['LIM'],_D['K'];NOME=_D['NOME'];mp=lambda x,y:((x-1131.2)*K_,143.55-(y-73.7)*K_)
R.bit_generator.state=np.random.default_rng(77).bit_generator.state;g=Geo();MS=[];XC=-850;polys=lambda q:[k for k in getattr(q,'geoms',[q]) if k.geom_type=='Polygon' and k.area>.0004]
HS=[Bx(-26,-30,26,130),Bx(26,-30,78,130)]+[Bx(a,SY+6.3,b,-30) for a,b in GR['S']]+[Bx(a,NY+6.3,b,NY+25.4) for a,b in GR['N']]
CUT=unary_union(HS);CUTB=CUT.buffer(.02)
blk_=unary_union([b['curb'] for b in QB.values()]+[b['curb'] for b in QG.values()]);VG=LIM.buffer(2.2,join_style=2,mitre_limit=2).difference(LIM)
LAG=np.array(QG['lagoa1']['curb'].centroid.coords[0]);LR=66*K_
def dz(x,y):r=np.hypot(x-LAG[0],y-LAG[1]);t=np.clip((LR-4-r)/11,0,1);return -1.9*t*t*(3-2*t)
SURF=[]   # polygon, material, tint, height, type
def surf(q,mat,tint,z=.15,ty=1,cut=True):
    if cut:q=q.difference(CUTB if cut is True else cut)
    for k in polys(q):SURF.append((k,mat,tint,z,ty))
road_t,cem,grs,grs2=(.6,.585,.565),(.74,.72,.68),(.92,1.,.85),(.78,.92,.72)
gut=blk_.buffer(.45).union(LIM.exterior.buffer(.45)).intersection(LIM).difference(blk_);surf(gut,'cement',(.7,.68,.63),0,0);surf(LIM.difference(blk_).difference(gut),'asphalt',road_t,0,0)
APR=unary_union([Bx(a,-56,b,SY+6.4) for a,b in GR['S']]+[Bx(a,152,b,NY+6.4) for a,b in GR['N']]).buffer(.6,join_style=2).buffer(-.6,join_style=2)
MEU={(25,32),(25,37),(108,24),(108,25),(108,26)};CAL=unary_union([Bx(300,-10.6,312,.6),Bx(292.3,-58,312,-29.6)]);GIR=lambda x0,y0,x1,y1:Polygon([tuple(MH@V(a,b)+TH) for a,b in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]);CAL=CAL.union(GIR(-6.6,-.02,-3.6,5.3)).union(GIR(-6.6,WH,-3.6,3*WH+.1)).difference(GIR(-5.35,2*WH+WH/2-1.25,-4.3,2*WH+WH/2+1.55));LOTS=[];lk=('mato','mato','grama','mato','dirt','mato')
NOVO=None
for n,b in QB.items():
    if n>100 and NOVO is None:NOVO=R.bit_generator.state;R.bit_generator.state=np.random.default_rng(91).bit_generator.state
    c,i=b['curb'],b['inner'];pv=c.difference(i);e1,e2=c.buffer(-.13),c.buffer(-1.05);surf(pv.difference(e1),'concrete',(.78,.76,.71),.158);st=pv.intersection(e1).difference(e2);ap_=APR.union(CAL) if n in(25,108) else APR;surf(st.difference(ap_),'grama',grs,ty=2);surf(st.intersection(ap_),'cement',cem);surf(pv.intersection(e2),'cement',cem)
    rest=i;sep=unary_union([q.exterior.buffer(.055,join_style=2) for q in b['lots']]).intersection(i) if b['lots'] else Polygon()
    for j,q in enumerate(b['lots']):
        m_=lk[(j*7+n*5+j//3)%6];t=R.uniform(.82,1.08)
        if (n,j+1) in MEU:m_='cement'
        if (n,j+1)==(108,27):m_='grama';t*=1.15
        surf(q.difference(sep).difference(APR),m_,dict(mato=(.95*t,.93*t,.82*t),grama=(.9*t,.92*t,.8*t),cement=(.62,.6,.57),dirt=(.95*t,.85*t,.78*t))[m_],ty=dict(cement=1,dirt=3,mato=5,grama=2)[m_])
        if q.difference(CUT).area>.65*q.area:LOTS.append((n,j+1,q,c))
    surf(sep.difference(APR),'concrete',(.86,.84,.8));surf(i.intersection(APR),'cement',cem);rest=rest.difference(unary_union(b['lots']+[sep]).buffer(.001))
    if 'green' in b:surf(b['green'].difference(sep),'grama',grs2,ty=2);rest=rest.difference(b['green'].buffer(.001))
    surf(rest,'grama',grs2,ty=2)
R.bit_generator.state=NOVO;NOVO=None
# park pieces
px=lambda *c:[mp(*q) for q in c];pw=1.25;cc=mp(1232.5,500.5);ln_=lambda *c:LineString(px(*c))
def curve(*c):
    c=np.array(c,float)
    for _ in range(3):d=c[1:];q=c[:-1];c=np.concatenate([c[:1],np.stack([q*.75+d*.25,q*.25+d*.75],1).reshape(-1,2),c[-1:]])
    return LineString([mp(*q) for q in c]).buffer(pw,cap_style=2)
PATH=unary_union([Point(cc).buffer(54.2+pw,48).difference(Point(cc).buffer(54.2-pw,48)),curve((1194,437),(1204,410),(1206,392),(1200,370),(1190,358),(1172,351),(1150,347)),curve((1196,366),(1201,356),(1203,345)),curve((1272,438),(1285,444),(1312,438)),curve((1303,494),(1309,482),(1334,462)),curve((1316,481),(1317,500),(1328,517),(1345,521),(1362,524),(1374,534),(1384,543),(1405,546),(1445,538)),curve((1380,540),(1378.5,553),(1372,570)),curve((1196,437),(1201,444),(1203.5,452.5)),curve((1204,549),(1197.5,560))])
crt=lambda x,y,w,h:Bx(mp(x,y)[0]-w/2,mp(x,y)[1]-h/2,mp(x,y)[0]+w/2,mp(x,y)[1]+h/2);QD,SD,CP=crt(1219.2,465.2,28,18.5),crt(1183.1,500.8,23.6,14.5),crt(1224,535.2,39.4,23)
GRV=unary_union([Polygon(px((1270,372),(1262,385),(1259,402.5),(1264,420),(1277,433),(1304,436),(1330,440),(1290,370))),Polygon(px((1166,345),(1185,357),(1194.5,364),(1202,345))),Polygon(px((1207,410),(1230,404),(1238,424),(1212,428))),Polygon(px((1302,494),(1318,494),(1322,520),(1304,524)))])
for n,b in QG.items():
    c=b['curb'];w=1.8 if b['kind'] in('mata','parque','lagoa') else .45;e1,e2=c.buffer(-.13),c.buffer(-w);surf(c.difference(e1),'concrete',(.78,.76,.71),.158);surf(e1.difference(e2),'cement' if w>1 else 'concrete',cem);i=e2
    if n=='parque':
        west=Bx(-400,-400,mp(1150,0)[0],0);courts=unary_union([QD.buffer(2,join_style=2),SD.buffer(.25,join_style=2)]);pt=PATH.intersection(i).difference(courts);surf(pt,'cement',(.8,.78,.74));i=i.difference(pt)
        surf(QD.buffer(2,join_style=2).difference(QD),'cement',(.16,.3,.12));surf(QD,'cement',(.85,.33,.08));surf(SD.buffer(.25,join_style=2).difference(SD),'concrete',(.8,.78,.72));surf(SD,'sand',(1.15,1.05,.9),ty=4);i=i.difference(courts)
        gv=GRV.intersection(i);surf(gv,'sand',(.85,.83,.8),ty=4);i=i.difference(gv)
        surf(CP.intersection(i),'grama',(.62,.95,.5),ty=2);i=i.difference(CP);surf(i.intersection(west),'grama',grs2,ty=2);surf(i.difference(west),'grama',(1.,1.12,.8),ty=2)
    elif b['kind']!='lagoa':surf(i,'grama',grs2 if b['kind']=='mata' else grs,ty=2)
vin=LIM.buffer(.13).difference(LIM);surf(vin,'concrete',(.78,.76,.71),.158);surf(VG.difference(vin),'grama',grs,ty=2)
# ---- triangles, cut at the bends of the relief and grouped for culling
T0=time.time() if 'time' in globals() else 0
# tiles: three of 500 m for the first plan, two of 600 m for Setvalley 1 and 2
TIL=[(-850,-290,500),(-350,-290,500),(150,-290,500),(-400,-890,600),(200,-890,600)]
def tile(x,y=0):return min(2,max(0,int((x-XC)//500))) if y>=-290 else 3 if x<200 else 4
RAW={i:{} for i in range(5)}
def put(P,n,mat,tint,I):   # P: (n,3) with height above the street
    x,y=P[:,0].mean(),P[:,1].mean();ti=tile(x,y);x0,y0_,sz_=TIL[ti];ch=int((x-XC)//250) if ti<3 else int((x-x0)//300)*2+int((y-y0_)//300);d=RAW[ti].setdefault(f'{mat}~{ch}',dict(P=[],N=[],U=[],T=[],L=[],I=[],n=0));Q=P.copy();Q[:,2]+=hill(P[:,1])
    d['P'].append(Q);d['N'].append(np.broadcast_to(n,P.shape) if np.ndim(n)==1 else n);d['U'].append(P[:,:2]/TILE[mat]);d['T'].append(np.tile(np.array(tint,float),(len(P),1)));d['L'].append(np.clip((P[:,:2]-[x0,y0_])/sz_,0,1));d['I'].append(np.asarray(I)+d['n']);d['n']+=len(P)
cells=[Bx(XC-10 if i==0 else XC+i*100,y,XC+i*100+100+(10 if i==14 else 0),y+10) for i in range(15) for y in range(-900,200,10)];tr=STRtree(cells);nt=0
for q,mat,tint,z,ty in SURF:
    if not q.is_valid:q=q.buffer(0)
    for j in tr.query(q,predicate='intersects'):
        for k in polys(q.intersection(cells[j])):
            rg=[np.array(r.coords)[:-1] for r in(shapely.geometry.polygon.orient(k).exterior,*shapely.geometry.polygon.orient(k).interiors)];v=np.concatenate(rg);I=ec.triangulate_float64(v,np.cumsum([len(r) for r in rg]).astype(np.uint32)).reshape(-1,3).astype(int)
            if not len(I):continue
            a,b_,c=v[I[:,0]],v[I[:,1]],v[I[:,2]];s_=(b_[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b_[:,1]-a[:,1])*(c[:,0]-a[:,0]);I[s_<0]=I[s_<0][:,::-1];I=I[np.abs(s_)>1e-7];put(np.column_stack([v,np.full(len(v),z)]),Z,mat,tint,I.ravel());nt+=len(I)
# detention pond: a grass bowl
c=QG['lagoa1']['curb'].buffer(-1.8);r0=LR-1.8;rs=[r0]+[LR-4-11*t for t in np.linspace(0,1,8)]+[LR-22,14,0];ns=64
for a,b_ in zip(rs,rs[1:]):
    for i in range(ns):
        q0,q1=2*math.pi*i/ns,2*math.pi*(i+1)/ns;v=np.array([(LAG[0]+r*math.cos(q),LAG[1]+r*math.sin(q)) for r,q in((a,q0),(a,q1),(b_,q1),(b_,q0))]);zz=.15+dz(v[:,0],v[:,1]);h=.05;nn=np.column_stack([-(dz(v[:,0]+h,v[:,1])-dz(v[:,0]-h,v[:,1]))/(2*h),-(dz(v[:,0],v[:,1]+h)-dz(v[:,0],v[:,1]-h))/(2*h),np.ones(4)]);nn/=np.linalg.norm(nn,axis=1,keepdims=True);put(np.column_stack([v,zz]),nn,'grama',grs2,[0,1,2,0,2,3] if b_ else [0,1,2])
print('chao tris',nt,{k:sum(d['n'] for d in v.values()) for k,v in RAW.items()})
# ---- details with light per vertex, one bucket per tile
VT={i:Geo() for i in range(5)};SOLM=[];CIR=[];BXM=[]
def on(x,y=0):
    global g;g=VT[tile(x,y)];return g
def msol(*q):SOLM.append([round(float(v),3) for v in q])
def curbs(ring,sg):
    c=np.array(ring.coords)
    for a,b_ in zip(c,c[1:]):
        L_=np.linalg.norm(b_-a);ts={0.,1.,*np.arange(1,int(L_/8)+1)*8/max(L_,8.0001)}
        if abs(b_[1]-a[1])>1e-6:ts|={(yy-a[1])/(b_[1]-a[1]) for yy in np.arange(math.ceil(min(a[1],b_[1])/10)*10,max(a[1],b_[1]),10)}
        ts=sorted(t for t in ts if 0<=t<=1)
        for t0,t1 in zip(ts,ts[1:]):
            p,q=a+(b_-a)*t0,a+(b_-a)*t1;m_=Point((p+q)/2)
            if t1-t0<1e-6 or CUT.buffer(-.05).contains(m_) or(sg<0 and blk_.buffer(.05).contains(m_)) or(sg>0 and LIM.exterior.distance(m_)<.03):continue
            n=np.array([q[1]-p[1],p[0]-q[0],0])*sg;on(m_.x,m_.y).poly([V(*p,0),V(*q,0),V(*q,.158),V(*p,.158)],'concrete',(.76,.74,.69),hint=n)
for u in polys(blk_):
    u=shapely.geometry.polygon.orient(u);curbs(u.exterior,1)
curbs(shapely.geometry.polygon.orient(LIM).exterior,-1)
# lot markers, number plates, street trees
cellL=lambda i:(i%8/16,1-(i//8+1)*48/1024,(i%8+1)/16,1-(i//8)*48/1024);cellN=lambda i:(i%4/8,.5-(i//4+1)*64/1024,(i%4+1)/8,.5-(i//4)*64/1024);cellS=lambda i:(.5+i%8/16,1-(i//8+1)*48/1024,.5+(i%8+1)/16,1-(i//8)*48/1024)
def plate(p,e,w,h,uv,back=True):   # p: centre, e: right-hand direction seen from the front
    n=np.cross(e,Z);x0,y0,x1,y1=uv;P=lambda k:[p-e*w/2-Z*h/2+n*k,p+e*w/2-Z*h/2+n*k,p+e*w/2+Z*h/2+n*k,p-e*w/2+Z*h/2+n*k];g.poly(P(0),'placa',(1,1,1),[n]*4,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],hint=n);back and g.poly(P(-.012),'metal',(.35,.36,.37),hint=-n)
TREES=[];seen=set();stk=set()
APB=APR.buffer(.5);frL=[]
for n,j,q,c in LOTS:
    if n>100 and NOVO is None:NOVO=R.bit_generator.state;R.bit_generator.state=np.random.default_rng(92).bit_generator.state
    co=np.array(q.exterior.coords);ext=c.exterior;f=[(a,b_) for a,b_ in zip(co,co[1:]) if 2.2<ext.distance(Point(a))<2.9 and 2.2<ext.distance(Point(b_))<2.9 and np.linalg.norm(b_-a)>.05]
    ang=lambda i:co[i%(len(co)-1)]
    for i in range(len(co)-1):
        a,b_,d=ang(i-1),ang(i),ang(i+1);u,w=nz(b_-a),nz(d-b_)
        if u@w<.8:
            k=(round(b_[0]*2),round(b_[1]*2))
            if any((k[0]+x,k[1]+y) in stk for x in(-1,0,1) for y in(-1,0,1)) or CUT.buffer(.3).contains(Point(b_)):continue
            stk.add(k)
            if n in(25,108) and any(QB[k_]['lots'][w-1].buffer(.3).contains(Point(b_)) for k_,w in MEU if k_==n):continue
            on(b_[0],b_[1]).box(V(b_[0]-.045,b_[1]-.045,.1),V(b_[0]+.045,b_[1]+.045,.55),'concrete',(.95,.94,.9),f='xXyYZ')
    if not f:continue
    a,b_=max(f,key=lambda e:np.linalg.norm(e[1]-e[0]));m_=(a+b_)/2;ne=np.array(nearest_points(ext,Point(m_))[0].coords[0]);o=nz(ne-m_);p=m_-o*.45;e=V(-o[1],o[0],0)
    on(p[0],p[1]) if (n,j) not in MEU|{(108,27)} else globals().update(g=Geo());g.box(V(p[0]-.02,p[1]-.02,.1),V(p[0]+.02,p[1]+.02,1.),'metal',(.5,.5,.5),f='xXyY');O=V(o[0],o[1],0)*.03;plate(V(*p,1.12)+O,e,.5,.19,cellL(n-1) if n<100 else cellS(n-101));plate(V(*p,.93)+O,e,.5,.19,cellL(39+j) if n<100 else cellS(38+j))
    for h in f[:1]+f[-1:]:
        for w in h:
            ne=np.array(nearest_points(ext,Point(w))[0].coords[0]);o=nz(ne-w);t=ne-o*.62;k=Point(t)
            dm=6.2 if n<100 else 8.6
            if any(abs(t[0]-x)<dm and abs(t[1]-y)<dm for x,y,*_ in TREES) or CUT.buffer(1).contains(k) or APB.contains(k):continue
            TREES.append((float(t[0]),float(t[1]),int(R.integers(5)),float(R.uniform(.85,1.12)),.15))
R.bit_generator.state=NOVO
for xs,y in((GR['S'],-55.0),(GR['N'],152.65)):
    for a,b_ in xs:
        for x in(a+.3,b_-.3)[:1 if b_-a<11 else 2]:TREES.append((x,y,int(R.integers(5)),1.,.15))
TREES=[q for q in TREES if not CAL.buffer(-.4).contains(Point(q[0],q[1])) and not GIR(-6.6,-.5,-3.6,3*WH+16).contains(Point(q[0],q[1]))];STN=len(TREES)
for x,y,r in json.load(open(S+'/out/arv.json')):   # as drawn on the plan
    if r<3.2:TREES.append((x,y,int(R.integers(5)),float(R.uniform(.7,.95)),.15))
    else:TREES.append((x,y,5+int(R.integers(3)),float(np.clip(r/5.,.75,1.6)),.15))
for x,y,*_ in TREES:CIR.append([round(x,2),round(y,2),.16 if len(CIR)<STN else .28])
# trees beyond the fence
OUT=LIM.buffer(85).difference(LIM.buffer(7));x0,y0,x1,y1=OUT.bounds;pb=shapely.prepared.prep(OUT);k=0
while k<470:
    x,y=R.uniform(x0,x1),R.uniform(y0,y1)
    if pb.contains(Point(x,y)):TREES.append((x,y,5+int(R.integers(3)),float(R.uniform(.8,1.5)),.05));k+=1
# ---- poles and wires on the other streets
POLES=[];NM=['RUA PROJETADA %d'%i for i in range(1,28)]+['AVENIDA PROJETADA 1','AVENIDA PROJETADA 3','AVENIDA PROJETADA 4','ROTATÓRIA 1']
def line(ps,ax,sg):   # ps: street-centre positions; the pole stands 4.12 m to the left / to the north
    prev=None
    for x,y in ps:
        POLES.append((x,y,ax));p=V(x-4.12,y,0) if ax==0 else V(x,y+4.12,0);CIR.append([round(p[0],2),round(p[1],2),.17])
        if prev is not None and np.linalg.norm(p-prev)<62:
            on(p[0]);q=V(1,0,0) if ax==0 else V(0,-1,0);w=lambda o,z,s_,r:g.tube(sag(prev+q*o+Z*z,p+q*o+Z*z,s_,5),r,'flat',bl,3)
            for o in(-.85,.3,.85):w(o,9.05,.42,.0095)
            for z in(7.,7.3,7.6):w(.2,z,.5,.01)
            for z,s_,r in((5.75,.62,.02),(5.5,.8,.013)):w(.14,z,s_,r)
        prev=p
cr=lambda n:QB[n]['curb'].bounds
for n in(13,14,15,17,20,22,23,24,25,31):line([(cr(n)[2]+3.75,y) for y in(-37,-3 if n!=25 else -11.3,31,65,99,132)],0,1)
for n in(27,28,29):line([(cr(n)[2]+3.75,y) for y in(6,38,70,101,132)],0,1)
line([(mp(778,0)[0]+3.75,y) for y in(120,)],0,1)
line([(cr(n)[0]+w,152.07-3.75) for n in(2,6,12,16,21,26,30) for w in np.arange(18,cr(n)[2]-cr(n)[0]-8,33.)],1,1)
line([(cr(n)[0]+4.1,-55.55-3.75) for n in(13,14,15,17,18,19,20,22,23,24,25)],1,1)
line([(x,mp(0,133)[1]-3.75+.0) for x in np.arange(-608,-300,33.)],1,1) if 0 else None
line([(x,mp(0,436)[1]-2) for x in np.arange(-770,-650,33.)],1,1) if 0 else None
# Setvalley 1 and 2: poles and wires that follow the slanted streets, trees of the avenues, squares and woods
R9=np.random.default_rng(93);_bk=blk_.buffer(-.15);ANG=[0,math.pi/2]
def dirl(l):a,b_=np.array(l.coords[0]),np.array(l.coords[-1]);d=(b_-a)/np.linalg.norm(b_-a);return d if d[1]>=0 else -d
ANG+=[math.atan2(-dirl(_D['ST'][k])[0],dirl(_D['ST'][k])[1]) for k in('A3','B4')]   # turn from the north direction
_rot=lambda a,v:np.array([math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]])
def fila(l,off=0.,st=34.,lado=1):   # poles along a line; off: extra distance from the centre
    n=max(1,int(l.length/st));prev=None
    for i in range(n+1):
        for dd in(0,3,-3,6,-6,9,-9):
            d=np.clip(6+(l.length-12)*(i/n if n else .5)+dd,2,l.length-2);c=np.array(l.interpolate(d).coords[0]);e=np.array(l.interpolate(min(d+1,l.length)).coords[0])-np.array(l.interpolate(max(d-1,0)).coords[0]);e/=np.linalg.norm(e);e=e if e[1]>=0 else -e;th=math.atan2(-e[0],e[1])
            k=min((0,2,3),key=lambda q:abs((ANG[q]-th+math.pi/2)%math.pi-math.pi/2));dl=abs((ANG[k]-th+math.pi/2)%math.pi-math.pi/2)
            if dl>.3:continue
            u=_rot(ANG[k],(-1,0));o=c+u*off;p=o+u*4.12
            if _bk.contains(Point(p)) and all(math.hypot(p[0]-x,p[1]-y)>15 for x,y in PP):break
        else:prev=None;continue
        PP.append(tuple(p));POLES.append((float(o[0]),float(o[1]),k));CIR.append([round(float(p[0]),2),round(float(p[1]),2),.17]);P_=V(*p,0);q=V(*-u,0)
        for t in[t for t in TREES if math.hypot(t[0]-p[0],t[1]-p[1])<2.2]:TREES.remove(t)
        if prev is not None and np.linalg.norm(P_-prev)<62:
            on(*p);w=lambda a,z,s_,r:g.tube(sag(prev+q*a+Z*z,P_+q*a+Z*z,s_,5),r,'flat',bl,3)
            for a in(-.85,.3,.85):w(a,9.05,.42,.0095)
            for z in(7.,7.3,7.6):w(.2,z,.5,.01)
            for z,s_,r in((5.75,.62,.02),(5.5,.8,.013)):w(.14,z,s_,r)
        prev=P_
PP=[]
for k in('L1','L1b','A1','A2','A3','A4','A5','A6','A7','A8','Bm','B0','B1','B2','B3','B4','B5','B6','B7','S1','S2','S3','S4','S5','S6','S7','S8','S9','V','HW1','N0'):fila(_D['ST'][k])
for l in _D['BLV']:fila(l,5.65)
def solto(x,y,k,s_,z=.15):TREES.append((float(x),float(y),k,float(s_),z));CIR.append([round(float(x),2),round(float(y),2),.2])
for n,b in QG.items():
    if n[:2]!='sv':continue
    c=b['curb'];i=c.buffer(-3.2 if b['kind']=='mata' else -1.2)
    if i.is_empty:continue
    if c.area<250:   # median: a line of small trees
        r=c.minimum_rotated_rectangle.exterior.coords;e=max(((np.array(a),np.array(b_)) for a,b_ in zip(r,r[1:])),key=lambda q:np.linalg.norm(q[1]-q[0]));L_=np.linalg.norm(e[1]-e[0]);d=(e[1]-e[0])/L_;m_=np.array(c.centroid.coords[0])
        for t in np.arange(-L_/2+4,L_/2-3,9.):solto(*(m_+d*t),int(R9.integers(5)),R9.uniform(.8,1.05))
        continue
    dn=dict(mata=75,parque=150,verde=130,praca=110,cant=260).get(n[3:].rstrip('0123456789'),120);x0,y0,x1,y1=i.bounds;got=[];pi=shapely.prepared.prep(i)
    for _ in range(4000):
        if len(got)>=c.area/dn:break
        x,y=R9.uniform(x0,x1),R9.uniform(y0,y1)
        if pi.contains(Point(x,y)) and all(math.hypot(x-a,y-b_)>5 for a,b_ in got):got.append((x,y));solto(x,y,5+int(R9.integers(3)) if R9.random()<(.85 if 'mata' in n else .5) else int(R9.integers(5)),R9.uniform(.8,1.3))
CARN=[]
for k,f_,sd in(('A3',.3,1),('A6',.6,-1),('L1',.25,1),('L1',.7,-1),('B3',.4,1),('B6',.3,-1),('S3',.5,1),('S5',.35,-1),('S8',.6,1),('B1',.3,1)):
    l=_D['ST'][k];c=np.array(l.interpolate(f_,normalized=True).coords[0]);e=np.array(l.interpolate(f_+.01,normalized=True).coords[0])-c;e/=np.linalg.norm(e);p=c+np.array([e[1],-e[0]])*2.65*sd;CARN.append((float(p[0]),float(p[1]),math.atan2(e[0],-e[1])+(0 if sd>0 else math.pi),[(.62,.62,.6),(.05,.09,.2),(.13,.013,.012),(.3,.31,.32),(.02,.09,.05)][len(CARN)%5]))
# street name signs
_q=MH@V(-4.5,3*WH+8.6)+TH;on(*_q);g.tube([V(*_q,.1),V(*_q,2.75)],.03,'metal',(.55,.56,.57),6);CIR.append([round(float(_q[0]),2),round(float(_q[1]),2),.08])
for s_ in(1,-1):E_=V(*MH[:,1],0)*s_;plate(V(*_q,2.62)+np.cross(E_,Z)*.034,E_,.95,.22,(1024/2048,1-848/1024,1408/2048,1-768/1024),False)
def sign(n,cor,l):   # at the rounded corner of a block: names along x and along y
    c=QB[n]['curb'];b=c.bounds;co=(b[0] if 'w' in cor else b[2],b[3] if 'n' in cor else b[1]);ne=np.array(nearest_points(c.exterior,Point(co))[0].coords[0]);o=nz(np.array(co)-ne);p=ne-o*.5;on(p[0]);g.tube([V(*p,.1),V(*p,2.75)],.03,'metal',(.55,.56,.57),6);CIR.append([round(p[0],2),round(p[1],2),.08])
    for i,(t,e) in enumerate(l):
        k=NM.index(t);sgn=o[1] if e[0] else o[0]
        for s_ in(1,-1):E_=V(*e,0)*s_;nn=np.cross(E_,Z);plate(V(*p,2.62-i*.2)+nn*.034,E_,.85,.2,cellN(k),False)
v21,v24=('RUA PROJETADA 21',(1,0)),('RUA PROJETADA 24',(1,0));RN=lambda i:('RUA PROJETADA %d'%i,(0,1))
for n,i in((13,6),(14,7),(15,8),(17,9),(18,10),(19,11),(20,12),(22,13),(23,14),(24,15),(25,16)):sign(n,'ne',[v21,RN(i)]);sign(n,'se',[v24,RN(i)])
for n,i in((27,17),(28,18),(29,19),(31,20)):sign(n,'ne',[v21,RN(i)])
sign(32,'ne',[v21,('AVENIDA PROJETADA 4',(0,1))]);sign(34,'nw',[('RUA PROJETADA 27',(1,0)),RN(26)]);sign(34,'se',[('AVENIDA PROJETADA 3',(1,0)),('AVENIDA PROJETADA 4',(0,1))]);sign(33,'sw',[('ROTATÓRIA 1',(1,0)),RN(16)]);sign(3,'ne',[v21,RN(2)]);sign(3,'sw',[('RUA PROJETADA 22',(1,0)),RN(1)]);sign(7,'ne',[v21,RN(3)]);sign(9,'nw',[('RUA PROJETADA 23',(1,0)),RN(2)]);sign(13,'nw',[v21,RN(4)]);sign(11,'ne',[v24,RN(5)])
# ---- fence around everything
fc=LIM.buffer(2.1,join_style=1).exterior;nf=int(fc.length/2.9);pt=[np.array(fc.interpolate(i/nf,normalized=True).coords[0]) for i in range(nf+1)]
Fh=unary_union([Bx(a-1,NY+20,b_+1,NY+30) for a,b_ in GR['N']])
for a,b_ in zip(pt,pt[1:]):
    if Fh.contains(Point(a)):continue
    on(a[0],a[1]);g.box(V(a[0]-.06,a[1]-.06,0),V(a[0]+.06,a[1]+.06,1.65),'concrete',(.72,.7,.66),f='xXyYZ')
    for z in(.5,.85,1.2,1.52):
        for h in(1,-1):n_=V(b_[1]-a[1],a[0]-b_[0],0)*h;g.poly([V(*a,z),V(*b_,z),V(*b_,z+.014),V(*a,z+.014)],'metal',(.42,.42,.42),hint=n_)
# field beyond the fence and a plate under everything (hides hairline gaps)
FLD=LIM.buffer(150).difference(LIM.buffer(2.0));tr2=STRtree([k for k in polys(FLD)]);BS=0
for x in range(-1000,810,45):
    for y in range(-1000,330,10):
        cel=Bx(x,y,x+45,y+10);inn=LIM.buffer(1.5).intersection(cel).area
        if inn>.999*450:
            if (Point(*LAG).distance(cel)>LR-3):on(x+22,y+5).poly([V(x,y,-.06),V(x+45,y,-.06),V(x+45,y+10,-.06),V(x,y+10,-.06)],'flat',(.12,.115,.11),hint=Z)
            continue
        for q in polys(LIM.buffer(150).difference(LIM.buffer(2.0)).intersection(cel)):
            v=np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1];I=ec.triangulate_float64(v,np.array([len(v)],np.uint32)).reshape(-1,3);on(x+22,y+5)
            for t in I:g.poly([V(*v[i],.04) for i in t],'grama',(.8,.85,.62),hint=Z)
# ---- water in the pond
on(LAG[0]);w=[V(LAG[0]+17*math.cos(a)*(1+.12*math.sin(3*a)),LAG[1]+15*math.sin(a)*(1+.1*math.cos(2*a)),-1.62) for a in np.linspace(0,2*math.pi,41)]
for a,b_ in zip(w,w[1:]):g.poly([V(*LAG,-1.62),a,b_],'glass',(.02,.03,.022),hint=Z)
# ---- park furniture
wh=(.8,.8,.78)
def ln(a,b_,w=.07,col=wh,z=.163):a,b_=np.array(a,float),np.array(b_,float);n=nz(np.array([a[1]-b_[1],b_[0]-a[0]]))*w/2;on(a[0]).poly([V(*(a-n),z),V(*(b_-n),z),V(*(b_+n),z),V(*(a+n),z)],'flat',col,hint=Z)
def arc(c,r,a0,a1,k=20,**q):p=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a)) for a in np.linspace(a0,a1,k+1)];[ln(a,b_,**q) for a,b_ in zip(p,p[1:])]
def rect(x0,y0,x1,y1,**q):
    for a,b_ in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):ln(a,b_,**q)
def court_lines(b,gw,r,**q):
    x0,y0,x1,y1=b;cx,cy=(x0+x1)/2,(y0+y1)/2;rect(x0+.5,y0+.5,x1-.5,y1-.5,**q);ln((cx,y0+.5),(cx,y1-.5),**q);arc((cx,cy),r,0,2*math.pi,**q);return cx,cy
x0,y0,x1,y1=QD.bounds;cx,cy=court_lines(QD.bounds,3,1.8,w=.08)
for s_,x in((1,x0+.5),(-1,x1-.5)):
    arc((x,cy),6.,-math.pi/2 if s_>0 else math.pi/2,math.pi/2 if s_>0 else 1.5*math.pi,w=.08);X_=x+s_*5.8;ln((x,cy-1.8),(X_,cy-1.8));ln((x,cy+1.8),(X_,cy+1.8));ln((X_,cy-1.8),(X_,cy+1.8))
    on(x);P0=V(x-s_*1.1,cy,.1);g.tube([P0,P0+Z*3.1,P0+V(s_*1.3,0,3.5)],.07,'metal',(.5,.52,.54),8);bb=P0+V(s_*1.35,0,3.55);g.box(bb-V(.02,.9,.5),bb+V(.02,.9,.55),'metal',(.82,.82,.8));g.box(bb+V(s_*.021,-.3,-.35),bb+V(s_*.03,.3,.1),'flat',(.5,.04,.03));CIR.append([round(P0[0],2),round(P0[1],2),.12])
    ring=[bb+V(s_*(.27+.225*math.cos(a)),.225*math.sin(a),-.4) for a in np.linspace(0,2*math.pi,13)];g.tube(ring,.012,'metal',(.7,.16,.03),4)
    for i in range(12):a=ring[i];g.tube([a,(a-bb-V(s_*.27,0,-.4))*.6+bb+V(s_*.27,0,-.8)],.004,'flat',(.75,.75,.72),3)
def goal(x,cy,s_,w,h,d_):
    on(x);co=wh
    for y in(-w/2,w/2):g.tube([V(x,cy+y,.1),V(x,cy+y,h+.1)],.05,'metal',co,8);CIR.append([round(x,2),round(cy+y,2),.07]);g.tube([V(x,cy+y,h+.1),V(x-s_*d_*.5,cy+y,h+.1),V(x-s_*d_,cy+y,.15)],.02,'metal',co,5)
    g.tube([V(x,cy-w/2,h+.1),V(x,cy+w/2,h+.1)],.05,'metal',co,8);n=int(w/.3)
    for i in range(n+1):y=cy-w/2+w*i/n;g.tube([V(x-s_*d_*.5,y,h+.08),V(x-s_*d_,y,.15)],.004,'flat',(.7,.7,.68),3)
    for i in range(7):t=i/6;g.tube([V(x-s_*d_*(.5+.5*t),cy-w/2,h+.08-(h-.07)*t),V(x-s_*d_*(.5+.5*t),cy+w/2,h+.08-(h-.07)*t)],.004,'flat',(.7,.7,.68),3)
    BXM.append([x-s_*d_,cy,.08,w/2,0])
for s_,x in((1,x0+.5),(-1,x1-.5)):goal(x,cy,s_,3,2,1.)
fx=CP.bounds;cx,cy=court_lines(fx,0,3.2,w=.1)
for s_,x in((1,fx[0]+.5),(-1,fx[2]-.5)):
    for a_,b_ in((5,6.5),(2,3.6)):
        X_=x+s_*a_;ln((x,cy-b_),(X_,cy-b_),w=.1);ln((x,cy+b_),(X_,cy+b_),w=.1);ln((X_,cy-b_),(X_,cy+b_),w=.1)
    goal(x,cy,s_,5,2.2,1.6)
q=SD.bounds;cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2;rect(cx-8,cy-4,cx+8,cy+4,w=.05,col=(.05,.12,.45));on(cx)
for y in(cy-4.8,cy+4.8):g.tube([V(cx,y,.1),V(cx,y,2.6)],.05,'metal',(.75,.6,.1),8);CIR.append([round(cx,2),round(y,2),.08])
for z in(1.65,2.55):g.tube([V(cx,cy-4.8,z),V(cx,cy+4.8,z)],.02,'flat',(.8,.8,.78),4)
for i in range(1,48):y=cy-4.8+i*.2;g.box(V(cx-.003,y-.003,1.65),V(cx+.003,y+.003,2.55),'flat',(.1,.1,.1),f='xX')
for i in range(1,5):g.box(V(cx-.003,cy-4.8,1.65+i*.18),V(cx+.003,cy+4.8,1.656+i*.18),'flat',(.1,.1,.1),f='xX')
def kiosk(x,y):
    on(x);wd=(.40,.25,.15)
    for i in(-1.5,1.5):
        for j in(-1.5,1.5):g.box(V(x+i-.09,y+j-.09,.1),V(x+i+.09,y+j+.09,2.6),'wood',wd,f='xXyY');CIR.append([round(x+i,2),round(y+j,2),.12])
        g.box(V(x+i-.06,y-2.1,2.6),V(x+i+.06,y+2.1,2.78),'wood',wd)
    for k in range(9):j=-2+k*.5;g.box(V(x-2.1,y+j-.04,2.78),V(x+2.1,y+j+.04,2.9),'wood',(.44,.28,.17))
    msol(x-2.1,x+2.1,y-2.1,y+2.1,2.6,2.92);g.box(V(x-1.4,y-1.4,.15),V(x+1.4,y+1.4,.17),'floor',(.8,.7,.6),f='Z')
    g.box(V(x-.9,y-.38,.78),V(x+.9,y+.38,.86),'concrete',(.75,.73,.69));g.box(V(x-.14,y-.2,.15),V(x+.14,y+.2,.78),'concrete',(.6,.58,.55),f='xXyY');msol(x-.9,x+.9,y-.38,y+.38,.1,.86)
    for j in(-.85,.85):g.box(V(x-.9,y+j-.17,.5),V(x+.9,y+j+.17,.58),'concrete',(.75,.73,.69));g.box(V(x-.12,y+j-.12,.15),V(x+.12,y+j+.12,.5),'concrete',(.6,.58,.55),f='xXyY');msol(x-.9,x+.9,y+j-.17,y+j+.17,.1,.58)
for a,b_ in((188,161),(138,229),(239,228),(187,296),(138,362),(239,362),(188,429)):kiosk(*mp(1130+a/4,330+b_/4))
def bench(x,y,al):   # al 0: along x
    on(x);h=(1.,.22) if al==0 else(.22,1.);w=(.45,.28,.16)
    for k in(-.7,.7):q=(k,0) if al==0 else(0,k);g.box(V(x+q[0]-.06,y+q[1]-.18,.15),V(x+q[0]+.06,y+q[1]+.18,.55),'concrete',(.66,.64,.6),f='xXyY')
    for k in(-.14,0,.14):q=(0,k) if al==0 else(k,0);e=(1.,.055) if al==0 else(.055,1.);g.box(V(x+q[0]-e[0],y+q[1]-e[1],.55),V(x+q[0]+e[0],y+q[1]+e[1],.6),'wood',w)
    msol(x-h[0],x+h[0],y-h[1],y+h[1],.1,.6)
def play(x,y):   # slide, swings, seesaw, climbing frame
    on(x);re,ye,bu=(.5,.03,.02),(.75,.5,.03),(.03,.12,.42)
    g.box(V(x-.6,y-.6,1.5),V(x+.6,y+.6,1.58),'wood',(.45,.28,.16));msol(x-.6,x+.6,y-.6,y+.6,1.45,1.58)
    for i in(-.6,.6):
        for j in(-.6,.6):g.tube([V(x+i,y+j,.1),V(x+i,y+j,2.5)],.04,'metal',bu,6);CIR.append([round(x+i,2),round(y+j,2),.06])
        g.box(V(x+i-.02,y-.6,2.1),V(x+i+.02,y+.6,2.14),'metal',ye)
    for i in range(5):g.box(V(x-.35,y-.95-.0+.07*i,.35+i*.25),V(x+.35,y-.9+.07*i,.39+i*.25),'metal',re)
    pr=[(0,1.58),(.5,1.35),(1.6,.65),(2.1,.45),(2.6,.42)]
    for (a,z0),(b_,z1) in zip(pr,pr[1:]):
        g.poly([V(x-.25,y+.6+a,z0),V(x+.25,y+.6+a,z0),V(x+.25,y+.6+b_,z1),V(x-.25,y+.6+b_,z1)],'gloss',ye,hint=Z);g.poly([V(x-.25,y+.6+a,z0-.01),V(x+.25,y+.6+a,z0-.01),V(x+.25,y+.6+b_,z1-.01),V(x-.25,y+.6+b_,z1-.01)],'gloss',ye,hint=-Z)
        for e in(-.25,.25):
            for h in(1,-1):g.poly([V(x+e,y+.6+a,z0),V(x+e,y+.6+b_,z1),V(x+e,y+.6+b_,z1+.16),V(x+e,y+.6+a,z0+.16)],'gloss',re,hint=X*h)
    BXM.append([x,y+2.3,.28,1.,0]);X0=x+3.2
    for i in(0,3.4):
        for j in(-.8,.8):g.tube([V(X0+i,y+j,.1),V(X0+i,y,2.4)],.035,'metal',re,6)
        CIR.append([round(X0+i,2),round(y,2),.5])
    g.tube([V(X0,y,2.4),V(X0+3.4,y,2.4)],.04,'metal',re,6)
    for i in(.7,1.7,2.7):
        for e in(-.22,.22):g.tube([V(X0+i+e,y,2.4),V(X0+i+e,y+.02,.62)],.008,'metal',(.5,.5,.5),3)
        g.box(V(X0+i-.25,y-.1,.58),V(X0+i+.25,y+.14,.62),'wood',bu)
    X1=x-2.6;g.lathe(V(X1,y,.1),Z,[(.1,0),(.1,.5)],'metal',bu,8);a,b_=V(X1,y-1.6,.35),V(X1,y+1.6,.85);n_=nz(np.cross(X,b_-a));g.poly([a-X*.13,a+X*.13,b_+X*.13,b_-X*.13],'wood',ye,hint=Z);g.poly([a-X*.13-Z*.05,a+X*.13-Z*.05,b_+X*.13-Z*.05,b_-X*.13-Z*.05],'wood',ye,hint=-Z);BXM.append([X1,y,.15,1.6,0])
play(*mp(1220,415));play(*mp(1312,509))
for x,y,a in((1186,470,0),(1200,430,0),(1250,428,0),(1290,470,1),(1296,520,1),(1240,556,0),(1210,480,0),(1228,480,0),(1204,514,0),(1160,470,1),(1272,408,1),(1276,418,1),(1191,352,0)):bench(*mp(x,y),a)
bench(*mp(1016,370),1);bench(*mp(982,400),1)
# ---- prototypes: trees (near, far) and poles, baked alone, 20 m apart, then repeated
TP=[(4.3,[2],1.45,.7),(4.6,[0],1.7,0.),(4.2,[3,3,1],1.6,0.),(4.4,[1,3],1.6,.1),(4.7,[0,1],1.75,0.),(8.6,[0],3.6,0.),(9.4,[1],3.8,0.),(8.2,[0,1,3],3.4,.1)]
g=Geo();MS_=(SOL,SW,COL['c'])
def tree_lo(p,H,cells,rad,weep):
    p=np.array(p,float);c=p+Z*H*.71;g.tube([p-Z*.05,p+Z*H*.55],[.04*H**.5+.02,.03*H**.5],'bark',(.72,.65,.6),4);n=26
    for i in range(n):
        q=i*2.399;f=1-2*(i+.5)/n;s_=math.sqrt(1-f*f);out=V(math.cos(q)*s_,math.sin(q)*s_,f);o=c+out*V(rad,rad,H*.29)*.55;d=nz(out+Z*(.3-weep));z=rad*R.uniform(.75,1.);g.card(o,d,nz(np.cross(d,V(*R.normal(0,1,3)))),z*(1+weep*.4),z*1.05,cells[i%len(cells)],nz(out*1.2+Z*.35),tuple(np.array((1,1,1))*R.uniform(.62,.92)),.0,bool(i%2))
for i,(H,ce,ra,we) in enumerate(TP):
    big=H>7;tree(V(i*20,0,0),H,ce,ra,we,120 if big else 62,.2 if big else .085,size=1.75 if big else 1.12,low=.36 if big else .42);tree_lo(V(i*20,30,0),H,ce,ra,we)
for k in range(4):
    n=len(g.vl);a=ANG[k];pole(-1,0,True);M_=np.eye(3) if k==0 else np.array([[0,1,0],[-1,0,0],[0,0,1.]]) if k==1 else np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
    for j in range(n,len(g.vl)):m_,t,P,uv,N=g.vl[j];g.vl[j]=(m_,t,[M_@q+V((8+k)*20,0,0) for q in P],uv,[M_@q for q in N])
GT=g;GT.lm=[];GT.isl=[];GT.plane(V(-60,-60,0),X,Y,340,150,Z,'cement',(.6,.6,.52),dens=.05,kind='top')
SOL,SW=[],[];COL['c']=[];COL['b']=[]
# ---- sectors for the bake
I2=np.eye(2)
for t in range(5):
    LMr={k:dict(P=np.concatenate(d['P']),N=np.concatenate(d['N']),U=np.concatenate(d['U']),T=np.concatenate(d['T']),L=np.concatenate(d['L']),I=np.concatenate(d['I']).astype(np.uint32)) for k,d in RAW[t].items()}
    SECT.append(dict(name=f'M{t}',M=I2,t=V(0,0),ends=(0,1),grid=(0,1,0,1),lm=[],isl=[],vl=VT[t].vl,ph=[],raw=LMr,til=TIL[t],col=None))
SECT.append(dict(name='T',M=I2,t=V(0,0),ends=(0,1),grid=(0,1,0,1),lm=GT.lm,isl=GT.isl,vl=GT.vl,ph=GT.ph,flat=1,col=None))
[q for q in SECT if q['name']=='M0'][0]['col']=dict(circles=CIR,boxes=[[round(float(v),2) for v in b] for b in BXM],cars=[[float(x),float(y),a,list(c)] for x,y,a,c in((-46.5,72,0,(.62,.62,.6)),(49.0+58,22,math.pi,(.13,.013,.012)),(-128,-10,0,(.05,.09,.2)),(*mp(1240,344.5),math.pi/2,(.5,.5,.5)),(*mp(1545,200),0,(.3,.31,.32)),(*mp(1700,430),math.pi/2,(.45,.3,.03)),(*mp(800,340.5),-math.pi/2,(.02,.09,.05)),(*mp(502,110),0,(.62,.62,.6)),(*mp(300,240),math.pi,(.13,.013,.012)),(*mp(1010,480),.3,(.02,.05,.13)),*CARN)],solids=SOLM,street=dict(o=[0,0],rot=0))
INST=dict(trees=TREES,poles=POLES)
# ---- height / limit map used by the game, and the drawing for the radar
RES=.5;RX,RY=-860,-890;RW,RH=3060,2160;f4=4
def fill(im,q,c,k,z=0):
    for u in polys(q):cv2.fillPoly(im,[np.round((np.array(r.coords)-[RX,RY])*k*16).astype(np.int32) for r in(u.exterior,*u.interiors)],c,cv2.LINE_8,4)
def sdf(q):
    im=np.zeros((RH*f4,RW*f4),np.uint8);fill(im,q,1,f4/RES);d=cv2.distanceTransform(im,cv2.DIST_L2,5)-cv2.distanceTransform(1-im,cv2.DIST_L2,5);d=cv2.resize(d,(RW,RH),interpolation=cv2.INTER_AREA)*RES/f4;return np.clip(d*32+128,0,255).astype(np.uint8)
ty=np.zeros((RH,RW),np.uint8);[fill(ty,q,t,1/RES) for q,_,_,_,t in SURF];fill(ty,Point(*LAG).buffer(r0),2,1/RES);fill(ty,CUT,1,1/RES)
a=sdf(blk_.union(VG));b_=sdf(LIM.buffer(1.95));cv2.imwrite(S+'/out/chao.png',np.dstack([ty*40,b_,a])[::-1],[cv2.IMWRITE_PNG_COMPRESSION,9]);np.save(S+'/out/tipo.npy',ty)
k=2;im=np.full((RH,RW,3),(70,96,84),np.uint8);col=dict(asphalt=(77,75,75),cement=(191,202,207),concrete=(200,208,214),grama=(74,122,96),mato=(110,150,142),dirt=(96,120,150),sand=(150,190,214))
for q,m_,t,_,_ in SURF:fill(im,q,col[m_] if t[0]!=.85 else (40,120,220),k)
fill(im,Point(*LAG).buffer(r0),col['grama'],k);fill(im,Point(*LAG).buffer(15),(110,90,60),k)
fill(im,Bx(-3.75,-30,3.75,130).union(Bx(48.25,-30,55.75,130)),(77,75,75),k)
for x in(0,52):fill(im,Bx(x-6.3,-30,x-3.75,130).union(Bx(x+3.75,-30,x+6.3,130)),(191,202,207),k);[fill(im,Bx(x+a,y+.3,x+a+13,y+9.7),(118,140,168) if (y//10+i)%2 else (92,112,150),k) for i,a in enumerate((-19.3,6.3)) for y in range(-30,130,10)]
for h,y0,y1 in((GR['S'],SY+6.3,SY+19),(GR['N'],NY+6.3,NY+19)):[fill(im,Bx(a+i*10+.3,y0,a+i*10+9.7,y1),(105,125,160),k) for a,b_ in h for i in range(int((b_-a)/10+.5))]
for k_,w in MEU:fill(im,QB[k_]['lots'][w-1].buffer(-.3),(105,125,160),k)
for x,y,*_ in TREES:
    cv2.circle(im,(int((x-RX)*k),int((y-RY)*k)),3,(50,92,64),-1,cv2.LINE_AA)
cv2.imwrite(S+'/out/tex/radar.webp',im[::-1],[cv2.IMWRITE_WEBP_QUALITY,80])
MAPA=dict(casas=[[round(float(v),2) for v in(b.bounds[0],b.bounds[2],b.bounds[1],b.bounds[3])] for b in HS],x=RX,y=RY,res=RES,w=RW,h=RH,lagoa=[round(float(LAG[0]),2),round(float(LAG[1]),2),round(LR,2)],trees=[[round(x,2),round(y,2),p,round(s_,2),z] for x,y,p,s_,z in TREES],poles=[[round(x,2),round(y,2),a] for x,y,a in POLES],TP=len(TP),nomes=[[n,round(x,1),round(y,1)] for n,x,y in ()])
print('lotes livres',len(LOTS),'arvores',len(TREES),'postes',len(POLES),'solidos',len(SOLM),'vl',[len(v.vl) for v in VT.values()],len(GT.vl))
# number and street plates
from PIL import Image,ImageDraw,ImageFont
fo=lambda s_:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s_);im=Image.new('RGB',(2048,1024),(235,235,230));dr=ImageDraw.Draw(im)
for i in range(80):
    x,y=i%8*128,i//8*48;t='QUADRA %d'%(i+1) if i<39 else 'LOTE %d'%(i-38);bg,fg=((22,84,52),(240,240,235)) if i<39 else((240,240,235),(20,20,22));dr.rectangle((x,y,x+127,y+47),fill=bg);f=fo(19);w=dr.textlength(t,font=f);dr.text((x+64-w/2,y+12),t,font=f,fill=fg)
for i in range(39+80):
    x,y=1024+i%8*128,i//8*48;t=NOME.get(101+i,'').replace('SV1 QUADRA','SETVALLEY 1  QD').replace('SV2 QUADRA','SETVALLEY 2  QD') if i<39 else 'LOTE %d'%(i-38);bg,fg=((22,84,52),(240,240,235)) if i<39 else((240,240,235),(20,20,22));dr.rectangle((x,y,x+127,y+47),fill=bg);l_=t.split('  ')
    for m_,t in enumerate(l_):f=fo(15 if len(l_)>1 else 19);w=dr.textlength(t,font=f);dr.text((x+64-w/2,y+(6+19*m_ if len(l_)>1 else 12)),t,font=f,fill=fg)
dr.rectangle((1024,768,1407,847),fill=(18,50,118));dr.rectangle((1028,772,1403,843),outline=(240,240,240),width=2);f=fo(32);w=dr.textlength('RUA IZAURA BERTI',font=f);dr.text((1216-w/2,790),'RUA IZAURA BERTI',font=f,fill=(245,245,245))
for i,t in enumerate(NM):
    x,y=i%4*256,512+i//4*64;dr.rectangle((x,y,x+255,y+63),fill=(20,52,120));dr.rectangle((x+3,y+3,x+252,y+60),outline=(235,235,235),width=2);f=fo(20 if len(t)<18 else 18);w=dr.textlength(t,font=f);dr.text((x+128-w/2,y+20),t,font=f,fill=(245,245,245))
im.save(S+'/out/tex/placa_d.jpg',quality=90)
