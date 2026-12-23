"""The neighbourhood plan (site plan of the subdivision), traced in plan pixels and turned into metres.
x = 0 is the centre line of Rua Projetada 10, y grows towards the top of the plan. Writes out/mapa.pkl"""
import math,pickle,sys,numpy as np,cv2
from shapely.geometry import Polygon,Point,LineString,box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
S=sys.argv[1];K=.754;CX,PY0=1131.2,73.7
def m(x,y):return ((x-CX)*K,143.55-(y-PY0)*K)
def rnd(c,n=9):   # polygon with rounded corners: (x,y,r) in plan pixels
    o=[];N=len(c)
    for i in range(N):
        p=np.array(c[i][:2],float);r=c[i][2] if len(c[i])>2 else 0;a=np.array(c[i-1][:2],float)-p;b=np.array(c[(i+1)%N][:2],float)-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        if not r:o.append(tuple(p));continue
        th=math.acos(np.clip(a@b,-1,1));t=min(r/math.tan(th/2),la*.49,lb*.49);r=t*math.tan(th/2);q=(a+b)/np.linalg.norm(a+b);ce=p+q*r/math.sin(th/2);s,e=p+a*t-ce,p+b*t-ce;a0=math.atan2(s[1],s[0]);d=math.atan2(e[1],e[0])-a0;d=(d+math.pi)%(2*math.pi)-math.pi;k=max(2,int(abs(d)*r/1.4))
        o+=[tuple(ce+r*np.array((math.cos(a0+d*j/k),math.sin(a0+d*j/k)))) for j in range(k+1)]
    return Polygon([m(*p) for p in o])
def smooth(c,n=3):   # closed curve through traced points
    c=np.array(c,float)
    for _ in range(n):d=np.roll(c,-1,0);c=np.stack([c*.75+d*.25,c*.25+d*.75],1).reshape(-1,2)
    return Polygon([m(*p) for p in c]).simplify(.04)
SW=2.55   # pavement, curb included
B={}      # number -> dict(curb polygon, lots)
def strip(front,back,w):   # lots between two lines; w = widths along the front
    f0,f1,b0,b1=[np.array(p,float) for p in(*front,*back)];t=np.concatenate([[0],np.cumsum(w)])/sum(w);return [Polygon([f0+(f1-f0)*a,f0+(f1-f0)*b,b0+(b1-b0)*b,b0+(b1-b0)*a]) for a,b in zip(t,t[1:])]
def arcstrip(F,Bk,n):   # lots between two curves
    f=[F.interpolate(i/n,normalized=True) for i in range(n+1)];b=[Bk.interpolate(i/n,normalized=True) for i in range(n+1)];o=[]
    for i in range(n):q=[F.interpolate((i+j/4)/n,normalized=True) for j in range(5)];o.append(Polygon([(p.x,p.y) for p in q+[b[i+1],b[i]]]))
    return o
def block(n,curb,lots,kind='lots',side=None):
    inn=curb.buffer(-SW) if side is None else side;L=[]
    for q in lots:
        q=q.intersection(inn)
        if q.geom_type!='Polygon':q=max(getattr(q,'geoms',[q]),key=lambda g:g.area)
        L.append(q)
    B[n]=dict(curb=curb,inner=inn,lots=L,kind=kind)
R_=15;T1,B1=73.7,None
W17=[11]+[10]*16
def vert(n,cx,hw=22.25):   # standard block: 2 x 17 lots + 3 at the bottom
    x0,x1=cx-hw,cx+hw;yt,yb=143.55,-55.55;px=lambda x,y:(x/K+CX,(143.55-y)/K+PY0,R_*.98);c=rnd([px(x0,yt),px(x1,yt),px(x1,yb),px(x0,yb)]);a,b,t=x0+SW,x1-SW,141.
    w=(b-a);block(n,c,strip(((a,t),(a,-30)),((cx,t),(cx,-30)),W17)+strip(((b,t),(b,-30)),((cx,t),(cx,-30)),W17)+strip(((a,-53),(b,-53)),((a,-30),(b,-30)),[14,w-28,14]))
for n,c in zip((13,14,15,17,18,19,20,22,23,24,25),(819.2,888.1,957.1,1027.9,None,None,None,1305.3,1374.4,1442.9,1512)):
    vert(n,{18:-26,19:26,20:78}.get(n) if c is None else (c-CX)*K)
