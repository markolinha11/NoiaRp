# ================= REAL FACADES 2 (from the photos): Setvalley 2, block 8, lots 24 to 27 =================
# white gate (693), black gate (703), semi-detached pair and the empty corner. Built straight and turned with the street.
R.bit_generator.state=np.random.default_rng(57).bit_generator.state
_m2=__import__('pickle').load(open(S+'/out/mapa2.pkl','rb'));_A7=np.array(_m2['ST']['A7'].coords)[-2:];_e=(_A7[1]-_A7[0])/np.linalg.norm(_A7[1]-_A7[0])
MH=np.array([[_e[1],_e[0]],[-_e[0],_e[1]]]);_L=_m2['B'][108]['lots'];_c=lambda i:(np.array(_L[i-1].exterior.coords)[:-1]-_A7[0])@_e
TH=_A7[0]+_e*_c(24).min();WH=(_c(26).max()-_c(24).min())/3;s=-1;d=1.
loc=lambda q:(np.asarray(q,float)-TH)@MH   # world -> straight frame
def aro(p,u,z,r,v,rr,col,n=26,a0=0.,a1=6.2832):g.tube([p(u+r*math.cos(a),v,z+r*math.sin(a)) for a in np.linspace(a0,a1,n)],rr,'metal',col,5)
def quadro(p,a,b,v,z0,z1,w,col,dp=.05):
    for q in((a,a+w,z0,z1),(b-w,b,z0,z1),(a,b,z1-w,z1),(a,b,z0,z0+w)):g.box(p(q[0],v-.012,q[2]),p(q[1],v+dp,q[3]),'metal',col,seg=1.)
def ripas(p,a,b,v,z0,z1,n,col,h=.035):
    for i in range(n):z=z0+(z1-z0)*(i+.5)/n;g.box(p(a,v,z-h/2),p(b,v+.025,z+h/2),'metal',col,seg=1.)
def fundo(y0,vm=18.2,co=(.72,.71,.68)):wall(s,y0,0,WH,vm,.1,2.3,'cement',co,[],.14,.35)
def piso(y0,v0,v1,u0=.0,u1=None):g.plane(F(s,y0)(u0,v0,.112),Y,s*X,(WH if u1 is None else u1)-u0,v1-v0,Z,'cement',(.62,.61,.58),dens=.35,kind='top')
def relogio(p,u,z,v=0.):g.box(p(u,v-.012,z),p(u+.3,v-.002,z+.46),'flat',(.03,.03,.032));g.box(p(u+.04,v-.03,z+.03),p(u+.26,v-.01,z+.42),'metal',(.5,.51,.5));g.box(p(u+.08,v-.034,z+.22),p(u+.22,v-.029,z+.36),'glass',(.04,.05,.05))
def plantas(q,h,n,k=0):
    for i in range(n):tuft(q+V(R.uniform(-.25,.25),R.uniform(-.25,.25),0),h*R.uniform(.6,1.1),4 if (i+k)%3 else 5)
def conico(q,h,r):   # clipped shrub shaped like a cone
    g.tube([q,q+Z*h*.8],[.03,.012],'bark',(.7,.62,.55),5);COL['c'].append([q[0],q[1],r*.55]);n=170
    g.lathe(q,Z,[(r*.4,.12),(r*.72,h*.22),(r*.6,h*.5),(r*.3,h*.8),(0,h*.95)],'flat',(.012,.024,.007),10)
    for i in range(n):
        t=(i+.5)/n;a=i*2.399;rr=r*(1-t)**.75*(.75+.25*min(1,t*7));o=V(math.cos(a),math.sin(a),.25);c=q+V(math.cos(a)*rr*.72,math.sin(a)*rr*.72,.1+h*.92*t);g.card(c,nz(o+Z*.5),nz(np.cross(o,V(*R.normal(0,1,3)))),.24,.24,i%2,nz(o+Z*.2),tuple(np.array((.95,1,.8))*R.uniform(.65,1.12)),.1,bool(i%2))
