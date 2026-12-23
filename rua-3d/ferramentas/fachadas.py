# ================= MORE HOUSE FRONTS =================
def gable2(s,y0,u0,u1,v0,v1,z,rise,ov=.5,tint=(1,1,1),d=1.,wt=None,front=True):   # ridge points to the street
    p=F(s,y0);um=(u0+u1)/2;L_=math.hypot(um-u0,rise);k=(L_+ov)/L_;sol(s,y0,um+(u0-um)*k,um+(u1-um)*k,v0,v1,z-.3,z+rise+.05,1,y0+um,rise/(um-u0));w=v1-v0
    for ue in(u0,u1):
        e=p(um+(ue-um)*k,v0,z+rise-rise*k);b=p(um,v0,z+rise)-e;ln=np.linalg.norm(b);b/=ln;n=nz(np.cross(X,b));n=n if n[2]>0 else -n
        g.plane(e,s*X,b,w,ln,n,'roof',tint,dens=d,kind='top');g.plane(e-n*.09,s*X,b,w,ln,-n,'wood',(.5,.36,.25),dens=d*.4,kind='under')
        for vv in(v0,v1):q=p(0,vv,0)[0]-e[0];o=e+X*q;g.poly([o,o+b*ln,o+b*ln-n*.13,o-n*.13],'wood',(.4,.27,.17),hint=(-s*X if vv==v0 else s*X))
        g.box(p(um+(ue-um)*k-.03,v0,e[2]-.13),p(um+(ue-um)*k+.03,v1,e[2]-.0),'wood',(.42,.28,.18),seg=2)
    m_=int(w/.38)
    for i in range(m_):q=p(um,v0+i*.38,z+rise);g.tube([q,q+s*X*.41+Z*.012],[.125,.11],'roof',tuple(c*R.uniform(.75,1.1) for c in tint),7)
def tri(s,y0,u0,u1,v,z,rise,mat,wt):p=F(s,y0);g.poly([p(u0,v,z),p(u1,v,z),p((u0+u1)/2,v,z+rise)],mat,wt,hint=-s*X);g.poly([p(u0,v+.02,z),p(u1,v+.02,z),p((u0+u1)/2,v+.02,z+rise)],mat,wt,hint=s*X)
def picket(s,y0,a,b,z,h,col,v=.07,st=.15):
    p=F(s,y0);n=int((b-a)/st)
    for i in range(n):u=a+(i+.5)*(b-a)/n;g.box(p(u-.045,v,z),p(u+.045,v+.02,z+h),'wood',tuple(c*R.uniform(.85,1.1) for c in col),f='xXyYZ')
    for zz in(z+.12,z+h-.2):g.box(p(a,v+.02,zz),p(b,v+.05,zz+.06),'wood',col)
def h_moderna(s,y0,c,c2,gc,num=''):   # two boxes, stone panel, wide glass
    d=light_dens(y0);p=F(s,y0);gu=(4.6,9.6);wc=C['branco'];lot(s,y0,[gu,(3.2,4.1)]);yard(s,y0,d,'cement',(.72,.71,.68));br=(.028,.028,.03)
    wall(s,y0,2.4,10,0,.1,2.7,'plaster',wc,[(*gu,.1,2.7),(3.2,4.1,.1,2.4)],.16,d,cap=(.3,.29,.28));wall(s,y0,0,2.4,-.04,.1,3.1,'facade',(.9,.85,.78),[],.24,d,cap=(.3,.29,.28));sol(s,y0,2.38,2.4,0,.2,.1,3.1)
    gate(s,y0,*gu,2.6,'slat',(.16,.085,.045));gate(s,y0,3.2,4.1,2.4,'slat',(.16,.085,.045));meter(s,y0,1.6,-.04,1.05);number(s,y0,.8,1.75,num,-.04)
    body(s,y0,.2,9.8,4.4,12.5,3.5,'plaster',wc,[(1.,3.4,.9,2.6),(4.9,5.9,.1,2.3)],d,win=br);body(s,y0,3.3,9.8,2.6,11,6.7,'plaster',c,[(4.6,8.6,4.1,5.9)],d,panes=4,win=br,z0=3.35)
    slabcover(s,y0,3.2,9.9,2.4,4.6,3.2,(.3,.3,.3),d)
    for a,b,q,e in((3.12,9.98,3.2,3.42),(3.12,9.98,6.55,6.78),(3.12,3.34,3.42,6.55),(9.76,9.98,3.42,6.55)):sol(s,y0,a,b,2.05,2.62,q,e);g.lbox(p(a,2.05,q),p(b,2.62,e),'plaster',(.13,.13,.135),f='xXyzZ',dens=d*.7)
    sol(s,y0,9.5,9.7,2.3,2.5,.1,3.2);g.lbox(p(9.5,2.3,.1),p(9.7,2.5,3.2),'plaster',(.13,.13,.135),f='xXyY',dens=d*.6);tank(p(6.8,8,0)[:2],6.8,.65,.9);aircon(s,y0,1.4,4.4,2.75)
    g.box(p(.3,.3,.1),p(2.3,1.1,.42),'plaster',(.13,.13,.135),f='xXyYZ')
    for i in range(3):shrub(p(.6+i*.65,.7,.4),R.uniform(.7,1.),6,12)
