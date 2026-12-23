# ================= REAL FACADES (from the photos): block 25, corner lot and barber shop =================
R.bit_generator.state=np.random.default_rng(31).bit_generator.state
QX,QS=313.12,-59.3;MURO=srgb('#5f6c7b');CHAPA=srgb('#79858f');RI=.6   # street centres next to the block
UVR=lambda x0,y0,x1,y1:(x0/1024,1-y1/1024,x1/1024,1-y0/1024)
def foto(P,uv,hint):x0,y0,x1,y1=uv;g.poly(P,'ramos',(1,1,1),uv=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],hint=hint)
def mur(a,b,z0,z1,th,co,ci,d=.6,run=0.,mat='plaster',cap=None,ends=False,inn=True):   # wall between two points; outside is to the right of a->b
    a,b=V(*a,0),V(*b,0);L_=np.linalg.norm(b-a);e=(b-a)/L_;n=np.cross(e,Z);t=TILE[mat]
    for o,nn,c,dd in((a,n,co,d),(a-n*th,-n,ci,d*.4))[:2 if inn else 1]:
        g.plane(o+Z*z0,e,Z,L_,z1-z0,nn,mat,c,dens=dd);m_,ti,k,P,uv,P2,n_=g.lm[-1];g.lm[-1]=(m_,ti,k,P,[((run+x)/t,y/t) for x,y in P2],P2,n_)
    if ends:
        for o,nn in((a,-e),(b,e)):g.plane(o+Z*z0,-n,Z,th,z1-z0,nn,mat,co,dens=d*.6)
    if cap is not None:
        o1,o2=n*.035,-n*(th+.035);zc=z1+.05
        for P,h in(([a+o1+Z*zc,b+o1+Z*zc,b+o2+Z*zc,a+o2+Z*zc],Z),([a+o1+Z*z1,b+o1+Z*z1,b+o1+Z*zc,a+o1+Z*zc],n),([a+o2+Z*z1,b+o2+Z*z1,b+o2+Z*zc,a+o2+Z*zc],-n),([a+o1+Z*z1,b+o1+Z*z1,b+Z*z1,a+Z*z1],-Z)):g.poly(P,'concrete',cap,hint=h)
    k=1 if min(abs(e[0]),abs(e[1]))<.02 else max(1,int(math.ceil(L_/.2)))
    for i in range(k):
        q=np.array([a+e*L_*i/k,a+e*L_*(i+1)/k,a+e*L_*i/k-n*th,a+e*L_*(i+1)/k-n*th]);SOL.append([q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),z0,z1+(.05 if cap is not None else 0)])
def chapa(s,y0,a,b,z0,h,col,v=.04,st=.115):   # corrugated sheet gate
    p=F(s,y0);sol(s,y0,a,b,v-.02,v+.1,z0,h);n=int((b-a-.1)/st);w=(b-a-.1)/n;zs=[z0+.05,z0+(h-z0)/2,h-.05]
    for i in range(n):
        u=a+.05+i*w;pr=[(u,.03),(u+w*.18,0),(u+w*.5,0),(u+w*.68,.03),(u+w,.03)]
        for (q0,r0),(q1,r1) in zip(pr,pr[1:]):
            for c,e in zip(zs,zs[1:]):g.poly([p(q0,v+r0,c),p(q1,v+r1,c),p(q1,v+r1,e),p(q0,v+r0,e)],'metal',tuple(x*(1.04 if i%2 else .97) for x in col),hint=-s*X)
    g.box(p(a,v+.05,z0),p(b,v+.06,h),'metal',tuple(c*.7 for c in col),f='X' if s>0 else 'x',seg=1.2)
    for q in((a,a+.06,z0,h),(b-.06,b,z0,h),(a,b,z0,z0+.06),(a,b,h-.06,h)):g.box(p(q[0],v-.015,q[2]),p(q[1],v+.05,q[3]),'metal',tuple(c*.85 for c in col),seg=1.)
