import cv2,numpy as np,pickle,sys,json
from shapely.geometry import Point
S=sys.argv[1];D=pickle.load(open(S+'/out/mapa.pkl','rb'));K=D['K'];b=cv2.imread(S+'/mapa.png');b=cv2.resize(b,None,fx=4/1.28,fy=4/1.28,interpolation=3);b=cv2.GaussianBlur(b,(0,0),2.4).astype(int)
ex=b[...,1]-np.maximum(b[...,0],b[...,2]);v=b.max(2);T=((ex<38)&(v<175)&(v>28)).astype(np.uint8);out=[]
W=cv2.cvtColor((T*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
M=np.zeros(T.shape,np.uint8)
for k in('parque_oeste','parque','parque_leste'):
    q=D['G'][k]['curb'].buffer(-2.5);c=np.array([((x/K+1131.2)*4,((143.55-y)/K+73.7)*4) for x,y in q.exterior.coords],np.int32);cv2.fillPoly(M,[c],1)
cv2.circle(M,(868*4,492*4),62*4,0,-1);cv2.rectangle(M,(1165*4,440*4),(1265*4,552*4),0,-1)   # compass, courts
for x0,y0,x1,y1 in((1170,360,1192,440),(1268,378,1300,434),(1185,350,1204,368),(1205,402,1230,432),(1300,488,1326,526),(1396,350,1436,356)):cv2.rectangle(M,(x0*4,y0*4),(x1*4,y1*4),0,-1)
T=cv2.morphologyEx(T*M,cv2.MORPH_OPEN,np.ones((9,9),np.uint8));T=cv2.morphologyEx(T,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));d=cv2.distanceTransform(T,cv2.DIST_L2,5)
for _ in range(400):
    j=int(d.argmax());y,x=divmod(j,d.shape[1]);r=d[y,x]
    if r<9:break
    px,py=x/4-r/40,y/4-r/40;out.append([round(float((px-1131.2)*K),1),round(float(143.55-(py-73.7)*K),1),round(float(r)/4*K*1.15,1)]);cv2.circle(d,(x,y),int(r*1.5)+3,0,-1)
o=b.astype(np.uint8).copy()
for x,y,r in out:cv2.circle(o,(int((x/K+1131.2)*4),int(((143.55-y)/K+73.7)*4)),int(r/K*4),(0,0,255),3)
cv2.imwrite(S+'/arv.png',cv2.resize(o[340*4:605*4,735*4:1560*4],None,fx=.6,fy=.6));json.dump(out,open(S+'/out/arv.json','w'));print(len(out),sorted(r for *_,r in out)[::12])