def h_geminada(s,y0,c,c2,gc,num=''):   # twin houses under one roof
    d=light_dens(y0);p=F(s,y0);lot(s,y0,[(.35,2.95),(7.05,9.65)]);yard(s,y0,d,'floor',(.7,.62,.55))
    for h,(co,m_) in enumerate(((c,1),(c2,-1))):
        U=(lambda a,b:(a,b)) if m_>0 else (lambda a,b:(10-b,10-a));a0,b0=U(0,5);G,D_=U(.35,2.95),U(3.45,4.3)
        wall(s,y0,a0,b0,0,.1,2.25,'plaster',co,[(*G,.1,2.25),(*D_,.1,2.25)],.15,d,cap=(.75,.72,.66));gate(s,y0,*G,2.15,'bars' if h else 'lambril',gc);gate(s,y0,*D_,2.15,'bars' if h else 'lambril',gc)
        w,q=U(.9,2.3),U(3.3,4.2);A=U(.15,5);wall(s,y0,A[0],A[1],4.4,.1,3.,'plaster',co,[(*w,1.05,2.25),(*q,.1,2.2)],.15,d,back=False);window(s,y0,*w,1.05,2.25,4.4,(.8,.8,.78),True);door(s,y0,*q,.1,2.2,4.4)
        number(s,y0,U(3.05,3.35)[0]+.15,1.6,num if not h else str(int(num)+4) if num.isdigit() else '')
    sol(s,y0,.15,9.85,4.4,12.4,.1,2.9)
    for u,nn,co in((.15,-Y,c),(9.85,Y,c2)):g.plane(p(u,4.4,.1),s*X,Z,8,2.9,nn,'plaster',co,dens=d*.6);g.poly([p(u,4.4,3.),p(u,12.4,3.),p(u,8.4,4.7)],'plaster',co,hint=nn)
    g.plane(p(.15,12.4,.1),Y,Z,9.7,2.9,s*X,'plaster',C['gelo'],dens=d*.2)
    wall(s,y0,4.93,5.07,.15,.1,1.9,'plaster',c,[],.15,d);g.lbox(p(4.93,.15,.1),p(5.07,4.4,2.1),'plaster',C['gelo'],dens=d*.5,f='xXyYZ');sol(s,y0,4.93,5.07,.15,4.4,.1,2.1)
    gable(s,y0,.2,9.8,3.6,12.6,2.95,1.8,tint=(.95,.85,.8),d=d);meter(s,y0,4.55,0,1.05);meter(s,y0,5.1,0,1.05);tank(p(5,11.6,0)[:2],3.3,.55,.8)
    g.ph.append(('potted_plant_02','*',p(4.55,3.9,.1),.3,1.));g.ph.append(('plastic_monobloc_chair_01','plastic_monobloc_chair_01',p(5.8,3.8,.1),1.5,1))