def telha(s,y0,u0,u1,v0,v1,z0,z1,col):   # corrugated roofing, falls from the back to the street
    p=F(s,y0);st=.177;n=int((u1-u0)/st);k=4;f=lambda t:.026*math.cos(2*math.pi*t)
    for i in range(n*k):
        a,b=u0+i*st/k,u0+(i+1)*st/k;h0,h1=f(i/k),f((i+1)/k);P=[p(a,v0,z0+h0),p(b,v0,z0+h1),p(b,v1,z1+h1),p(a,v1,z1+h0)];N=[nz(V(0,-(1 if 1 else 0)*(-.026*2*math.pi/st*math.sin(2*math.pi*x)),1)) for x in(i/k,(i+1)/k)];g.poly(P,'flat',col,[N[0],N[1],N[1],N[0]],hint=Z)
        g.poly(P,'flat',tuple(c*.6 for c in col),hint=-Z);g.poly([P[0],P[1],P[1]-Z*.012,P[0]-Z*.012],'flat',tuple(c*.7 for c in col),hint=-s*X)
    sol(s,y0,u0,u1,v0,v1,min(z0,z1)-.05,max(z0,z1)+.03)
def caixa(s,y0,u0,u1,v0,v1,z0,z1,mat,tint,d,f='fblr',cap=None):   # plain volume
    p=F(s,y0);a=p(u0,v0,z0);W_,D_,H_=u1-u0,v1-v0,z1-z0;sol(s,y0,u0,u1,v0,v1,z0,z1)
    if 'f' in f:g.plane(a,Y,Z,W_,H_,-s*X,mat,tint,dens=d)
    if 'b' in f:g.plane(p(u0,v1,z0),Y,Z,W_,H_,s*X,mat,tint,dens=d*.4)
    if 'l' in f:g.plane(a,s*X,Z,D_,H_,-Y,mat,tint,dens=d*.8)
    if 'r' in f:g.plane(p(u1,v0,z0),s*X,Z,D_,H_,Y,mat,tint,dens=d*.8)
    if 't' in f:g.plane(p(u0,v0,z1),Y,s*X,W_,D_,Z,'cement',(.55,.53,.5),dens=d*.3,kind='top')
    if 'u' in f:g.plane(a,Y,s*X,W_,D_,-Z,mat,cap or tint,dens=d*.5,kind='under')
# ---------------- barber shop (the lot faces east)
s,y0=-1,-10.;p=F(s,y0);d=1.;bg_=srgb('#b3a392');PT=(1.8,2.8,.1,2.28);GT=(6.5,9.55,.1,2.36)
ST['open']=1;wall(s,y0,0,10,0,.1,2.6,'plaster',MURO,[PT,GT],.16,d,cap=(.62,.63,.64));ST['open']=0
chapa(s,y0,GT[0],GT[1],.06,2.34,CHAPA);ramp(s,y0,6.6,9.5)
for a,b in((GT[0]-.035,GT[0]),(GT[1],GT[1]+.035)):g.box(p(a,-.012,.1),p(b,.05,2.38),'metal',(.2,.23,.26),seg=1)
g.box(p(GT[0],.0,2.33),p(GT[1],.12,2.37),'metal',(.16,.18,.2),seg=1)
# sign, barber stripes, numbers, meter niche, letter box
g.box(p(2.93,-.045,1.3),p(4.89,-.002,2.3),'flat',(.03,.028,.026));foto([p(2.93,-.047,1.3),p(4.89,-.047,1.3),p(4.89,-.047,2.3),p(2.93,-.047,2.3)],UVR(1,1,1023,511),-s*X)
g.box(p(1.62,-.05,1.42),p(1.76,-.002,2.27),'metal',(.7,.7,.7));foto([p(1.625,-.052,1.425),p(1.755,-.052,1.425),p(1.755,-.052,2.265),p(1.625,-.052,2.265)],UVR(2,514,62,1022),-s*X)
g.ph.append(('#txt','79',p(6.28,-.012,2.02),s,.17,(.62,.62,.6)))
g.box(p(.32,-.006,1.12),p(.6,-.002,1.62),'flat',(.02,.02,.022));g.box(p(.36,-.03,1.14),p(.58,-.004,1.58),'metal',(.5,.5,.48));g.box(p(.4,-.034,1.38),p(.54,-.03,1.52),'glass',(.05,.06,.06));g.box(p(.3,-.04,1.62),p(.62,0,1.65),'cement',(.4,.42,.44))
g.box(p(1.38,-.012,.88),p(1.6,-.002,1.0),'metal',(.09,.1,.11));[g.box(p(1.4+k*.045,-.016,.9),p(1.425+k*.045,-.012,.98),'flat',(.3,.31,.32)) for k in range(4)]
# passage: steps, low wall with the pot, lattice gate
cz=(.66,.62,.55);ps=(.7,.64,.55)
for v0,v1,z in((.16,.75,.18),(.75,1.15,.34),(1.15,2.62,.5)):
    sol(s,y0,1.3,2.98,v0,v1,.1,z);g.plane(p(1.3,v0,z),Y,s*X,1.68,v1-v0,Z,'cement',cz,dens=1.,kind='top');g.plane(p(1.3,v0,.1 if v0<.2 else z-.17),Y,Z,1.68,.17 if v0>.2 else z-.1,-s*X,'cement',cz,dens=.8)