def mid(p,q,t=.5):return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
P=lambda *c:[m(*q) for q in c]
s=SW/K
# 27, 28, 29: shorter, cut by the curve of Rua Projetada 26
for n,x0,x1,c,nr,bw in((27,1552.8,1612.3,[(1612.3,266.5,15),(1552.8,283,13)],12,[12,12,16]),(28,1622.2,1681.2,[(1681.2,284.5,13),(1622.2,265.5,13)],12,[15.5,12,12])):
    cu=rnd([(x0,73.7,15),(x1,73.7,15),*c]);a,b=m(x0+s,0)[0],m(x1-s,0)[0];x=(a+b)/2;y=130-10*nr
    block(n,cu,strip(((a,141),(a,y)),((x,141),(x,y)),[11]+[10]*nr)+strip(((b,141),(b,y)),((x,141),(x,y)),[11]+[10]*nr)+strip(((a,-60),(b,-60)),((a,y),(b,y)),bw))
cu=rnd([(1690.8,73.7,15),(1750.3,73.7,15),(1750.3,334,11),(1690.8,285,8)]);a,b=m(1690.8+s,0)[0],m(1750.3-s,0)[0];x=(a+b)/2
block(29,cu,strip(((a,141),(a,-20)),((x,141),(x,-20)),[11]+[10]*14+[10])+strip(((b,141),(b,-20)),((x,141),(x,-20)),[11]+[10]*14+[10])+strip(((a,-70),(b,-70)),((a,-20),(b,-20)),[27,12.4]))
cu=rnd([(1761.6,73.7,15),(1831.6,73.7,15),(1831.6,321.7,14),(1761.6,321.7,14)]);a,b=m(1761.6+s,0)[0],m(1831.6-s,0)[0];x=(a+b)/2;yb=m(0,321.7-s)[1]
block(31,cu,strip(((a,141),(a,-20)),((x,141),(x,-20)),[11]+[10]*15)+strip(((b,141),(b,-20)),((x,141),(x,-20)),[11]+[10]*15)+strip(((a,yb),(b,yb)),((a,-20),(b,-20)),[13,11,11,13]))
cu=rnd([(1841.3,73.7,14),(1931.5,73.7,14),(1922.5,321.5,14),(1841.3,321.5,14)]);a,x=m(1841.3+s,0)[0],m(1884,0)[0];b0,b1=m(1928.1,0)[0],m(1919,0)[0];w=[12]*3+[12]*2+[13]*4+[14]*2+[16]
block(32,cu,strip(((a,141),(b0,141)),((a,114),(b0,114)),[19,18,25])+strip(((a,114),(a,yb)),((x,114),(x,yb)),w)+strip(((b0,114),(b1,yb)),((x,114),(x,yb)),w))
cu=rnd([(1748,333.3,10),(1921.6,333.3,14),(1920.5,425,14),(1776,425,14),(1764,379,30)]);yt,yb=m(0,333.3+s)[1],m(0,425-s)[1];ym=yt-30.5;f=lambda x,y:(m(x,0)[0],y)
xs=[1735,1787.8,1803.5,1819.3,1835,1850.9,1866.7,1882.8,1898.7,1930];block(34,cu,[box(m(p,0)[0],lo,m(q,0)[0],hi) for lo,hi in((ym,yt),(yb,ym)) for p,q in zip(xs,xs[1:])])
# 33: the curved block around the roundabout
o33=[(1554.1,301),(1560,291),(1592,283),(1624,280.6),(1659.6,287),(1692.2,303.3),(1718.3,323),(1740,349),(1752,375),(1758.5,405),(1755.2,419),(1744.3,425),(1729,424.5),(1714,421),(1702.5,407.6),(1696.5,386),(1681.3,364.5),(1661.7,348.5),(1640,340),(1618.3,338.3),(1594.3,343.8),(1581.3,348.3),(1561.7,343),(1554.1,329.3)]
cu=smooth(o33);c33=np.array(m(1619.5,418.5));ar=lambda r,a0,a1,n=40:LineString([tuple(c33+r*np.array((math.cos(math.radians(a)),math.sin(math.radians(a))))) for a in np.linspace(a0,a1,n)])
block(33,cu,arcstrip(ar(106,106,3),ar(81.5,106,3),14)+arcstrip(ar(58,106,3),ar(81.5,106,3),14)+[Polygon(P((1545,275),(1597,275),(1597,308.5),(1545,308.5))).difference(ar(110,106,90).buffer(.01)),Polygon(P((1545,308.5),(1580,308.5),(1580,326),(1545,326))),Polygon(P((1545,326),(1580,326),(1580,355),(1545,355)))]+strip(((*P((1690,404)),*P((1770,398)))),(*P((1700,430)),*P((1770,430))),[15,11,13]))
# keep the end lots of block 33 from overlapping the radial ones
L=B[33]['lots'];u=unary_union(L[:28])
for i in range(28,len(L)):
    q=L[i].difference(u);L[i]=max(getattr(q,'geoms',[q]),key=lambda g:g.area)