def h_chale(s,y0,c,c2,gc,num=''):   # gable facing the street, garden, wooden fence
    d=light_dens(y0);p=F(s,y0);wd=(.62,.6,.55);gu=(6.6,9.5);lot(s,y0,[gu,(4.4,5.3)]);yard(s,y0,d,'dirt',(.62,.72,.45))
    g.plane(p(4.4,.16,.115),Y,s*X,.95,3.3,Z,'floor',(.75,.6,.5),dens=d*.5,kind='top');g.plane(p(6.5,.16,.115),Y,s*X,3.1,5,Z,'cement',(.7,.68,.63),dens=d*.4,kind='top')
    for a,b in((0,4.4),(5.3,6.6)):wall(s,y0,a,b,0,.1,.62,'brick',(1,.86,.76),[],.16,d,cap=(.6,.58,.55));picket(s,y0,a+.02,b-.02,.66,.75,wd);sol(s,y0,a,b,0,.16,.6,1.38)
    gate(s,y0,*gu,1.6,'bars',gc);gate(s,y0,4.4,5.3,1.5,'bars',gc);wall(s,y0,9.5,10,0,.1,1.6,'plaster',c,[],.16,d);meter(s,y0,9.55,0,.95);number(s,y0,5.95,.42,num)
    body(s,y0,.7,9.3,4.7,12.8,3.,'plaster',c,[(1.6,3.3,1.,2.3),(4.4,5.3,.1,2.25),(6.6,8.3,1.,2.3)],d,slab=False,win=(.35,.2,.11));gable2(s,y0,.7,9.3,3.1,13.2,2.95,2.35,tint=(1,.9,.82),d=d);tri(s,y0,.7,9.3,4.7,3.,2.35,'plaster',c2);tri(s,y0,.7,9.3,12.8,3.,2.35,'plaster',c)
    g.box(p(4.5,4.62,3.5),p(5.5,4.68,4.3),'glass',(.02,.025,.03));[g.box(p(*a),p(*b),'wood',(.4,.24,.13)) for a,b in(((4.42,4.58,3.42),(5.58,4.68,3.5)),((4.42,4.58,4.3),(5.58,4.68,4.38)),((4.42,4.58,3.42),(4.5,4.68,4.38)),((5.5,4.58,3.42),(5.58,4.68,4.38)),((4.97,4.58,3.42),(5.03,4.67,4.38)))]
    for u in(.75,3.7,5.9,9.05):sol(s,y0,u,u+.2,3.3,3.5,.1,2.9);g.box(p(u,3.3,.1),p(u+.2,3.5,2.95),'wood',(.42,.27,.16),f='xXyY',seg=1)
    g.box(p(.4,3.3,2.8),p(9.6,3.45,2.97),'wood',(.42,.27,.16),seg=1.5)
    for i in range(5):shrub(p(R.uniform(.5,3.9),R.uniform(.5,2.6),.1),R.uniform(.5,1.),int(R.choice([6,7,1])),12)
    for i in range(26):tuft(p(R.uniform(.2,4.2),R.uniform(.3,4.3),.1),R.uniform(.1,.25),4)
    tree(p(2.1,1.7,.1),3.4,[2],1.1,.5,60,.07,size=1.);g.ph.append(('plastic_monobloc_chair_01','plastic_monobloc_chair_01',p(2.5,3.9,.1),1.2,1))