def lixeira(y,col,saco=False):
    n=len(g.vl);bin_(s,y)
    for i in range(n,len(g.vl)):m_,t,P,uv,N=g.vl[i];g.vl[i]=(m_,col,P,uv,N)
    COL['c'].append([-4.15,y,.22])
    if saco:
        for a,b,r,c in((-.06,-.2,.2,(.62,.63,.64)),(.02,.06,.22,(.72,.73,.75)),(-.02,.27,.15,(.5,.42,.33)),(.05,-.05,.17,(.66,.67,.7))):g.lathe(V(-4.15+a,y+b,1.14),Z,[(.02,0),(r*.8,r*.25),(r,r*.7),(r*.75,r*1.25),(r*.22,r*1.6),(r*.3,r*1.85)],'gloss',c,9)
# ---------------- 693: grey wall, white gates
y0=0.;p=F(s,y0);W=WH;cz=srgb('#a3a19e');br=(.8,.8,.78);bg_=srgb('#bdb4a2');b2=srgb('#c9c0ae');ST['open']=1
GA,GB=(.32,3.42,.1,2.36),(4.2,5.16,.1,2.2);wall(s,y0,0,W,0,.1,2.42,'plaster',cz,[GA,GB],.15,d,cap=(.55,.55,.54));ST['open']=0
g.box(p(.22,-.03,.1),p(.34,.16,2.42),'metal',br,seg=1.);g.box(p(3.4,-.03,.1),p(3.52,.16,2.42),'metal',br,seg=1.);g.box(p(.22,-.03,2.34),p(3.52,.16,2.42),'metal',br,seg=1.)
sol(s,y0,.3,3.45,.02,.12,.1,2.36);sol(s,y0,4.2,5.16,.02,.12,.1,2.2)
for a,b,z1 in((.36,3.38,2.32),(4.24,5.12,2.18)):   # leaf: slats, plain sheet, slats
    quadro(p,a,b,.04,.14,z1,.055,br);m=(a+b)/2
    ripas(p,a,b,.05,z1-.36,z1-.06,4,br);g.box(p(a,.045,z1-.52),p(b,.09,z1-.38),'metal',br,seg=1.);g.box(p(a,.05,.72),p(b,.085,z1-.57),'metal',br,seg=.8);g.box(p(a,.045,.5),p(b,.09,.64),'metal',br,seg=1.);ripas(p,a,b,.05,.19,.48,4,br)
    if b-a>2:g.box(p(m-.02,.055,.16),p(m+.02,.08,z1),'metal',br,seg=1.);[g.tube([p(m-1.02+.1*(k%2),.025,1.13+k*.085),p(m+.98-.09*(k==0),.025,1.13+k*.085)],.012,'metal',(.68,.67,.63),6) for k in range(4)]