wallv(s,y0,.16,2.6,1.2,.1,2.6,'plaster',ps,d=.6);wallv(s,y0,.16,2.6,2.98,.1,2.6,'plaster',ps,d=.6)
g.lbox(p(1.32,.32,.1),p(1.72,2.3,.72),'cement',(.6,.56,.5),dens=.8);sol(s,y0,1.32,1.72,.32,2.3,.1,.72)
g.lathe(p(1.55,.62,.72),Z,[(0,0),(.12,0),(.15,.2),(.175,.42),(.19,.45),(.16,.45),(.14,.4)],'gloss',(.62,.62,.6),16);g.lathe(p(1.55,.62,1.1),Z,[(.15,0),(0,.02)],'dirt',(.6,.5,.4),12)
for i in range(9):tuft(p(1.55+R.uniform(-.05,.05),.62+R.uniform(-.05,.05),1.12),R.uniform(.45,.75),4)
sol(s,y0,1.32,2.98,2.6,2.68,.1,2.5);LB=(.74,.73,.7)
for i in range(16):u=1.32+i*1.64/15;w=.022 if i in(0,7,15) else .011;g.box(p(u-w,2.6,.5),p(u+w,2.635,2.5),'gloss',LB,seg=1.)
for k in range(17):z=.82+k*.105;g.box(p(1.32,2.603,z-.011),p(2.96,2.632,z+.011),'gloss',LB,seg=.9)
g.box(p(1.32,2.606,.5),p(2.96,2.63,.8),'gloss',LB,seg=.8);g.box(p(2.5,2.585,1.95),p(2.92,2.598,2.16),'flat',(.3,.2,.1));foto([p(2.5,2.583,1.95),p(2.92,2.583,1.95),p(2.92,2.583,2.16),p(2.5,2.583,2.16)],UVR(82,514,334,638),-s*X)
# shed behind the wall, its warm inside seen through the lattice
g.plane(p(1.0,3.9,.1),Y,Z,3.9,2.8,-s*X,'plaster',srgb('#b98a63'),dens=.6);g.plane(p(1.,2.7,.52),Y,s*X,3.9,1.2,Z,'floor',(.9,.8,.7),dens=.5,kind='top')
g.box(p(1.5,3.86,1.3),p(2.7,3.89,2.1),'glass',(.05,.055,.06));g.box(p(1.45,3.87,1.25),p(2.75,3.895,2.15),'wood',(.3,.18,.1))
caixa(s,y0,.9,4.95,3.9,8.2,.1,3.1,'plaster',tuple(c*.8 for c in MURO),.6,'lbr');wallv(s,y0,2.6,3.9,.9,.1,3.1,'plaster',MURO,d=.5);wallv(s,y0,2.6,3.9,4.83,.1,3.1,'plaster',MURO,d=.5)
wall(s,y0,.9,4.95,2.6,2.5,3.15,'plaster',tuple(c*.85 for c in MURO),[],.12,.8);wall(s,y0,2.98,4.95,2.6,.1,2.5,'plaster',ps,[],.12,.6)
telha(s,y0,.75,5.1,2.3,8.4,3.24,3.55,(.36,.35,.33));q=p(2.2,3.25,2.6);g.lathe(q,-Z,[(.02,0),(.055,.05),(.05,.1),(0,.13)],'flat',(1,.93,.75),12);LAMPS.append([float(q[0])+QX,float(q[1]),2.35,34])
# house at the back, taller part on the right, tiled roof in the middle
caixa(s,y0,.2,3.7,9,17,.1,4.3,'plaster',bg_,.6,'fblrt');g.lbox(p(.12,8.9,4.3),p(3.78,17.1,4.38),'concrete',(.45,.42,.4),dens=.4,f='xXyYZz')
body(s,y0,6.7,9.84,5.6,17,4.9,'plaster',tuple(c*1.04 for c in bg_),[(7.3,8.6,1.1,2.2)],.7,cap=(.4,.39,.38),win=(.1,.1,.1));tank(p(8.6,12,0)[:2],4.9,.6,.85,(.3,.32,.33))
caixa(s,y0,3.7,6.7,10,16.4,.1,3.05,'plaster',srgb('#a9a49c'),.5,'fb');window(s,y0,4.5,5.9,1.1,2.2,9.98,(.7,.7,.7));gable(s,y0,4.05,6.35,9.6,16.6,3.05,1.05,.3,(1,.95,.9),.6,'plaster',srgb('#a9a49c'))
# party walls and back wall
for u in(.0,9.86):wallv(s,y0,.16,19.6,u,.1,2.35,'cement',(.78,.77,.75),d=.5)
wall(s,y0,0,10,19.5,.1,2.35,'cement',(.78,.77,.75),[],.16,.4)
# pavement: small orange tree, bush with white flowers, rubbish basket
q=p(4.78,-.95,.15);tree(q,1.95,[1,1,0],.4,.0,24,.025,(.03,.04),.6,.5);COL['c'].append([q[0],q[1],.09]);g.tube([q+Y*.16,q+Y*.1+Z*1.35],.012,'wood',(.6,.45,.3),5)
for i in range(11):
    a=R.uniform(0,6.28);c=q+V(math.cos(a)*R.uniform(.2,.42),math.sin(a)*R.uniform(.2,.42),R.uniform(1.25,1.75));g.lathe(c,Z,[(0,-.042),(.03,-.03),(.042,0),(.03,.03),(0,.042)],'gloss',(.85,.33,.03),8)
