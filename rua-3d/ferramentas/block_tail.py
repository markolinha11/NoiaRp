# islands far from the start of the street get finer light now that the player walks everywhere
for q in g.isl:
    y=q['o'][1]+(q['a'][1]*q['w']+q['b'][1]*q['h'])/2
    if q['kind']!='far':q['dens']*=(1 if y<28 else .72 if y<55 else .62)/light_dens(y)
BX=47.4;SY,NY=-36.3,136.3
def done(name,M,t,ends,seg,grid):
    global g,SW,COL,CARS
    M=np.array(M,float);an=math.atan2(M[1,0],M[0,0]);w=lambda x,y:(M@V(x,y)+V(*t)).tolist()
    SECT.append(dict(name=name,M=M,t=V(*t),ends=ends,grid=grid,lm=g.lm,isl=g.isl,vl=g.vl,ph=g.ph,
        col=dict(circles=[[*w(x,y),r] for x,y,r in COL['c']],boxes=[[*w(x,y),a,b,c+an] for x,y,a,b,c in COL['b']],cars=[[*w(x,y),a+an,c] for x,y,a,c in CARS],
        street=dict(o=list(t),rot=int(M[0,0]==0),ends=list(ends),seg=seg,ramps=[[s,y0+a,y0+b] for s,y0,gt,_,_ in SW for a,b in gt if b-a>1.5]))))
    print(name,'lm',len(g.lm),'vl',len(g.vl),'ph',len(g.ph),'cars',len(CARS))
    g=Geo();SW=[];COL['c'],COL['b'],CARS=[],[],[]
done('A',[[1,0],[0,1]],(0,0),(-30,130),10,(-6.25,15.26,-42.5,142.6))

light_dens=lambda y:.62
def h_comercio(s,y0,col,band,name,sub='',num=''):
    d=.62;p=F(s,y0);D=(.8,4.),(5.2,8.6);lot(s,y0,[]);wall(s,y0,0,10,0,.1,3.9,'plaster',col,[(a,b,.1,2.6) for a,b in D],.2,d,back=False)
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
COM={'1':(srgb('#a3281c'),'MERCADINHO DA VILA','FRIOS   BEBIDAS   HORTIFRUTI'),'2':(srgb('#1f5a3a'),'BAR DA ESQUINA','PORÇÕES E CERVEJA GELADA'),'3':(srgb('#1d3f78'),'BORRACHARIA','24 HORAS'),'4':(srgb('#8a4a14'),'PADARIA PÃO QUENTE','CAFÉ DA MANHÃ')}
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
    trees([(sb,13.),(sb,33.),(so,6.2),(so,36.2)]);weeds(70,-3,50);patches([(1.3,14,1.2,2.2),(-1.4,30,1.,3.)]);g.ph.append(('water_manhole_cover','*',V(.3,22.,zr(.3)-.045),1.,1));bin_(so,3.9);bin_(so,23.9)
    rows(so,range(-26,70,10))
import json
cross('S',SY,-1,21,['m','2','c','f','m','m'],('azul','creme','VENDE-SE',(.12,.02,.02)),12);car(2.7,19,0,(.45,.3,.03));car(-2.7,29.,math.pi,(.62,.62,.6))
done('S',[[0,1],[-1,0]],(0,SY),(6.3,41.1),8.7,(-6.25,6.26,5.,42.5))
cross('N',NY,1,22,['m','s','4','m','c','m'],('verde','rosa','JESUS TE AMA',(.03,.05,.2)),14);car(-2.7,22,math.pi,(.02,.05,.13));car(2.7,33,.01,(.3,.31,.32))
done('N',[[0,1],[-1,0]],(0,NY),(6.3,41.1),8.7,(-6.25,6.26,5.,42.5))
R.bit_generator.state=np.random.default_rng(23).bit_generator.state
seq('mcfmsmocm1mcsfmm',L,range(-30,130,10),21);seq('mfmc3smmcofmscmfcm',Rr,range(-40,140,10),18);walks();road(-30,16,10)
for y in(-42.6,140):wall(Rr,y,0,2.6,0,.1,2.6,'plaster',C['bege'],[],.16,.62,cap=(.6,.58,.55))
poles([-28,0,30,60,90,127.8]);trees([(s,y+2.5) for s,y in((L,-20),(Rr,-10),(L,10),(Rr,30),(L,40),(Rr,50),(L,70),(Rr,80),(L,100),(Rr,110))],95);weeds(170,-30,130)
patches([(1.4,-12,1.1,2.4),(-1.2,24,1.6,1.4),(.7,57,.8,3.6),(-1.6,93,1.3,2.2)]);[g.ph.append(('water_manhole_cover','*',V(.3,y,zr(.3)-.045),1.,1)) for y in(-5,48,101)]
for s,y in((Rr,-20),(L,20),(Rr,40),(L,80),(Rr,100)):bin_(s,y-.1)
g.ph.append(('covered_car','*',V(2.6,64,0),.02,1));COL['b'].append([2.6,64,.92,2.25,.02])
for x,y,a,c in((2.72,-3,0,(.13,.013,.012)),(-2.72,16,math.pi,(.5,.5,.5)),(-2.7,47,math.pi,(.05,.09,.2)),(2.72,86,0,(.62,.62,.6)),(-2.72,112,math.pi,(.02,.09,.05))):car(x,y,a,c)
rows(Rr,range(-40,140,10))
done('B',[[1,0],[0,1]],(BX,0),(-30,130),10,(-9.25,6.26,-42.5,142.6))
ky=np.arange(-65,167.6,2.5);json.dump(dict(BX=BX,SY=SY,NY=NY,hill=[float(ky[0]),2.5,[round(float(q),4) for q in hill(ky)]],sectors={q['name']:q['col'] for q in SECT}),open(S+'/out/cidade.json','w'))
import pickle;pickle.dump(SECT,open(S+'/out/geo.pkl','wb'))