g.tube([p(4.99,.0,.98),p(4.99,-.02,1.03),p(4.99,-.02,1.5),p(4.99,.0,1.55)],.014,'metal',(.7,.7,.7),6);ramp(s,y0,.45,3.3)
g.ph.append(('#txt','693',p(3.86,-.006,1.93),s,.1,(.35,.35,.34)));g.box(p(3.6,-.012,2.02),p(3.8,-.002,2.26),'flat',(.72,.5,.06));g.box(p(3.65,-.015,2.08),p(3.75,-.012,2.2),'flat',(.05,.05,.05))
g.box(p(3.83,-.04,1.42),p(3.93,-.002,1.57),'metal',(.16,.17,.18));g.box(p(3.845,-.043,1.5),p(3.915,-.04,1.56),'glass',(.4,.42,.45))
g.box(p(5.52,-.012,1.45),p(5.82,-.002,1.57),'metal',(.6,.58,.5));g.box(p(5.55,-.016,1.49),p(5.79,-.012,1.54),'flat',(.12,.2,.4))
g.box(p(5.62,-.008,.84),p(5.86,-.002,.96),'flat',(.04,.04,.04));[g.box(p(5.63+k*.04,-.012,.85),p(5.65+k*.04,-.008,.95),'metal',(.4,.4,.4)) for k in range(6)]
relogio(p,9.6,1.2)
# house behind: plain parapets of three heights and a covered garage
piso(y0,.15,5.4);caixa(s,y0,2.75,5.5,4.6,16,.1,3.55,'plaster',bg_,.7,'flr');g.plane(p(2.75,4.6,3.55),Y,s*X,2.75,11.4,Z,'cement',(.5,.48,.45),dens=.25,kind='top');g.lbox(p(2.7,4.55,3.55),p(5.55,4.75,3.6),'concrete',(.6,.58,.54),dens=.6)
caixa(s,y0,3.2,4.9,6.4,8.6,3.55,4.45,'plaster',bg_,.6,'fblrt');caixa(s,y0,5.5,9.4,4.4,16,.1,2.95,'plaster',b2,.7,'fr');caixa(s,y0,5.4,9.5,3.5,16,2.95,4.0,'plaster',b2,.9,'fblrtu');window(s,y0,6.4,8.4,1.05,2.2,4.38,(.75,.75,.74),panes=4)
g.lbox(p(5.36,3.46,4.),p(9.54,3.66,4.05),'concrete',(.6,.58,.54),dens=.6);caixa(s,y0,.12,2.75,9.,16,.1,3.3,'plaster',bg_,.5,'flrt');door(s,y0,1.,1.9,.1,2.2,9.)
for u in(8.9,10.):   # the two service posts at the boundary
    q=p(u,.62,.1);g.tube([q,q+Z*5.6],[.1,.075],'concrete',(.86,.85,.82),10,True);sol(s,y0,u-.09,u+.09,.53,.71,.1,5.7);g.lathe(q+Z*4.7+V(.09,0,0),Z,[(.02,0),(.045,.03),(.03,.06),(.045,.1),(0,.13)],'gloss',(.75,.73,.7),8)
    g.tube(sag(q+Z*5.45,V(-4.3,-3.9 if u<9 else 2*WH+5.04,7.0 if u<9 else 6.3),.35,8),.008,'flat',(.02,.02,.02),3)