q=p(4.6,-1.85,.15);g.lathe(q,Z,[(.1,.02),(.26,.14),(.33,.4),(.2,.6),(0,.64)],'flat',(.012,.022,.006),12);COL['c'].append([q[0],q[1],.6])
for i in range(170):
    a=i*2.399;t=math.acos(1-1.12*(i+.5)/170);o=V(math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t));c=q+o*V(.42,.48,.5)+Z*.16;g.card(c,nz(o+Z*.35),nz(np.cross(o,V(*R.normal(0,1,3)))),.27,.27,[0,1,0][i%3],nz(o+Z*.25),tuple(np.array((1,1,1))*R.uniform(.75,1.15)),.1,bool(i%2))
for i in range(54):   # leaves down to the ground
    a=i*2.399;o=V(math.cos(a),math.sin(a),0);g.card(q+o*V(.3,.34,0)*(.7+.3*(i%3)/2)+Z*(.0+.09*(i%4)),nz(o+Z*(.12+.22*(i%3))),V(-o[1],o[0],.0),.3,.34,i%2,nz(o+Z*.3),tuple(np.array((1,1,1))*R.uniform(.7,1.1)),.1,bool(i%2))
for i in range(480):   # flower heads
    a=R.uniform(0,6.28);t=math.acos(R.uniform(.03,1));o=V(math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t));c=q+o*V(.6,.66,.68)*R.uniform(.88,1.04)+Z*.17;e=nz(np.cross(o,V(*R.normal(0,1,3))));f_=np.cross(o,e);r=R.uniform(.01,.017);g.poly([c+o*.012+(e*math.cos(w)+f_*math.sin(w))*r for w in(0,1.25,2.5,3.77,5.02)],'flat',(.86,.86,.82),hint=o)