B[33]['lots']=[q for q in L if q.area>60]
# top row (backs on the limit of the plan)
for n,x0,x1,w,g in((2,306.2,495.6,[11]*9+[13,13],0),(6,507,756.8,[10]*17+[15],0),(12,789.7,986.5,[10]*11+[33],-1),(16,998.2,1264.2,[12]+[10]*17+[13.5],0),(21,1275.7,1541.3,[12]+[10]*17+[13.5],0),(26,1553,1750,[20]+[10]*11+[14],1),(30,1761.5,1932.5,[11]+[10]*10+[13],0)):
    cu=rnd([(x0,33),(x1,33),(x1,62.4,15),(x0,62.4,15)]);inn=Polygon(cu.buffer(-SW).union(box(m(x0+s,0)[0],160,m(x1-s,0)[0],m(0,33)[1])).exterior);yb=m(0,62.4-s)[1];yt=m(0,33)[1];q=strip((m(x0+s,0)[0:1]+(yb,),m(x1-s,0)[0:1]+(yb,)),(m(x0+s,0)[0:1]+(yt,),m(x1-s,0)[0:1]+(yt,)),w)
    block(n,cu,q,side=inn)
    if g:B[n]['green']=B[n]['lots'].pop(-1 if g<0 else 0)   # institutional area
def rows(n,cu,l):block(n,cu,l)
# 3 and 7: two rows, 4: slanted bottom
def two(n,c,xl,xr,yt,yb,wt,wb,ends):
    cu=rnd(c);a,b=m(xl,0)[0],m(xr,0)[0];t,d=m(0,yt)[1],m(0,yb)[1];y=(t+d)/2;block(n,cu,strip(((a,t),(b,t)),((a,y),(b,y)),wt)+strip(((a,d),(b,d)),((a,y),(b,y)),wb)+ends)
yt,yb=73.4+s,133-s;q=lambda x0,x1,l,w:strip((m(x0,yt),m(x0,yb)),(m(x1,yt),m(x1,yb)),w)
two(3,[(306.2,73.4,15),(495.8,73.4,15),(495.8,133,15),(306.2,133,15)],332.5,495.8-s,yt,yb,[10]*11+[11],[10]*11+[11],q(306.2+s,332.5,0,[14,12,14]))
two(7,[(507,73.4,15),(758,73.4,14),(744.5,133,15),(507,133,15)],507+s,724,yt,yb,[11]+[10]*15,[11]+[10]*15,q(760,724,0,[13,12,15]))
cu=rnd([(306.4,143.2,14),(496.5,143.2,15),(496.5,178.5,13),(306.4,210.5,14)]);X=lambda x:x;t=143.2+s;sl=lambda x:210.5-s-(x-306.4)*.1683
block(4,cu,strip((m(336,t),m(429,t)),(m(336,172.5),m(429,172.5)),[10]*7)+strip((m(336,sl(336)),m(429,sl(429))),(m(336,172.5),m(429,172.5)),[10,11,13,16,20])+strip((m(429,t),m(469,t)),(m(429,sl(429)),m(469,sl(469))),[10]*3)+strip((m(493,t),m(493,sl(493))),(m(469,t),m(469,sl(469))),[11,14])+strip((m(309.8,t),m(309.8,206)),(m(336,t),m(336,206)),[11,10,10,14]))
cu=rnd([(508,143.4,9),(628,143.4,4),(628,152.3,4),(508,174.5,11)]);block(8,cu,[cu.buffer(-SW)])
def cut(cu,bl):   # block whose back is the limit of the plan: no pavement along that line
    line=LineString(P(*bl)).buffer(SW+.2,cap_style=2);return Polygon(max(getattr(k:=cu.buffer(-SW).union(line.intersection(cu)).buffer(.05).buffer(-.05),'geoms',[k]),key=lambda g:g.area).exterior)