fundo(y0);wallv(s,y0,.15,18.2,-.0,.1,2.3,'cement',(.74,.73,.7),d=.4)
conico(p(6.75,-2.0,.15),1.75,.42);conico(p(8.95,-1.98,.15),1.6,.44)
# ---------------- 703: concrete portal with slim salmon brick, dark sheet gate
y0=WH;p=F(s,y0);cl=srgb('#c9c6c0');gf=srgb('#5b6167');gt=srgb('#2d2e32');ST['open']=1
g.lbox(p(.0,-.22,.1),p(.78,.3,3.62),'plaster',cl,dens=1.,f='xXyYZ');sol(s,y0,0,.78,-.22,.3,.1,3.62)
g.lbox(p(3.22,-.22,.1),p(3.5,.3,3.62),'plaster',cl,dens=1.,f='xXyYZ');sol(s,y0,3.22,3.5,-.22,.3,.1,3.62)
g.lbox(p(.78,-.22,3.38),p(3.22,.3,3.62),'plaster',cl,dens=1.,f='xXZz');sol(s,y0,.78,3.22,-.22,.3,3.38,3.62)
k0=len(g.lm);g.plane(p(.78,.14,.1),Y,Z,2.44,3.28,-s*X,'facade',(1.02,.72,.56),dens=1.2)
for i in range(k0,len(g.lm)):m_,t,k,P,uv,P2,n=g.lm[i];g.lm[i]=(m_,t,k,P,[(a*1.35,b*3.1) for a,b in uv],P2,n)
g.plane(p(.78,.3,.1),Y,Z,2.44,3.28,s*X,'plaster',cl,dens=.4);sol(s,y0,.78,3.22,.14,.3,.1,3.38)
wall(s,y0,3.5,4.62,0,.1,3.0,'plaster',cl,[],.15,d,cap=(.75,.74,.72));ST['open']=0
g.lbox(p(4.5,-.12,.1),p(4.66,.2,2.78),'plaster',cl,dens=1.);g.lbox(p(W-.3,-.12,.1),p(W,.5,2.78),'plaster',cl,dens=1.);g.lbox(p(4.66,-.12,2.56),p(W-.3,.2,2.78),'plaster',cl,dens=1.,f='xXZz')
sol(s,y0,4.5,4.66,-.12,.2,.1,2.78);sol(s,y0,W-.3,W,-.12,.5,.1,2.78);sol(s,y0,4.66,W-.3,-.12,.2,2.56,2.78);sol(s,y0,4.66,W-.3,.03,.12,.1,2.56)
a,b,c=4.66,5.86,W-.3;g.box(p(a,.05,.12),p(c,.1,2.56),'metal',gt,seg=.7)
for q in((a,a+.09,.1,2.56),(b-.06,b+.09,.1,2.56),(c-.09,c,.1,2.56),(a,c,2.48,2.56)):g.box(p(q[0],.0,q[2]),p(q[1],.06,q[3]),'metal',tuple(x*.8 for x in gt),seg=1.)
for z in(.5,.86,1.62,1.98):g.box(p(b+.1,.044,z-.008),p(c-.1,.05,z+.008),'flat',(.012,.012,.013));g.box(p(b+.1,.036,z+.009),p(c-.1,.05,z+.022),'metal',tuple(x*1.5 for x in gt),seg=1.)
quadro(p,a+.14,b-.12,.045,.2,2.4,.02,tuple(x*.7 for x in gt),.01);[g.box(p(a+.16,.044,z-.006),p(b-.14,.05,z+.006),'flat',(.012,.012,.013)) for z in(.5,.86,1.62,1.98)]
g.tube([p(b-.3,.03,.8),p(b-.3,-.01,.85),p(b-.3,-.01,1.55),p(b-.3,.03,1.6)],.013,'metal',(.1,.1,.11),6);ramp(s,y0,6.,W-.4)
for ch,u,z in(('7',3.72,2.3),('0',3.9,2.12),('3',4.1,1.93)):g.ph.append(('#txt',ch,p(u,-.014,z),s,.2,(.025,.026,.03)))
g.box(p(3.78,-.014,1.5),p(4.04,-.002,1.62),'metal',(.55,.4,.25));g.box(p(3.8,-.018,1.525),p(4.02,-.014,1.6),'flat',(.7,.7,.7));g.box(p(4.16,-.035,1.42),p(4.25,-.002,1.55),'metal',(.03,.03,.035))
relogio(p,.38,1.22,-.22);g.box(p(.98,.125,.75),p(1.24,.138,1.),'metal',(.66,.66,.64))
piso(y0,.3,4.);wall(s,y0,2.2,9.6,4.,2.72,4.05,'plaster',gf,[],.15,.9,back=False);caixa(s,y0,2.2,9.6,4.,15.5,.1,2.7,'plaster',cl,.6,'flr');window(s,y0,3.,4.9,1.1,2.2,3.98,(.05,.05,.055),panes=3);window(s,y0,6.4,8.8,.12,2.3,3.98,(.05,.05,.055),panes=4)
for u,nn in((2.2,-Y),(9.6,Y)):g.plane(p(u,4.,2.7),s*X,Z,11.5,1.35,nn,'plaster',gf,dens=.6)
g.plane(p(2.2,15.5,2.7),Y,Z,7.4,1.35,s*X,'plaster',gf,dens=.3);g.plane(p(2.2,4.,4.05),Y,s*X,7.4,11.5,Z,'cement',(.5,.49,.47),dens=.25,kind='top');sol(s,y0,2.2,9.6,4.,15.5,2.7,4.05);g.lbox(p(2.15,3.95,4.05),p(9.65,4.15,4.1),'concrete',(.6,.62,.64),dens=.6)
caixa(s,y0,1.2,4.6,4.8,8.,4.05,4.35,'plaster',gf,.7,'fblrt');caixa(s,y0,4.75,5.95,5.6,7.4,4.05,4.75,'plaster',gf,.7,'fblrt');fundo(y0);wallv(s,y0,.3,18.2,-.08,.1,2.45,'plaster',cz,d=.45)
q=p(1.62,-.95,.15);tree(q,1.75,[1,0,1],.42,.1,26,.022,(.12,.1),.55,.42);COL['c'].append([q[0],q[1],.08]);plantas(p(2.35,-1.0,.15),.55,9);shrub(p(2.5,-.95,.15),.75,1,12)
for u,v,a in((2.85,-.75,.3),(2.98,-.98,1.1),(2.9,-1.25,.1),(1.3,-1.35,.5)):q=p(u,v,.15);r_=rotz(a);g.box(q-V(.05,.1,0),q+V(.05,.1,.07),'brick',(1,.95,.7),rot=r_,org=q)
g.box(p(1.0,-.62,.152),p(1.6,-.2,.156),'concrete',(.8,.8,.78),f='Z');g.box(p(1.14,-.5,.156),p(1.46,-.32,.159),'flat',(.05,.05,.05),f='Z');lixeira(y0-.45,(.05,.05,.055))
# ---------------- semi-detached pair with the two decorated gates
y0=2*WH;p=F(s,y0);cw=srgb('#c4c4c1');ck=(.03,.032,.031);cp=(.046,.048,.044);HT=2.72;ST['open']=1
wall(s,y0,4.12,W-4.12,0,.1,HT,'plaster',cw,[],.16,d);ST['open']=0
for a,b in((0,.24),(W-.24,W)):g.lbox(p(a,-.34,.1),p(b,.3,HT+.08),'plaster',cw,dens=1.,f='xXyYZ');sol(s,y0,a,b,-.34,.3,.1,HT+.08)
for i in range(6):   # vent slots of the right pier
    for k in range(2):g.box(p(W-.006,-.2+k*.14,1.85+i*.07),p(W+.002,-.09+k*.14,1.885+i*.07),'flat',(.05,.05,.05))