n=len(g.vl);bin_(s,y0+.35)
for i in range(n,len(g.vl)):m_,t,P,uv,N=g.vl[i];g.vl[i]=(m_,(.62,.62,.6),[V((q_[0]+4.15)*1.35-4.6,(q_[1]-y0-.35)*1.35+y0+.35,q_[2]) for q_ in P],uv,N)
g.box(V(-4.67,y0+.28,.1),V(-4.53,y0+.42,.5),'concrete',(.7,.68,.64));COL['c'].append([-4.6,y0+.35,.36])
for i in range(12):tuft(p(R.choice([R.uniform(0,1.7),R.uniform(3,6.4)]),-.04,.145),R.uniform(.06,.15),5 if i%2 else 4)
# ---------------- corner lot: the house looks to the south street, so it is made in a turned frame
g0_,SOL0=g,SOL;g,SOL=Geo(),[];y0=0.;p=F(s,y0);cr_,wh_,gr_=srgb('#cfc8b4'),srgb('#e2ded6'),srgb('#535f6e')
U0,U1,V0,V1=.5,11.6,11.,18.
Hs=[(1.9,2.85,3.18,5.35),(4.3,5.5,3.18,5.35),(6.75,7.25,4.75,5.2),(8.75,10.3,3.18,5.35)];Hg=[(2.2,4.6,.1,2.4),(6.2,7.1,.1,2.3),(8.4,10.4,1.1,2.4)]
ST['no']+=1;wall(s,y0,U0,U1,V0,.1,3.1,'plaster',cr_,Hg,.15,.9,back=False);wall(s,y0,U0,U1,V0,3.1,6.,'plaster',cr_,Hs,.15,.9,back=False);ST['no']-=1
for h in Hg:window(s,y0,*h,V0,(.1,.11,.12),panes=3 if h[1]-h[0]>1.5 else 1)
dk=(.055,.06,.068)
for i,(a,b,c,e) in enumerate(Hs):
    if i==2:window(s,y0,a,b,c,e,V0,dk,panes=1);continue
    m=(a+b)/2;g.box(p(a,V0+.1,c),p(b,V0+.13,e),'glass',(.05,.055,.065),f='xXyY')
    for q in((a,a+.05,c,e),(b-.05,b,c,e),(a,b,e-.05,e),(m-.03,m+.03,c,e)):g.box(p(q[0],V0+.06,q[2]),p(q[1],V0+.12,q[3]),'metal',dk)
    if i<2:   # one leaf open with a white grille, the other a dark shutter
        g.box(p(a+.05,V0+.095,c),p(m,V0+.1,e-.05),'flat',(.5,.5,.52),f='xX');[g.box(p(a+.05,V0+.08,c+.3*k),p(m,V0+.095,c+.3*k+.025),'metal',(.75,.75,.75)) for k in range(1,7)]
    n=16
    for h0,h1 in((m+.03,b-.05),)+(((a+.05,m-.03),) if i==3 else ()):
        for k in range(n):z=c+.05+k*(e-c-.12)/n;g.box(p(h0,V0+.055+.0,z),p(h1,V0+.075,z+.1),'metal',dk,f='xXZz')