def h_azulejo(s,y0,c,c2,gc,num=''):   # seventies house: tiles, thin canopy, pierced blocks
    d=light_dens(y0);p=F(s,y0);gu=(5.6,9.3);az=((.42,.62,.78),(.55,.72,.55),(.8,.62,.45))[int(R.integers(3))];lot(s,y0,[gu,(4.2,5.1)]);yard(s,y0,d,'floor',(.62,.42,.34))
    for a,b in((0,4.2),(5.1,5.6),(9.3,10)):wall(s,y0,a,b,0,.1,.95 if b-a>1 else 2.2,'floor',az,[],.16,d,cap=(.75,.72,.66))
    n=12;sol(s,y0,0,4.2,0,.14,.9,1.9)
    for i in range(n):   # cobogo
        for j in range(3):
            u=.02+i*.347;z=1.+j*.3;k=(.72,.68,.6)
            for q in(((u,z),(u+.34,z+.04)),((u,z+.25),(u+.34,z+.29)),((u,z),(u+.04,z+.29)),((u+.3,z),(u+.34,z+.29))):g.box(p(q[0][0],.02,q[0][1]),p(q[1][0],.13,q[1][1]),'concrete',k,f='xXyYzZ')
    gate(s,y0,*gu,2.1,'bars',gc);gate(s,y0,4.2,5.1,2.1,'bars',gc);meter(s,y0,9.5,0,1.05);number(s,y0,5.35,1.6,num)
    body(s,y0,.3,9.7,4.2,12.8,3.6,'plaster',c,[(1.,3.6,1.1,2.35),(4.3,5.2,.1,2.25),(6.3,8.8,1.1,2.35)],d,panes=4)
    g.plane(p(.3,4.19,.1),Y,Z,9.4,.95,-s*X,'floor',az,[(4.,4.9,0,.95)],dens=d);slabcover(s,y0,0.,10,2.6,4.3,2.95,(.85,.83,.78),d)
    for u in(.35,9.45):g.tube([p(u,2.8,.1),p(u+.0,2.8,2.95)],.045,'metal',(.75,.75,.73),8);sol(s,y0,u-.05,u+.05,2.75,2.85,.1,2.9)
    tank(p(3,9,0)[:2],3.35,.7,.95);g.ph.append(('potted_plant_02','*',p(3.95,3.7,.1),1.3,1.1));shrub(p(1.,.8,.1),.8,6,14);shrub(p(2.4,.7,.1),.7,7,14)
def h_kitnet(s,y0,c,c2,gc,num=''):   # flats upstairs, outside stairs that can be climbed
    d=light_dens(y0);p=F(s,y0);KIND[(s,y0)]=1;lot(s,y0,[(.5,3.6)]);g.plane(p(0,0,.1),Y,s*X,10,1.4,Z,'cement',(.68,.66,.62),dens=d*.6,kind='top')
    sol(s,y0,0,10,1.25,13,.1,2.95);wall(s,y0,0,10,1.25,.1,2.95,'plaster',c2,[(.5,3.6,.1,2.6),(4.3,5.2,.1,2.25)],.15,d,back=False);gate(s,y0,.5,3.6,2.6,'lambril',gc,1.3);door(s,y0,4.3,5.2,.1,2.25,1.25,(.35,.36,.37))
    slabcover(s,y0,0,10,.95,13,2.95,(.72,.7,.66),d);ST['no']+=1
    wall(s,y0,0,10,2.45,3.11,6.1,'plaster',c,[(.8,1.7,3.11,5.2),(2.1,3.2,4.1,5.2),(4.1,5.,3.11,5.2),(5.4,6.5,4.1,5.2),(7.4,8.3,3.11,5.2),(8.6,9.5,4.1,5.2)],.15,d,back=False);ST['no']-=1
    for a in(.8,4.1,7.4):door(s,y0,a,a+.9,3.11,5.2,2.45,(.2,.3,.36) if a<4 else (.23,.12,.065))
    for a,b in((2.1,3.2),(5.4,6.5),(8.6,9.5)):window(s,y0,a,b,4.1,5.2,2.45,(.8,.8,.78),True)
    sol(s,y0,0,10,2.45,13,3.1,6.1)
    for u,nn in((0,-Y),(10,Y)):g.plane(p(u,1.25,.1),s*X,Z,11.75,2.85,nn,'plaster',c2,dens=d*.5);g.plane(p(u,2.45,3.11),s*X,Z,10.55,2.99,nn,'plaster',c,dens=d*.5)
    g.plane(p(0,13,.1),Y,Z,10,2.85,s*X,'plaster',c2,dens=d*.2);g.plane(p(0,13,3.11),Y,Z,10,2.99,s*X,'plaster',c,dens=d*.2);slabcover(s,y0,-.02,10.02,1.3,13.05,6.1,(.72,.7,.66),d);tank(p(5,8,0)[:2],6.26,.75,1.);tank(p(7,8,0)[:2],6.26,.75,1.)
    n=15;a0,a1=9.75,5.35
    for i in range(n):   # stairs along the front, going up to the left
        ua,ub=a0-(a0-a1)*i/n,a0-(a0-a1)*(i+1)/n;h=.1+(i+1)*.2;h=min(h,3.1);sol(s,y0,ub,ua,.06,.95,max(.1,h-.42),h);g.box(p(ub,.06,max(.1,h-.42)),p(ua,.95,h),'concrete',(.66,.64,.6))
        g.box(p(ua-.03,.08,h),p(ua,.11,h+.9),'metal',gc,f='xXyY')
    g.tube([p(a0,.09,1.2),p(a1,.09,4.),p(4.2,.09,4.)],.028,'metal',gc,6);sol(s,y0,4.2,a1,.06,.95,2.95,3.1);g.lbox(p(4.2,.06,2.95),p(a1,.95,3.1),'concrete',(.66,.64,.6),dens=d*.4,f='xXyYzZ')
    def rail(a,b,v):
        for u in np.arange(a,b+.01,.14):g.box(p(u-.007,v,3.1),p(u+.007,v+.014,4.),'metal',gc,f='xXyY')
        g.box(p(a,v-.015,3.97),p(b,v+.03,4.02),'metal',gc)
    rail(0,4.2,.98);rail(a1,10,.98);rail(4.2,a1,.08);sol(s,y0,0,4.2,.95,1.03,3.1,4.);sol(s,y0,a1,10,.95,1.03,3.1,4.);sol(s,y0,4.2,a1,.05,.1,3.1,4.)
    sol(s,y0,4.2,4.4,.3,.5,.1,2.95);g.lbox(p(4.2,.3,.1),p(4.4,.5,2.95),'plaster',c,f='xXyY',dens=d*.5);meter(s,y0,3.75,1.25,1.05);meter(s,y0,3.75,1.25,1.6);number(s,y0,5.5,1.7,num,1.25)