g.box(p(0,-.05,HT),p(W,.19,HT+.045),'metal',(.62,.64,.66),seg=1.2);sol(s,y0,.24,W-.24,-.03,.16,HT-.08,HT+.045)
def portao(f):   # f: from the outer pier towards the middle
    def bx(a,b,v0,v1,z0,z1,m,c,seg=1.):u=sorted((f(a),f(b)));g.box(p(u[0],v0,z0),p(u[1],v1,z1),m,c,seg=seg)
    for a,b in((.24,.32),(1.18,1.34),(4.02,4.12)):bx(a,b,-.02,.1,.1,HT,'metal',ck)
    bx(.24,4.12,-.02,.1,HT-.1,HT,'metal',ck)
    for a,b in((.32,1.18),(1.34,4.02)):
        for i in range(6):z=2.16+i*.077;bx(a,b,.03,.055,z,z+.034,'metal',ck)
        bx(a,b,.0,.07,1.98,2.12,'metal',ck);bx(a,b,.012,.06,1.78,1.98,'metal',cp);bx(a,b,.0,.07,1.74,1.78,'metal',ck);bx(a,b,.03,.06,.62,1.74,'metal',cp,.45)
        for z in(.58,.38,.18):bx(a,b,.0,.07,z,z+.05,'metal',ck)
        [bx(a,b,.018,.06,z0+.01,z1-.01,'metal',cp,.45) for z0,z1 in((.11,.19),(.22,.39),(.42,.59))]
    bx(2.95,2.98,.02,.05,2.12,2.62,'metal',ck)
    us=sorted((f(.24),f(4.12)));sol(s,y0,us[0],us[1],.0,.1,.1,HT)
    aro(p,f(2.98),1.2,.42,.022,.02,ck);aro(p,f(3.05),1.17,.27,.022,.017,ck,22)
    for k in(-1,0,1):g.tube([p(f(1.36),.02,1.2+k*.055),p(f(2.74),.02,1.2+k*.055)],.012,'metal',ck,5)
    for k in range(3):q=[p(f(3.72)+.13*x,.022,1.55-k*.35+.13*z) for x,z in((1,0),(0,1),(-1,0),(0,-1),(1,0))];g.tube(q,.009,'metal',ck,4)
    aro(p,f(.62),1.2,.24,.022,.015,ck,18);[g.tube([p(f(.34),.02,1.2+k*.05),p(f(.55),.02,1.2+k*.05)],.009,'metal',ck,4) for k in(-1,0,1)]
    g.tube([p(f(.98),.02,.86),p(f(.98),-.035,.9),p(f(.98),-.035,1.62),p(f(.98),.02,1.66)],.02,'metal',(.06,.065,.06),6)