sol(s,y0,U0,U1,V0,V1,.1,6.62)
sm=lambda z0,z1,a,b,o,ax,nn,c,dd:g.plane(o,ax,Z,b-a,z1-z0,nn,'plaster',c,dens=dd)
g.plane(p(U0,V0,.1),s*X,Z,V1-V0,5.9,-Y,'plaster',cr_,dens=.5);hw=(5.2,5.65,4.55,5.05)
g.plane(p(U1,V0,.1),s*X,Z,V1-V0,5.9,Y,'plaster',wh_,[(hw[0],hw[1],hw[2]-.1,hw[3]-.1),(1.6,2.7,1.1,2.2)],.8);g.plane(p(U0,V1,.1),Y,Z,U1-U0,5.9,s*X,'plaster',cr_,dens=.35)
for a,b,c,e in(hw,(1.6,2.7,1.2,2.3)):g.box(p(U1-.1,V0+a,c),p(U1-.08,V0+b,e),'glass',(.03,.035,.04));[g.box(p(U1-.1,V0+q[0],q[2]),p(U1+.02,V0+q[1],q[3]),'metal',dk) for q in((a,a+.05,c,e),(b-.05,b,c,e),(a,b,c,c+.05),(a,b,e-.05,e))]
# blind pier on the left, balcony, roof band that covers it
caixa(s,y0,U0,1.65,V0-1.05,V0,.1,6.,'plaster',tuple(c*.93 for c in cr_),.9,'flr')
sol(s,y0,1.65,U1,V0-1.05,V0,2.98,3.18);g.lbox(p(1.65,V0-1.05,2.98),p(U1,V0,3.18),'plaster',gr_,dens=.9,f='xXyYZz',top='floor',toptint=(.75,.7,.62))
rl=(.03,.032,.036);sol(s,y0,1.65,U1,V0-1.04,V0-.96,3.18,4.2);sol(s,y0,U1-.08,U1,V0-1.,V0,3.18,4.2)
for u in np.arange(1.7,U1,1.1):g.box(p(u-.018,V0-1.02,3.18),p(u+.018,V0-.984,4.2),'metal',rl)
g.box(p(U1-.036,V0-1.02,3.18),p(U1,V0-.984,4.2),'metal',rl);g.box(p(U1-.036,V0-.05,3.18),p(U1,V0,4.2),'metal',rl)
for k in range(7):
    z=3.3+k*.145;t=.02 if k==6 else .008;g.box(p(1.65,V0-1.01,z-t),p(U1,V0-.99,z+t),'metal',rl,seg=1.6);g.box(p(U1-.028,V0-1.,z-t),p(U1-.008,V0,z+t),'metal',rl)
