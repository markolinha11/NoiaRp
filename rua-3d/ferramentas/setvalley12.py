"""Setvalley 1 and 2, traced on the satellite picture and joined to the south of the plan (Setvalley 3).
Reads out/mapa.pkl made by mapa.py and adds blocks 101+, greens and the new limit."""
import sys,os,pickle,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely import affinity
from sv12 import g,inv
S=sys.argv[1];D=pickle.load(open(S+'/out/mapa.pkl','rb'));B,G,LIM0=D['B'],D['G'],D['LIM'];SW=2.55;H=3.75
for k in [k for k in B if k>100]:del B[k]
for k in [k for k in G if k.startswith('sv')]:del G[k]
polys=lambda q:[k for k in getattr(q,'geoms',[q]) if k.geom_type=='Polygon']
def cv(c,n=3):   # smooth open curve that keeps its ends
    c=np.array(c,float)
    for _ in range(n):d=c[1:];q=c[:-1];c=np.concatenate([c[:1],np.stack([q*.75+d*.25,q*.25+d*.75],1).reshape(-1,2),c[-1:]])
    return LineString(g(c)).simplify(.05)
ln=lambda *c:LineString(g(c))
ST={}   # name -> centre line
ST['A0']=cv([(53,846),(55,868),(48,905),(34,978)])
A8=[(253,1159),(281,1129),(307,1097),(345,1052),(383,1008),(407,978),(446,930),(462,908)]
L1=[(34,978),(66,1002),(98,1028),(128,1053),(158,1079),(203,1117),(253,1159),(316,1216),(379,1276)]
ST.update(L1=ln(*L1),A1=ln((36,968),(100,896)),A2=ln((66,1002),(140,912)),A3=ln((98,1028),(184,926)),A4=ln((128,1053),(209,960),(222,934)),A5=ln((158,1079),(238,991),(282,938)),A6=ln((193,1109),(268,1016),(332,939)),A7=ln((224,1135),(299,1040),(388,931)),A8=ln(*A8),C1=ln((209,960),(238,990),(268,1016),(299,1041)),
 st1=ln((122,1048),(108,1066)),st2=ln((253,1159),(236,1177)),
 L1b=cv([(379,1276),(400,1287),(440,1323),(478,1355),(492,1364),(505,1357),(521,1341)],2),
 Bm=ln((500,894),(541,931),(575,960),(618,997)),B0=ln((452,907),(485,935),(520,966),(589,1026)),B1=ln((436,948),(517,1017),(562,1057)),B2=ln((407,978),(463,1026),(537,1089)),B3=ln((383,1008),(450,1065),(511,1117)),B4=ln((357,1038),(420,1091),(476,1140)),B5=ln((328,1071),(400,1130),(452,1168)),B6=ln((305,1099),(375,1160),(431,1209)),B7=ln((281,1130),(330,1172),(406,1240)),
 N0=cv([(528,888),(553,887),(573,902),(602,930),(635,959),(652,971),(670,986),(690,1008)],2),
 S1=ln((614,993),(650,1024),(690,1052)),S2=ln((593,1028),(640,1068),(687,1102)),S3=ln((565,1055),(610,1093),(645,1125),(693,1166)),S4=ln((538,1091),(600,1142),(663,1194)),S5=ln((515,1120),(570,1168),(640,1225)),S6=ln((490,1155),(550,1203),(604,1253)),lig=ln((568,1219),(543,1249)),S7=ln((476,1192),(545,1250),(590,1268)),S8=ln((431,1210),(480,1251),(556,1311)),S9=ln((406,1241),(463,1290),(528,1343)),
 V=cv([(663,855),(664,893),(678,918),(690,942),(690,985),(690,1092)],2),E1=ln((676,912),(755,912)),E2=ln((690,1018),(751,1018)),
 V2=cv([(690,1092),(692,1100),(708,1112),(718,1130),(717,1146),(706,1162),(706,1195),(714,1226),(728,1250),(718,1280),(717,1308),(700,1322),(680,1329),(660,1322),(622,1297),(590,1265)],2),
 R=cv([(753,955),(748,1010),(748,1095),(738,1122),(717,1138)],2),HW1=cv([(758,862),(752,940),(755,1000),(763,1050),(760,1120),(757,1185),(748,1238)],2),HW2=cv([(783,866),(771,900),(769,960),(772,1010),(781,1060),(779,1130),(776,1195),(769,1240)],2),lk=cv([(728,1250),(738,1240),(757,1234),(769,1241)],2))