portao(lambda a:a);portao(lambda a:W-a);ramp(s,y0,1.4,3.95);ramp(s,y0,W-3.95,W-1.4)
m=W/2;dg=(.075,.08,.08)
for sg in(-1,1):
    a=m+sg*.32;g.box(p(a-.14,-.015,1.56),p(a+.14,-.002,1.68),'metal',(.03,.032,.035));g.box(p(a-.09,-.017,1.605),p(a+.09,-.015,1.63),'flat',(.5,.5,.5))
    a=m+sg*.36;g.box(p(a-.18,-.03,.85),p(a+.18,-.002,1.16),'metal',dg);g.box(p(a-.08,-.034,1.03),p(a+.08,-.03,1.1),'glass',(.3,.33,.33));a=m+sg*.68;g.box(p(a-.045,-.03,1.42),p(a+.045,-.002,1.58),'metal',(.02,.02,.022))
for z,e in((1.24,1.72),(.72,1.14)):g.box(p(m-.14,-.025,z),p(m+.14,-.002,e),'metal',dg);[g.box(p(m-.08,-.028,z+.1+k*.08),p(m+.08,-.025,z+.115+k*.08),'flat',(.3,.31,.3)) for k in range(3)]
def concertina(a,b,z,v,r=.17,st=.2):
    n=int((np.linalg.norm(np.array(b)-a))/st*9);A,B=p(a[0],a[1],z+r),p(b[0],b[1],z+r);e=nz(B-A);w=np.cross(e,Z);g.tube([A+(B-A)*i/n+(w*math.cos(i*.698)+Z*math.sin(i*.698))*r for i in range(n+1)],.006,'metal',(.62,.63,.64),3)