B0,B1,D0,D1=U0-.12,U1+.75,V0-1.55,V1+.3
g.plane(p(B0,D0,6.),Y,s*X,B1-B0,D1-D0,-Z,'plaster',(.82,.8,.76),dens=.7,kind='under');g.plane(p(B0,D0,6.65),Y,s*X,B1-B0,D1-D0,Z,'cement',(.5,.49,.47),dens=.35,kind='top')
for o,ax,w,nn,dd in((p(B0,D0,6.),Y,B1-B0,-s*X,1.),(p(B0,D1,6.),Y,B1-B0,s*X,.4),(p(B0,D0,6.),s*X,D1-D0,-Y,.8),(p(B1,D0,6.),s*X,D1-D0,Y,.9)):g.plane(o,ax,Z,w,.95,nn,'plaster',gr_,dens=dd)
for o,ax,w,nn in((p(B0,D0+.15,6.65),Y,B1-B0,s*X),(p(B0,D1-.15,6.65),Y,B1-B0,-s*X),(p(B0+.15,D0,6.65),s*X,D1-D0,Y),(p(B1-.15,D0,6.65),s*X,D1-D0,-Y)):g.plane(o,ax,Z,w,.3,nn,'plaster',gr_,dens=.3)
sol(s,y0,B0,B1,D0,D1,6.,6.65)
for a,b,c,e in((B0,B1,D0,D0+.15),(B0,B1,D1-.15,D1),(B0,B0+.15,D0,D1),(B1-.15,B1,D0,D1)):sol(s,y0,a,b,c,e,6.4,7.);g.lbox(p(a-.02,c-.02,6.95),p(b+.02,e+.02,7.),'concrete',(.5,.52,.55),dens=.5,f='xXyYZ')
caixa(s,y0,9.1,11.4,13.4,16.2,6.65,8.05,'plaster',srgb('#b9ab9b'),.7,'fblr');g.lbox(p(9.02,13.32,8.05),p(11.48,16.28,8.13),'concrete',(.6,.56,.52),dens=.4,f='xXyYZz')
caixa(s,y0,1.2,1.65,11.6,12.05,6.65,7.5,'plaster',srgb('#b09a86'),.6,'fblrt');g.box(p(1.12,11.52,7.5),p(1.73,12.13,7.57),'concrete',(.6,.56,.52))
# gate of the corner lot
chapa(s,y0,.55,2.6,.06,2.42,srgb('#46505c'),st=.13);ramp(s,y0,.65,2.5);[g.box(p(a,-.012,.1),p(a+.04,.05,2.46),'metal',(.09,.1,.12),seg=1) for a in(.51,2.6)];g.box(p(.51,-.012,2.42),p(2.64,.06,2.47),'metal',(.09,.1,.12),seg=1)
g.box(p(.18,-.02,1.2),p(.36,-.002,1.55),'metal',(.5,.52,.54))
GC,SC=g,SOL;g,SOL=g0_,SOL0;M9=np.array([[0,1.],[-1,0]]);T9=V(292.82-QX,QS)
def vira(q):q=np.array(q,float);o=q.copy();o[:2]=M9@q[:2];return o
def leva(q):o=vira(q);o[:2]+=T9;return o
k0=len(g.isl)
for q in GC.isl:g.isl.append({**q,'o':leva(q['o']),'a':vira(q['a']),'b':vira(q['b']),'n':vira(q['n'])})
for m_,t,k,P,uv,P2,n in GC.lm:g.lm.append((m_,t,k+k0,[leva(q) for q in P],uv,P2,vira(n)))
for m_,t,P,uv,N in GC.vl:g.vl.append((m_,t,[leva(q) for q in P],uv,[vira(n) for n in N]))
for q in SC:SOL.append(wsol(q,M9,T9))
# the grey wall that follows the corner
_q=__import__('pickle').load(open(S+'/out/mapa.pkl','rb'))['B'][25]['lots'][36];co=np.array(_q.exterior.coords)[:-1]-[QX,0]
i0=int(np.argmin(np.abs(co-[292.82-QX,-53]).sum(1)));co=np.roll(co,-i0,0);co=co if co[1][0]>co[0][0]+.01 else np.roll(co[::-1],1,0);i1=[i for i,q in enumerate(co) if abs(q[0]-(306.82-QX))<.02 and abs(q[1]+30)<.02][0];PQ=[co[0]]
for a,b in zip(co[:i1],co[1:i1+1]):
    for yk in(-50,-40):
        if (a[1]-yk)*(b[1]-yk)<-1e-9 and abs(b[1]-a[1])>3:PQ.append(a+(b-a)*(yk-a[1])/(b[1]-a[1]))
    PQ.append(b)