BL=[ln((641,964),(618,994),(565,1056),(511,1118),(484,1155)),ln((472,1172),(431,1210),(379,1276)),ln((706,1158),(663,1194),(620,1242),(590,1265)),ln((590,1265),(556,1311),(521,1343))]   # boulevards
P0=lambda x,y:Point(*g((x,y))[0])
ring=[(P0(476,1167),26.5,35),(P0(379,1276),9.5,18),(P0(590,1265),11.5,20),(P0(772,851),18,28.5)]
road=unary_union([l.buffer(H,cap_style=2,join_style=1) for l in ST.values()]+[l.buffer(9.4,join_style=1) for l in BL]+[p.buffer(b,32) for p,_,b in ring])
# medians: cut where a street crosses
med=unary_union([l.buffer(1.9,cap_style=2) for l in BL]);cross=unary_union([ST[k].buffer(7) for k in('S7','S6','V2','L1b','N0')]+[p.buffer(b+5) for p,_,b in ring]+[P0(*q).buffer(9.5) for q in((618,995),(589,1027),(563,1056),(538,1089),(512,1118),(431,1210),(406,1240),(663,1194),(640,1222),(556,1311))]);med=med.difference(cross)
isl=[k for k in getattr(med,'geoms',[med]) if k.area>25]+[p.buffer(a,32) for p,a,_ in ring]
# outer rows of houses, with their backs on the limit
dp=H+SW+21
def side(l,sg):return l.buffer(sg*dp,single_sided=True,join_style=2)
rows=[side(ln(*L1),-1),side(LineString(ST['A0'].coords[2:]),-1),side(cv([(379,1276),(400,1287),(440,1323),(478,1355),(490,1365)],1),-1)]
rows=unary_union(rows).difference(P0(379,1276).buffer(18));rows=rows.difference(LIM0.buffer(4)).difference(Polygon(g([(520,1300),(500,1366),(470,1420),(620,1420),(620,1300)])))
stub=unary_union([ST[k].buffer(H,cap_style=2) for k in('st1','st2')])
NEW=unary_union([road,rows]).buffer(.05).buffer(-.05);LIM=unary_union([LIM0,NEW]).buffer(2).buffer(-4).buffer(2);LIM=Polygon(max(getattr(LIM,'geoms',[LIM]),key=lambda q:q.area).exterior).simplify(.03)
G.pop('rot2',None);G['av3']['curb']=max(polys(G['av3']['curb'].difference(ring[3][0].buffer(28.5)).buffer(-.6).buffer(.6)),key=lambda q:q.area)
faces=LIM.difference(LIM0).difference(road.union(stub));faces=[f for f in getattr(faces,'geoms',[faces]) if f.area>90]
VERDE={'praca':(525,1210),'mata':(670,1275),'verde':(735,1180),'parque':(645,945),'cant1':(766,1110),'cant2':(761,935),'mata2':(655,965),'verde2':(757,1070),'tri':(756,1215)}
def axis(q):   # direction of the long side
    c=np.array(q.minimum_rotated_rectangle.exterior.coords);e=c[1:]-c[:-1];l=np.linalg.norm(e,axis=1);e=e[np.argmax(l)];return math.degrees(math.atan2(e[1],e[0]))
def lots(inn,outer):
    a=axis(inn);c=inn.centroid;q=affinity.rotate(inn,-a,origin=c);x0,y0,x1,y1=q.bounds;W=x1-x0;xs=np.arange(x0-1,x1+1,.5)
    mid=[];
    for x in np.linspace(x0+.5,x1-.5,41):
        s=q.intersection(LineString([(x,y0-1),(x,y1+1)]));
        if s.length>1:b=s.bounds;mid.append((x,(b[1]+b[3])/2,b[3]-b[1]))
    dep=np.median([m[2] for m in mid]);n=max(1,int(round(W/10.)));u=np.linspace(x0,x1,n+1);r=[]
    if dep>31 and not outer:
        t=np.polyfit([m[0] for m in mid[8:-8]],[m[1] for m in mid[8:-8]],1);f=lambda x:min(y1+.9,max(y0-.9,t[0]*x+t[1]))
        cells=[Polygon([(a_,lo(a_)),(b_,lo(b_)),(b_,hi(b_)),(a_,hi(a_))]) for lo,hi in((f,lambda x:y1+1),(lambda x:y0-1,f)) for a_,b_ in zip(u,u[1:])]
    else:cells=[box(a_,y0-1,b_,y1+1) for a_,b_ in zip(u,u[1:])]
    for k in cells:k=k.buffer(0);r+=[z for z in getattr(q.intersection(k),'geoms',[q.intersection(k)]) if z.geom_type=='Polygon' and z.area>.5]
    ok=False
    while not ok:   # join slivers to the neighbour with the longest common side
        ok=True;r.sort(key=lambda z:-z.area)
        if len(r)>1 and r[-1].area<115:
            z=r.pop();j=max(range(len(r)),key=lambda i:r[i].buffer(.02).intersection(z.buffer(.02)).area)
            r[j]=max(getattr(k:=r[j].union(z.buffer(.01)).buffer(.02,join_style=2).buffer(-.02,join_style=2),'geoms',[k]),key=lambda e:e.area);ok=False
    r.sort(key=lambda z:(-round(z.centroid.y/12),z.centroid.x));return [affinity.rotate(z,a,origin=c) for z in r]