concertina((.1,0),(W-.1,0),HT+.05,0.);concertina((W-.06,.2),(W-.06,4.6),HT-.1,0.)
piso(y0,.16,5.);HB=3.5
body(s,y0,1.75,W-1.75,5.,15.5,HB,'plaster',srgb('#b3b0a6'),[(2.4,3.6,1.1,2.2),(W-3.6,W-2.4,1.1,2.2),(3.85,4.7,.1,2.25),(W-4.7,W-3.85,.1,2.25)],.8,slab=False,win=(.72,.72,.7))
gable(s,y0,1.75,W-1.75,5.,15.5,HB,1.25,.55,(.95,.85,.78),.8,'plaster',srgb('#b3b0a6'));wallv(s,y0,.16,5.,m-.06,.1,2.3,'plaster',cw,d=.5)
wallv(s,y0,.3,18.2,-.0,.1,2.5,'plaster',cw,d=.5);wallv(s,y0,.3,18.2,W-.13,.1,HT-.1,'cement',(.8,.79,.77),d=.6);fundo(y0,co=(.8,.79,.77))
plantas(p(m-.85,-1.95,.15),.62,11);plantas(p(m-1.0,-1.95,.15),.4,6,1);shrub(p(m-1.1,-1.9,.15),.7,0,9)
for i in range(46):tuft(p(m+R.uniform(.1,1.5),-1.95+R.uniform(-.38,.38),.15),R.uniform(.09,.2),5 if i%2 else 4)
lixeira(y0+m+.42,(.16,.09,.06),True)
q=V(-4.12-.0,y0+m-.32,.1);g.tube([q,q+Z*3.5,q+Z*7.6],[.15,.125,.095],'concrete',(.72,.7,.66),12,True);COL['c'].append([q[0],q[1],.17]);g.lathe(q+Z*6.1+V(-.12,0,0),Z,[(.02,0),(.05,.03),(.03,.06),(.05,.1),(0,.14)],'gloss',(.75,.73,.7),8);g.box(q+V(-.3,-.1,5.0),q+V(-.12,.1,5.25),'flat',(.03,.03,.03))
g.tube(sag(q+Z*6.15,p(m,5.0,3.3),.3,8),.008,'flat',(.02,.02,.02),3)
# ---------------- empty corner: low brick edge along the pavement, tall grass
q27=_m2['B'][108]['lots'][26];co=loc(np.array(q27.exterior.coords)[:-1]);rua=_m2['B'][108]['curb'].exterior;pt=__import__('shapely.geometry',fromlist=['Point']).Point
wd=lambda q:np.asarray(q)@MH.T+TH;n=len(co);ED=[(co[i],co[(i+1)%n]) for i in range(n)]
if sum(a[0]*b[1]-a[1]*b[0] for a,b in ED)<0:ED=[(b,a) for a,b in ED]
for a,b in ED:   # counter-clockwise: outside is to the right
    L_=np.linalg.norm(b-a)
    if L_<.02 or rua.distance(pt(*wd((a+b)/2)))>2.8:continue
    e=(b-a)/L_;nn=V(e[1],-e[0],0);A,B=V(*a,0),V(*b,0);I=-nn*.13
    for z0,z1,o,tn in((.1,.24,0,(1.,.8,.6)),(.24,.38,.012,(1.08,.9,.7))):
        f=-nn*o;uv=[(0,z0/.5),(L_/2.45,z0/.5),(L_/2.45,z1/.5),(0,z1/.5)];g.poly([A+f+Z*z0,B+f+Z*z0,B+f+Z*z1,A+f+Z*z1],'brick',tn,uv=uv,hint=nn);g.poly([A+I+Z*z0,B+I+Z*z0,B+I+Z*z1,A+I+Z*z1],'brick',tn,uv=uv,hint=-nn)
    g.poly([A+Z*.38,B+Z*.38,B+I+Z*.38,A+I+Z*.38],'brick',(.95,.8,.62),uv=[(0,0),(L_/2.45,0),(L_/2.45,.06),(0,.06)],hint=Z);k=max(1,int(math.ceil(L_/.3))) if min(abs(e[0]),abs(e[1]))>.02 else 1
    for i in range(k):q=np.array([a+(b-a)*i/k,a+(b-a)*(i+1)/k,a+(b-a)*i/k+I[:2],a+(b-a)*(i+1)/k+I[:2]]);SOL.append([q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),.1,.38])
    for t in np.arange(.3,L_,.55):tuft(V(*(a+e*t),.145)+nn*.05,R.uniform(.06,.15),4)
pi27=q27.buffer(-.35);bb=(co[:,0].min(),co[:,0].max(),co[:,1].min(),co[:,1].max());k=0
while k<520:
    q=np.array([R.uniform(bb[0],bb[1]),R.uniform(bb[2],bb[3])])
    if pi27.contains(pt(*wd(q))):
        tuft(V(*q,.14),R.uniform(.3,.62)*(1.25 if R.random()<.12 else 1),5 if R.random()<.12 else 4);k+=1
for u,v in((3*WH+2.4,9.5),(3*WH+5.,6.),(3*WH+1.2,14.)):
    if pi27.contains(pt(*wd((-6.3-v,u)))):shrub(V(-6.3-v,u,.12),1.15,0,14)
SOLH=SOL;SOL=[];done('H',MH,TH,(-40,60),10,(-26,8.01,-8,WH*3+15.01))
SECT[-1]['col']['solids']=[[round(float(x),3) for x in q] for q in SOLH];SECT[-1]['col']['giro']=[round(float(x),6) for x in(TH[0],TH[1],MH[0,0],MH[1,0])]
SECT[-1]['col']['street'].update(ang=math.atan2(MH[1,0],MH[0,0]))
