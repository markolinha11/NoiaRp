import cv2,numpy as np,sys
S=sys.argv[1];R=np.random.default_rng(4)
im=cv2.imread(S+'/dl/mod/periwinkle_plant/textures/periwinkle_plant_diff_1k.jpg')
m=(im.max(2)>26).astype('uint8');m[:,:110]=0
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m)
green,yel,pink=[],[],[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a<2500 or a/(w*h)<.3: continue
    msk=(lab==i);c=im[msk].mean(0);cut=np.dstack([im,msk*255]).astype('uint8')[y:y+h,x:x+w]
    ys,xs=np.nonzero(cut[...,3]);cov=np.cov(np.stack([xs,ys]));ev,evec=np.linalg.eigh(cov)
    if c[0]>c[1]: pink.append(cut);continue
    if ev[1]/ev[0]>14: continue
    d=evec[:,1];ang=np.degrees(np.arctan2(d[1],d[0]))
    H=int(np.hypot(w,h))+4;M=cv2.getRotationMatrix2D((w/2,h/2),ang+90,1);M[:,2]+=[H/2-w/2,H/2-h/2]
    r=cv2.warpAffine(cut,M,(H,H));yy,xx=np.nonzero(r[...,3]>128);r=r[yy.min():yy.max()+1,xx.min():xx.max()+1]
    (yel if c[2]>c[1]*1.0 else green).append(r)
print(len(green),len(yel),len(pink))
N=1024
def paste(dst,spr,x,y,ang,L,Wf=1,tint=(1,1,1),shade=1,pivot=1.):
    h,w=spr.shape[:2];s=L/h;c,sn=np.cos(ang),np.sin(ang)
    A=np.array([[c*s*Wf,-sn*s],[sn*s*Wf,c*s]],float);t=np.array([x,y])-A@np.array([w/2,h*pivot]);M=np.hstack([A,t[:,None]])
    q=int(L*1.6)+6;x0,y0=max(0,int(x)-q),max(0,int(y)-q);x1,y1=min(N,int(x)+q),min(N,int(y)+q)
    if x1<=x0 or y1<=y0:return
    M[:,2]-=[x0,y0];dst=dst[y0:y1,x0:x1]
    r=cv2.warpAffine(spr,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA).astype(np.float32)
    a=(r[...,3:]/255);col=np.clip(r[...,:3]*np.array(tint)*shade,0,255)
    dst[...,:3]=dst[...,:3]*(1-a)+col*a;dst[...,3:]=np.maximum(dst[...,3:],a*255)
def line(dst,p,q,w,c):
    cc=dst;cv2.line(cc,tuple(map(int,p)),tuple(map(int,q)),(*[float(v) for v in c],255.),w,cv2.LINE_AA)
def branch(nt,L,Wf,tint,spread=1.,droop=0,flowers=None,dens=9,col=(45,65,85)):
    c=np.zeros((N,N,4),np.float32);tw=[((512,1010),(512+R.integers(-60,60),150))]
    for i in range(nt):
        t=R.uniform(.1,.85);sd=1 if i%2 else -1;p=np.array(tw[0][0])*(1-t)+np.array(tw[0][1])*t
        l=R.uniform(260,430)*(1-.35*t)*spread;a=R.uniform(.5,1.1)*sd;tw.append((tuple(p),(p[0]+np.sin(a)*l,p[1]-np.cos(a)*l+droop)))
    for p,q in tw: line(c,p,q,7,col)
    items=[]
    for p,q in tw:
        p,q=np.array(p,float),np.array(q,float);base=np.arctan2(q[0]-p[0],p[1]-q[1]);k=int(np.hypot(*(q-p))/330*dens)+2
        for j in range(k):
            t=(j+.6)/k
            for sd in(-1,1): items.append((p+(q-p)*t,base+sd*R.uniform(.45,1.2)))
        items.append((q,base))
    R.shuffle(items)if 0 else None
    for i in R.permutation(len(items)):
        p,a=items[i];s=green[R.integers(len(green))];sh=.55+.6*(i%7)/6*R.uniform(.7,1.2)
        paste(c,s,p[0],p[1],a,L*R.uniform(.7,1.15),Wf,tint,sh)
    if flowers: flowers(c,tw)
    return c
def yellowfl(c,tw):
    for p,q in tw:
        for _ in range(22):
            x,y=np.array(q)+R.normal(0,42,2);paste(c,pink_y,x,y,R.uniform(0,6),R.uniform(38,62),1,(1,1,1),R.uniform(.8,1.1),.5)
def pinkfl(c,tw):
    for p,q in tw:
        for t in(.6,1.):
            x,y=np.array(p)*(1-t)+np.array(q)*t+R.normal(0,30,2);paste(c,pink[0],x,y,R.uniform(0,6),R.uniform(90,130),1,(1,1,1.0),1,.5)
def redbrush(c,tw):
    for p,q in tw[::2]:
        p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.hypot(*(q-p));o=q-d*60
        for _ in range(150):
            b=o+d*R.uniform(-45,45);a=R.uniform(0,6.28);e=b+np.array([np.cos(a),np.sin(a)])*R.uniform(16,30);line(c,b,e,2,(R.integers(25,60),R.integers(20,45),R.integers(150,215)))
pink_y=pink[0].copy().astype(np.float32);g=pink_y[...,:3].max(2);pink_y[...,0]=g*.08;pink_y[...,1]=g*.8;pink_y[...,2]=g*1.05;pink_y=np.clip(pink_y,0,255).astype('uint8')
def grass(cols,n=90,hh=(350,950)):
    c=np.zeros((N,N,4),np.float32)
    for i in range(n):
        x=512+R.normal(0,150);h=R.uniform(*hh);le=(x-512)/330+R.normal(0,.25);k=cols[R.integers(len(cols))];sh=R.uniform(.5,1.15);w=R.uniform(7,14)
        t=np.linspace(0,1,14);X=x+le*h*.7*t**2;Y=1020-h*(t-.18*abs(le)*t**2);W=w*(1-t**1.6)+.8
        poly=np.concatenate([np.stack([X-W,Y],1),np.stack([X+W,Y],1)[::-1]]).astype(np.int32)
        cc=np.ascontiguousarray(c);cv2.fillPoly(cc,[poly],(*[float(v*sh) for v in k],255.),cv2.LINE_AA);cv2.polylines(cc,[np.stack([X,Y],1).astype(np.int32)],False,(*[float(min(255,v*sh*1.25)) for v in k],255.),2,cv2.LINE_AA);c=cc
    return c
cells=[branch(9,170,1.05,(.75,.8,.72)),branch(8,190,1.0,(.9,1.05,1.05)),
 branch(13,150,.36,(.9,.92,.85),.95,60,redbrush,17),branch(9,130,.75,(.8,1.0,.95),1,0,yellowfl,11),
 grass([(40,120,95),(45,135,110),(70,150,140)]),grass([(95,165,190),(70,135,160),(60,130,120)],80),
 branch(9,170,.9,(.8,.95,.85),1,0,pinkfl),branch(9,210,.55,(.5,1.15,1.5),1,0,None,11)]
def fin(c):
    a=(c[...,3]>100).astype('uint8');rgb=np.clip(c[...,:3],0,255).astype('uint8')
    # dilate colour under the alpha so mipmaps have no dark fringe
    k=rgb.copy();known=a.copy()
    for _ in range(40):
        d=cv2.dilate(k,np.ones((5,5),np.uint8));nk=cv2.dilate(known,np.ones((5,5),np.uint8));k=np.where(known[...,None]>0,k,d);known=nk
    k[known==0]=rgb[a>0].mean(0)
    return cv2.resize(np.dstack([k,np.clip(c[...,3],0,255).astype('uint8')]),(512,512),interpolation=3)
o=[fin(c) for c in cells];at=np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]);cv2.imwrite(S+'/out/foliage.png',at)
a=at[...,3:]/255.;cv2.imwrite(S+'/fol.jpg',at[...,:3]*a+np.array([225,190,160])*(1-a))
