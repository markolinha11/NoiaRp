import cv2,numpy as np,sys,json,glob
S=sys.argv[1];O=S+'/out/tex';mean=json.load(open(S+'/out/mean.json'))
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srg=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
for k,n,t,sat in(('grama','Grass004',(.105,.135,.036),.9),('mato','Ground037',(.27,.24,.135),.75)):
    g=lambda s:glob.glob(f'{S}/dl/gr/{n}/{n}_1K-JPG_{s}.jpg')[0];d=lin(cv2.imread(g('Color')).astype(np.float32)/255);m=d.mean((0,1));l=d.mean(2,keepdims=True);d=l+(d-l)*sat;m=d.mean((0,1));o=np.clip(d/m*np.array(t[::-1]),0,1);mean[k]=[float(x) for x in o.mean((0,1))[::-1]]
    cv2.imwrite(f'{O}/{k}_d.jpg',cv2.resize((srg(o)*255).astype(np.float32),(1024,1024)),[1,88]);nn=cv2.imread(g('NormalGL'));r=cv2.imread(g('Roughness'),0);cv2.imwrite(f'{O}/{k}_n.jpg',cv2.resize(np.dstack([r,nn[...,1],nn[...,2]]),(512,512)),[1,88])
mean['placa']=[.5,.5,.5];json.dump(mean,open(S+'/out/mean.json','w'));print({k:mean[k] for k in('grama','mato')})
