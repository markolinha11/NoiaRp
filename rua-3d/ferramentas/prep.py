# textures -> game sized, normalised mean; packed normal + rough.  sky -> rotated
import cv2,numpy as np,sys,json,os
S=sys.argv[1];O=S+'/out/tex';os.makedirs(O,exist_ok=True)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srg=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
M=dict(asphalt=('asphalt_04',1024,(.235,.228,.222),1.35),asphalt2=('clean_asphalt',512,(.085,.084,.085),1.3),cement=('grey_plaster_02',1024,(.5,.485,.455),.75),concrete=('white_plaster_02',512,(.6,.58,.54),1.),
 plaster=('painted_plaster_wall',1024,(.84,.83,.81),1.2),brick=('large_red_bricks',1024,None,1.1),roof=('clay_roof_tiles_02',1024,(.36,.125,.055),.8),rust=('rusty_corrugated_iron',512,(.17,.062,.032),1.1),
 dirt=('red_dirt_mud_01',512,(.3,.135,.07),1.),sand=('coast_sand_01',512,(.5,.38,.25),.7),facade=('stone_tile_wall',512,(.52,.46,.38),1.),floor=('concrete_pavement',512,(.42,.33,.27),1.),bark=('bark_brown_02',512,(.21,.165,.125),.6),wood=('concrete_layers_02',512,(.6,.5,.42),.8))
mean={}
for k,(n,sz,t,con) in M.items():
    d=lin(cv2.imread(f'{S}/dl/tex/{n}_diff.jpg').astype(np.float32)/255);m=d.mean((0,1));tt=m if t is None else np.array(t[::-1])
    if k=='bark':g=d.mean(2,keepdims=True);d=d*.35+g*.65;m=d.mean((0,1))
    lum=d/np.maximum(m,1e-4);lum=np.clip(lum,0,4)**con;lum/=lum.mean((0,1));o=np.clip(lum*tt,0,1);mean[k]=[float(x) for x in o.mean((0,1))[::-1]]
    cv2.imwrite(f'{O}/{k}_d.jpg',cv2.resize((srg(o)*255).astype(np.float32),(sz,sz),interpolation=3),[1,88])
    nn=cv2.imread(f'{S}/dl/tex/{n}_nor.jpg');r=cv2.imread(f'{S}/dl/tex/{n}_rough.jpg',0);ao=cv2.imread(f'{S}/dl/tex/{n}_ao.jpg',0)
    p=np.dstack([r,nn[...,1],nn[...,2]]);cv2.imwrite(f'{O}/{k}_n.jpg',cv2.resize(p,(sz,sz),interpolation=3),[1,88])  # R=nx G=ny B=roughness
json.dump(mean,open(S+'/out/mean.json','w'))
# sky
h=cv2.imread(S+'/dl/hdr/sky4k.hdr',-1)[...,::-1].astype(np.float32);H,W=h.shape[:2];u0=214.453/360
yy=np.linspace(0,1,H)[:,None,None]
h=np.clip(h,0,14)
# warm the glow near the horizon on the sun side
el=(.5-yy)*180;xx=(np.arange(W)/W)[None,:,None];da=np.abs(((xx-u0+.5)%1)-.5)*360
glow=np.exp(-np.abs(el)/13)*np.exp(-(da/75)**2);band=np.exp(-np.abs(el)/8)
h=h*(1+glow*np.array([.5,.12,-.35])+band*np.array([.10,.0,-.14]));h=h*np.array([1.0,1.0,1.06])
phi=np.degrees(np.arctan2(.8,-.6))
def roll(a,u):return np.roll(a,int(round((u-u0)*W)),1)
b=roll(h,1-phi/360).astype(np.float32);cv2.imwrite(S+'/out/sky_blender.hdr',cv2.resize(b,(1024,512),interpolation=3)[...,::-1])
t=roll(h,(.5-phi/360)%1).astype(np.float32);cv2.imwrite(S+'/out/env.hdr',cv2.resize(np.clip(t,0,9),(512,256),interpolation=3)[...,::-1])
q=t[:int(H*.52)];cv2.imwrite(S+'/out/tex/sky.jpg',np.clip(np.sqrt(np.clip(q/9,0,1))*255,0,255).astype(np.uint8)[...,::-1],[1,90]);print(q.shape,mean)