cu=rnd([(307.5,221,12),(500,187.4,10),(505.5,216),(332.5,247.5),(322,277.5,4),(307.5,277.5,8)]);inn=cut(cu,((503,216.5),(332.5,247.5),(323,274)));A=(394,202.5+s);block(5,cu,strip((m(*A),m(500,184+s)),(m(399,235.5),m(505.5,216)),[10]*7+[11]),side=inn);B[5]['green']=Polygon(P((300,215),(394.5,195),(399.2,236),(332.5,250),(318,285),(300,285))).intersection(inn)
cu=rnd([(513.5,183.2,12),(738.3,143,12),(741.8,172.3),(521,213.5)]);inn=cut(cu,((741.8,172.3),(521,213.5)));block(9,cu,strip((m(514,183.2+s),m(738,143+s)),(m(521,213.5),m(741.8,172.3)),[11]+[10]*8+[10]*3+[11]*4+[11]),side=inn)
cu=rnd([(761.5,142.5,5),(778,142.5,6),(778,337.5,14),(727.3,327.5),(755,172.5)]);inn=cut(cu,((760,144),(755,172.5),(727.3,327.5)));q=Polygon(P((732.5,293),(780,300.5),(780,345),(720,330)));block(10,cu,[Polygon(P((725,290),(753.2,296.2),(748,335),(718,330))),Polygon(P((753.2,296.2),(785,301.5),(785,345),(748,335)))],side=inn);B[10]['green']=inn.difference(unary_union([k.buffer(.02) for k in B[10]['lots']]))
cu=smooth([(725,339),(734,340),(744,342.5),(750,350),(751.5,360),(748,369),(741.5,377),(735,390),(731.5,400),(729.5,418),(725,429),(716,433.5),(708,434),(708.3,430),(724,343)],2);inn=cut(cu,((725,339),(708,434)));l=[(724.6,341),(722,356),(718.7,373.5),(714.5,398),(708,434)];r=[(760,341),(760,362.3),(752,377),(745,399.5),(745,440)];block(11,cu,[Polygon(P(l[i],r[i],r[i+1],l[i+1])) for i in range(4)],side=inn)
cu=Polygon(P((69,438.8),(282,438.8),(253.5,538)));inn=cu.difference(LineString(P((60,438.8),(290,438.8))).buffer(SW,cap_style=2));block(1,cu,strip(P((124,442),(281,442)),P((119,465),(253.4,538)),[18.5]+[12.43]*7+[13]),side=inn);B[1]['green']=Polygon(P((60,430),(124.2,430),(118.9,466),(60,440))).intersection(inn)
# ---- green areas (pavement around grass), medians
G={}
G['lagoa1']=dict(curb=Point(*m(1619.8,418)).buffer(66*K,48),kind='lagoa')
G['parque_oeste']=dict(curb=smooth([(785,349.3),(880,349.3),(970,349.3),(983,353),(986.4,366),(986.6,400),(987.5,430),(992,463),(1002,497),(1010,523),(1012.6,550),(1012,574),(1003,586),(988,585.5),(973,581.7),(896.7,560),(833,533),(786.7,508),(760,476.7),(745,443),(740,413),(746.7,386.7),(761.7,363)]),kind='mata')
G['parque']=dict(curb=smooth([(1008,348.6),(1100,348.3),(1200,347.8),(1256,347.6),(1269,356),(1277.5,385),(1292.5,415),(1315,446),(1345,477.5),(1380,500),(1412.5,515),(1433.7,521),(1441.7,529),(1437.5,538),(1405,552.5),(1355,572),(1305,584.5),(1242.5,592.5),(1180,596),(1130,597.5),(1060,595.5),(1036,592),(1026,580),(1026.7,546.7),(1018,513),(1005,470),(999,426.7),(998.2,390),(998.2,360)]),kind='parque')
G['parque_leste']=dict(curb=smooth([(1300,348),(1400,348),(1530,348),(1547,350.5),(1555,362),(1552,379),(1543,398),(1540,422),(1544.5,447.5),(1545,467.5),(1536,489),(1519,505),(1497.5,513.7),(1475,515.5),(1430,508.7),(1392.5,492.5),(1355,467.5),(1320,430),(1295,387.5),(1284.5,362),(1287.5,351.5)]),kind='mata')
for k,c in dict(cant1=[(88,417.6,4),(269.3,417.6,4),(269.3,426.4,4),(88,426.4,4)],cant2=[(38,417.6),(74.6,417.6,4),(74.6,426.4,4),(50,426.4)],cantA=[(705,447),(726.5,447,3),(726.5,453.5,3),(703.5,453.5)],cant3=[(1697.2,437.5,4),(1761.6,437.5,4),(1761.6,446.3,4),(1697.2,446.3,4)],av1=[(312,291.5,3),(319,291.5),(309,325),(304.5,326,2),(306,303,4)],verde_top=[(768.6,33),(777.8,33),(777.8,60.3,4),(768.6,60.3,4)],verde_r2=[(768.6,75.5,3),(778,75.5,4),(778,133,4),(760,133,4)],estrada=[(1959.5,66,1),(1963.5,66,1),(1957,330),(1948,358,3),(1938,358,2),(1941.5,150)],av3=[(1800,436.8,2),(1905,436.8,2),(1924,449),(1933,426,4),(1937.2,430),(1937.2,457),(1764.5,457),(1764.5,446),(1786,446)],rot2=[(1950,364,4),(1960,366,2),(1964.5,398,2),(1937.5,399.5,2),(1938.5,376)]).items():G[k]=dict(curb=rnd(c),kind='canteiro')
# ---- limit of the neighbourhood: every street of the plan
W=10.4*K;top=Polygon(P((296.4,33),(1976,33),(1970,300),(1970,365),(1994,380),(1994,414),(1941,419),(1939,457.5),(1697,457.5),(1620,440),(1540,360),(1290,360),(990,360),(760,360),(745,440),(745,466),(700,466),(708,434),(725,339),(727.3,327.5),(755,172.5),(741.8,172.3),(521,213.5),(505.5,216),(332.5,247.5),(323,277),(344,274),(344,288),(319,291.5),(309,325),(291,392),(282,438.8),(253.5,538),(69,438.8),(2,403.5),(268,403.5),(277,392),(288,354),(294,322),(295,270)))
LIM=unary_union([top,Point(*m(1619.8,418)).buffer((66+10.4)*K,48)]+[G[k]['curb'].buffer(W) for k in('parque_oeste','parque','parque_leste')]).buffer(3).buffer(-6).buffer(3)
LIM=Polygon(LIM.exterior).simplify(.03)
blocks=unary_union([b['curb'] for b in B.values()]+[g['curb'] for g in G.values()])
STREETS=[('RUA PROJETADA 10',0,0),('RUA PROJETADA 11',52,0)]
pickle.dump(dict(B=B,G=G,LIM=LIM,K=K),open(S+'/out/mapa.pkl','wb'))
print('quadras',len(B),'lotes',sum(len(b['lots']) for b in B.values()),{n:len(b['lots']) for n,b in B.items()},'limite',[round(v) for v in LIM.bounds],LIM.geom_type)
if len(sys.argv)>2:   # check against the plan
    im=cv2.resize(cv2.imread(S+'/mapa.png'),None,fx=3/1.28,fy=3/1.28);px=lambda p:[(int((x/K+CX)*3*8),int(((143.55-y)/K+PY0)*3*8)) for x,y in p]
    def dr(g,c,w=1):
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon':cv2.polylines(im,[np.array(px(q.exterior.coords),np.int32)],True,c,w,cv2.LINE_AA,3)
    for b in B.values():
        dr(b['curb'],(0,0,255),2)
        for q in b['lots']:dr(q,(200,0,200),1)
        if 'green' in b:dr(b['green'],(0,255,255),1)
    for b in G.values():dr(b['curb'],(0,0,255),2)
    dr(LIM,(0,200,255),2);cv2.imwrite(S+'/chk.png',im)
    for i,(a,b_,c,d) in enumerate(((0,20,800,560),(680,20,1320,612),(1260,20,2000,612))):cv2.imwrite(S+f'/chk{i}.png',im[b_*3:d*3,a*3:c*3])