rnd=lambda f,r:f.buffer(-r,join_style=1).buffer(r,24).simplify(.03)
polys=lambda q:[k for k in getattr(q,'geoms',[q]) if k.geom_type=='Polygon']
LB=LIM.exterior;todo=[];used=set()
for f in faces:
    nm=[k for k,p in VERDE.items() if f.buffer(1).contains(P0(*p))]
    if nm or f.area<330:
        pass
        for c in polys(rnd(f,1.2 if f.area<900 else 4)):
            if c.buffer(-3).contains(P0(582,939)):todo.append(c);continue
            k='sv_'+(nm[0] if nm else 'c')+str(len(used));used.add(k)
            if c.area>12:G[k]=dict(curb=c,kind='mata' if f.area>2500 else 'canteiro')
    else:todo.append(f)
for i,q in enumerate(isl):G['sv_i%d'%i]=dict(curb=q.simplify(.02),kind='canteiro')
A8x=ln(*([(263,1172)]+A8));sv2=Polygon(list(A8x.coords)+[tuple(g((470,800))[0]),tuple(g((-60,800))[0]),tuple(g((-60,1300))[0])])
info=[]
for f in todo:
    back=f.buffer(.3).intersection(LB);out=back.length>25 and f.buffer(.3).intersection(rows).area>.8*f.area
    c=rnd(f,6) if not out else rnd(f.union(back.buffer(12)),6).intersection(f.buffer(.01))
    for c in getattr(c,'geoms',[c]):
        if c.area<250:continue
        inn=c.buffer(-SW)
        if out:inn=c.difference(road.union(LIM0).buffer(SW))
        inn=max(getattr(inn,'geoms',[inn]),key=lambda z:z.area);p=c.representative_point();info.append((1 if not sv2.contains(c.centroid) else 2,c,inn,out))
info.sort(key=lambda t:(-t[0],round(-t[1].centroid.y/60),t[1].centroid.x));cnt={1:0,2:0};NOME={}
for i,(sv,c,inn,out) in enumerate(info):cnt[sv]+=1;n=101+i;B[n]=dict(curb=c,inner=inn,lots=lots(inn,out),kind='lots');NOME[n]='SV%d QUADRA %d'%(sv,cnt[sv])
D.update(LIM=LIM,NOME=NOME,LIM0=LIM0,ROAD=road,ST=ST,BLV=BL);pickle.dump(D,open(S+'/out/mapa2.pkl','wb'))
print([(k,round(f.area),[round(v) for v in inv(f.representative_point().coords[0])[0]]) for k,f in [(k,q['curb']) for k,q in G.items() if k[:3]=='sv_']]);print('quadras novas',cnt,'lotes novos',sum(len(b['lots']) for n,b in B.items() if n>100),max(len(b['lots']) for n,b in B.items() if n>100),'limite',[round(v) for v in LIM.bounds])
import cv2
if len(sys.argv)<3:sys.exit()   # with the satellite picture as 2nd argument: draws the check
a=cv2.imread(sys.argv[2]);k=1159/900;s=2.4;im=cv2.resize(a[int(820*k):int(1420*k),:int(830*k)],(int(830*s),int(600*s)),interpolation=2)
def dr(q,c,w):
    for r in getattr(q,'geoms',[q]):
        for e in [r.exterior,*r.interiors]:p=inv(e.coords);cv2.polylines(im,[np.round((p-[0,820])*s*8).astype(np.int32)],True,c,w,cv2.LINE_AA,3)
for n,b in B.items():
    if n>100:
        for q in b['lots']:dr(q,(255,0,255),1)
        p=(inv(b['curb'].centroid.coords[0])[0]-[0,820])*s;cv2.putText(im,NOME[n][2]+'-'+NOME[n].split()[-1],(int(p[0])-14,int(p[1])),0,.5,(0,255,255),2)
    dr(b['curb'],(0,0,255) if n>100 else (0,160,255),2)
for n,b in G.items():dr(b['curb'],(0,255,0) if n[:2]=='sv' else (255,255,0),2)
dr(LIM,(0,255,255),2);cv2.imwrite(S+'/m6.png',im)