HM=2.9;x0=292.82-QX;run=0.;ru=(.95,.96,.97)
mur((x0,-53),(x0+.51,-53),.1,HM,.16,MURO,MURO,1.,0,cap=ru,ends=True);mur((x0+.51,-53),(x0+2.64,-53),2.46,HM,.16,MURO,MURO,1.,.51,cap=ru);PQ[0]=np.array([x0+2.64,-53.]);run=2.64
for i,(a,b) in enumerate(zip(PQ,PQ[1:])):mur(a,b,.1,HM,.16,MURO,tuple(c*1.1 for c in MURO),1. if np.linalg.norm(b-a)<6 or i==0 else .85,run,cap=ru,ends=i==0);run+=np.linalg.norm(b-a)
mur((306.82-QX,-30),(x0,-30),.1,2.6,.15,(.7,.69,.67),(.7,.69,.67),.5,0,'cement');
for a,b in((-30,-40),(-40,-50),(-50,-53)):mur((x0,a),(x0,b),.1,2.6,.15,(.7,.69,.67),(.7,.69,.67),.5,-a,'cement')
# corner pavement: stop sign seen from behind, plants, wire to the house
q=V(-4.25,-45.2,.1);g.tube([q,q+Z*2.95],.03,'metal',(.55,.56,.57),6,True);COL['c'].append([q[0],q[1],.07]);c=q+Z*2.62;oc=[(.34*math.cos(math.pi/8+i*math.pi/4),.34*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
for i in range(1,7):
    T_=[oc[0],oc[i],oc[i+1]];g.poly([c+V(-a,.036,b) for a,b in T_],'ramos',(1,1,1),uv=[((476+a/.34*126)/1024,1-(640-b/.34*126)/1024) for a,b in T_],hint=Y);g.poly([c+V(-a,.03,b) for a,b in T_],'metal',(.2,.21,.22),hint=-Y)
g.box(c+V(-.05,.0,-.1),c+V(.05,.03,.1),'metal',(.3,.3,.3))
for x,y,h in((302.6-QX,-54.7,.42),(296.2-QX,-54.75,.34),(-4.35,-41.2,.36)):shrub(V(x,y,.15),h,1,9);[tuft(V(x+R.uniform(-.2,.2),y+R.uniform(-.2,.2),.15),R.uniform(.1,.2),4) for _ in range(5)]
for i in range(26):
    a,b=PQ[int(R.integers(len(PQ)-1))],None;k=int(R.integers(1,len(PQ)-1));a,b=PQ[k],PQ[k+1];e=nz(b-a);t=R.uniform(0,1);tuft(V(*(a+(b-a)*t+np.array([e[1],-e[0]])*.05),.145),R.uniform(.06,.17),5 if i%3 else 4)
g.tube(sag(V(-4.05,-37,7.1),V(306.5-1.4-QX,-34.7,6.3),.25,8),.01,'flat',bl,3)
# PARE and the stop line, painted for who comes down the east street
wp=(.62,.62,.6);zp=.013;LE=dict(P=((0,0,.22,1),(.22,.86,1,1),(.22,.43,1,.57),(.78,.57,1,.86)),A=((0,0,.22,.86),(.78,0,1,.86),(.12,.86,.88,1),(.22,.38,.78,.52)),R=((0,0,.22,1),(.22,.86,1,1),(.22,.43,1,.57),(.78,.57,1,.86)),E=((0,0,.22,1),(.22,.86,1,1),(.22,.43,.85,.57),(.22,0,1,.14)))
tinta=lambda P:g.poly([V(x,y,zp) for x,y in P],'flat',tuple(c*R.uniform(.88,1.04) for c in wp),hint=Z)
for i,l in enumerate('PARE'):
    f=lambda u,v:(-.42-i*.72-u*.55,-43.6-v*1.9)
    for a,c_,b,e in LE[l]:tinta([f(a,c_),f(b,c_),f(b,e),f(a,e)])
    if l=='R':tinta([f(.42,.43),f(.68,.43),f(1.,0),f(.74,0)])
for i in range(8):a=-.12-i*.44;tinta([(a,-47.6),(a-.43,-47.6),(a-.43,-47.2),(a,-47.2)])
for y in np.arange(-41.5,-12,1.5):tinta([(.05,y),(-.05,y),(-.05,y-1.5+.0),(.05,y-1.5)]) if y>-46 and int((y+60)/1.5)%3==0 else None
car(-2.55,-33.2,math.pi,(.012,.022,.07))
done('Q',[[1,0],[0,1]],(QX,0),(-60,10),10,(-27,10.01,-62,6.01))