def h_pergola(s,y0,c,c2,gc,num=''):   # stone wall with planter, wooden gate and pergola
    d=light_dens(y0);p=F(s,y0);gu=(5.,9.7);w=(.2,.11,.06);lot(s,y0,[gu,(3.8,4.7)]);yard(s,y0,d,'floor',(.7,.62,.55))
    wall(s,y0,0,10,0,.1,2.5,'facade',(.95,.82,.7),[(*gu,.1,2.5),(3.8,4.7,.1,2.3)],.2,d,cap=(.8,.77,.7));gate(s,y0,*gu,2.45,'slat',w);gate(s,y0,3.8,4.7,2.3,'slat',w);meter(s,y0,3.1,0,1.05);number(s,y0,1.4,1.7,num)
    hedge(s,y0,.2,3.6,2.45,.75,[7,1,6],.1,n=50)
    for u in(4.9,9.7):
        for v in(.6,3.8):sol(s,y0,u,u+.16,v,v+.16,.1,2.9);g.box(p(u,v,.1),p(u+.16,v+.16,2.9),'wood',(.42,.27,.16),f='xXyY',seg=1)
        g.box(p(u+.02,.4,2.9),p(u+.14,4.3,3.08),'wood',(.42,.27,.16),seg=1.5)
    for v in np.arange(.55,4.2,.42):g.box(p(4.7,v,3.08),p(9.98,v+.07,3.22),'wood',(.45,.29,.17),seg=2)
    sol(s,y0,4.7,9.98,.5,4.2,3.0,3.22);body(s,y0,.3,9.7,4.3,12.8,3.9,'plaster',c,[(1.1,3.1,1.,2.4),(3.8,4.7,.1,2.25),(6.2,8.8,1.,2.4)],d,panes=3,win=(.1,.06,.04));body(s,y0,.28,3.6,4.1,9,5.2,'plaster',c2,[],d);tank(p(7,9,0)[:2],3.65,.7,.95)
    for i in range(3):shrub(p(.7+i*.8,1.,.1),R.uniform(.8,1.2),6,12)
