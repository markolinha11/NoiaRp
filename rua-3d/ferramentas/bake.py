import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,pickle,json,math,time,cv2,struct
from mathutils import Matrix
from geo import *
S=sys.argv[1];Q=sys.argv[2] if len(sys.argv)>2 else 'draft'
T_=sys.argv[3]
RAWT=T_[0]=='M' and T_!='MV';LMS,INDS,NS,NI={'M0':(2048,1024,14,40),'M1':(2048,1024,16,48),'M2':(2048,1024,14,40),'M3':(2048,1024,14,40),'M4':(2048,1024,14,40),'MV':(64,32,4,4),'T':(256,128,24,96),'A':(4096,2048,18,64),'B':(3072,1536,18,48),'S':(2048,1024,18,48),'Q':(2048,1024,18,48),'H':(2048,1024,18,48),'N':(2048,1024,18,48)}[T_]
if Q!='final':LMS//=2;INDS//=2;NS,NI=5,8
SECT,LAMPS,INST=pickle.load(open(S+'/out/geo.pkl','rb'));mean=json.load(open(S+'/out/mean.json'));t0=time.time()
mean.update(metal=[1,1,1],flat=[1,1,1],gloss=[1,1,1],glass=[1,1,1],leaf=[1,1,1],prop=[.35,.33,.3],fibro=[.4,.4,.4],grass=[.2,.25,.1],ramos=[.12,.1,.08])
SUN=nz(V(-.6*math.cos(.30),.8*math.cos(.30),math.sin(.30)))
# ---------- props from Poly Haven, reduced and packed in one atlas
bpy.ops.wm.read_factory_settings(use_empty=True)
BUD=dict(exterior_aircon_unit=900,plastic_monobloc_chair_01=900,covered_car=3800,trashbag=600,wooden_ladder=900,cement_bag=300,water_manhole_cover=500,potted_plant_02=2600,football=420)
CELL=dict(covered_car=(0,0,1024),exterior_aircon_unit=(1024,0,512),plastic_monobloc_chair_01=(1536,0,512),trashbag=(1024,512,256),football=(1280,512,256),water_manhole_cover=(1024,768,256),cement_bag=(1280,768,256),wooden_ladder=(1536,512,512))
ATL=np.full((1024,3072,3),128,np.uint8);CELL['potted_plant_02_leaves']=(2048,0,512);CELL['potted_plant_02_pot']=(2560,0,512)
lib={}
def load(n):
    if n in lib:return lib[n]
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{S}/dl/mod/{n}/{n}.gltf');out={}
    for o in [o for o in bpy.data.objects if o not in before and o.type=='MESH']:
        nm=o.name.split('.')[0]
        if 'dirt' in nm:continue
        tot=len(o.data.polygons);b=BUD[n]
        if n=='covered_car':b=2600 if 'wheel' not in nm else 260
        if n=='potted_plant_02':b=2200 if 'leaves' in nm else 350
        if n=='wooden_ladder':b=450
        if n=='water_manhole_cover':b=350
        bpy.context.view_layer.objects.active=o;md=o.modifiers.new('d','DECIMATE');md.ratio=min(1,b/tot);dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh();me.calc_loop_triangles()
        N=len(me.vertices);co=np.empty(N*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);mw=np.array(o.matrix_world);co=co@mw[:3,:3].T+mw[:3,3]
        uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);cn=np.array([l.vector[:] for l in me.corner_normals])@np.linalg.inv(mw[:3,:3])
        T=len(me.loop_triangles);li=np.empty(T*3,int);me.loop_triangles.foreach_get('loops',li);vi=np.empty(T*3,int);me.loop_triangles.foreach_get('vertices',vi)
        ck=n if n in CELL else (n+'_pot' if 'pot' in nm.replace('potted','') else n+'_leaves');cx,cy,cs=CELL[ck];im=[f for f in os.listdir(f'{S}/dl/mod/{n}/textures') if 'diff' in f and f.startswith(ck) and 'rusted' not in f][0]
        g_=cv2.imread(f'{S}/dl/mod/{n}/textures/{im}');ATL[cy:cy+cs,cx:cx+cs]=cv2.resize(g_,(cs,cs),interpolation=3)
        U=uv[li]%1.0001;U=np.stack([(cx+2+U[:,0]*(cs-4))/3072,1-(cy+2+(1-U[:,1])*(cs-4))/1024],1);out[nm]=(co[vi],cn[li],U)
    lib[n]=out;return out
tx={}
PVS={q['name']:[] for q in SECT} # triangles arrays: mat,tint,pos(n,3),nrm,uv
for sn_,a in [(q['name'],a) for q in SECT for a in q['ph']]:
    PV=PVS[sn_]
    if a[0]=='#txt':
        _,txt,p,s,sz,*tc=a
        if not txt:continue
        cu=bpy.data.curves.new('t','FONT');cu.body=txt;cu.size=sz*1.5;cu.resolution_u=2;ob=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(ob);me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();me.calc_loop_triangles()
        r=V(0,-s,0);co=np.array([v.co[:] for v in me.vertices]);P=np.array([p+r*(c[0]-co[:,0].mean())+V(0,0,1)*c[1] for c in co]);T=np.array([t.vertices[:] for t in me.loop_triangles]).ravel()
        PV.append(('flat',tc[0] if tc else (.02,.022,.03),P[T],np.tile(V(-s,0,0),(len(T),1)),np.zeros((len(T),2))));continue
    n,k,p,ang,sc=a;Rm=rotz(ang)
    for nm,(co,cn,uv) in load(n).items():
        if k!='*' and nm!=k:continue
        c=co.copy()
        if k!='*':c[:,:2]-=(co[:,:2].max(0)+co[:,:2].min(0))/2;c[:,2]-=co[:,2].min()
        PV.append(('prop',(1,1,1),(c*sc)@Rm.T+p,cn@Rm.T,uv))
cv2.imwrite(S+'/out/tex/prop_d.jpg',ATL,[1,88]);bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------- gather VL triangles
FLAT=[0]
def world(P,M,t):P=P.copy();P[:,:2]=P[:,:2]@M.T+t;P[:,2]+=0 if FLAT[0] else hill(P[:,1]);return P
def gather(sec):
    FLAT[0]=sec.get('flat',0)
    vl,PV,Mw,tw=sec['vl'],PVS[sec['name']],sec['M'],sec['t']
    mats={}
    def put(m,tint,P,N,U):
        d=mats.setdefault(m,[[],[],[],[]]);d[0].append(P);d[1].append(N);d[2].append(U);d[3].append(np.tile(np.array(tint,float),(len(P),1)))
    for m,t,P,uv,N in vl:
        n=len(P);ix=[0,1,2] if n==3 else [0,1,2,0,2,3];put(m,t,np.array(P)[ix],np.array(N)[ix],np.array(uv)[ix])
    for m,t,P,N,U in PV:put(m,t,P,N,U)
    VL={}
    for m,d in mats.items():
        P,N,U,T=[np.concatenate(x) for x in d];P=world(P,Mw,tw);N=N.copy();N[:,:2]=N[:,:2]@Mw.T
        ar=np.linalg.norm(np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]),axis=1)>1e-10;k=np.repeat(ar,3);P,N,U,T=P[k],N[k],U[k],T[k];N/=np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
        ce=np.repeat((P[0::3]+P[1::3]+P[2::3])/3,3,0);dv=ce-P;dl=np.linalg.norm(dv,axis=1,keepdims=True);Qp=P+dv*np.minimum(.45,.055/np.maximum(dl,1e-6))
        A=np.round(np.concatenate([P,N*.5,U,T],1),4);_,i,inv=np.unique(A,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();cnt=np.bincount(inv)[:,None];qm=np.stack([np.bincount(inv,Qp[:,a]) for a in range(3)],1)/cnt;VL[m]=dict(P=P[i],Q=qm,N=N[i],U=U[i],T=T[i],I=inv.ravel().astype(np.uint32))
    return VL
# ---------- pack lightmap islands
SEC={q['name']:q for q in SECT}['M1' if T_=='MV' else T_];isl=SEC['isl']
def pack(T):
    sz=[(max(3,int(math.ceil(q['w']*q['dens']*T))),max(3,int(math.ceil(q['h']*q['dens']*T)))) for q in isl];rot=[h>w for w,h in sz];sz=[(max(a),min(a)) for a in sz]
    if max(a for a,_ in sz)>LMS-8:return None
    od=sorted(range(len(sz)),key=lambda i:-sz[i][1]);x=y=2;rh=0;pos=[None]*len(sz)
    for i in od:
        w,h=sz[i]
        if x+w+3>LMS:x=2;y+=rh+3;rh=0
        if y+h+3>LMS:return None
        pos[i]=(x,y);x+=w+3;rh=max(rh,h)
    return sz,rot,pos
lo,hi=5,120
for _ in range(0 if SEC.get('raw') else 14):
    md=(lo+hi)/2;r=pack(md)
    if r:lo,best=md,r
    else:hi=md
sz,rot,pos=([],[],[]) if SEC.get('raw') else best;print('texels/m near',round(lo,1))
def lmesh(sec,main):
    FLAT[0]=sec.get('flat',0)
    if sec.get('raw'):return {k:dict(d) if main else {a:b for a,b in d.items() if a!='L'} for k,d in sec['raw'].items()}
    LM={};e0,e1=sec['ends'];Mw=sec['M']
    for m,t,k,P,uv,P2,n in sec['lm']:
        q=sec['isl'][k];d=LM.setdefault(m,dict(P=[],N=[],U=[],T=[],L=[],I=[]));b=len(d['P']);n=np.array(n,float);n=V(*(Mw@n[:2]),n[2])
        for p,u,(a,c) in zip(P,uv,P2):
            p=np.array(p)
            if q.get('cr'):p[2]=.045*(1-abs(p[0])/3.3)*(min(abs(p[1]-e0),abs(p[1]-e1))>1e-6)
            d['P'].append(p);d['N'].append(n);d['U'].append(u);d['T'].append(t)
            if main:
                w,h=sz[k];x,y=pos[k];fa,fb=a/q['w'],c/q['h']
                if rot[k]:fa,fb=fb,fa
                d['L'].append(((x+.5+fa*(w-1))/LMS,(y+.5+fb*(h-1))/LMS))
        d['I']+=[b,b+1,b+2,b,b+2,b+3]
    for d in LM.values():
        for k in list(d):
            if k=='L' and not main:del d[k];continue
            d[k]=np.array(d[k],np.uint32 if k=='I' else float)
        d['P']=world(d['P'],Mw,sec['t'])
    return LM
LM=lmesh(SEC,True);VL=gather(SEC)
# ---------- cycles scene
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='AUTO'
def mat(name,col,leaf=False,sunN=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');d=nt.nodes.new('ShaderNodeBsdfDiffuse')
    if name.startswith('probe'):d.inputs[0].default_value=(.5,.5,.5,1)
    else:
        a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='C';nt.links.new(a.outputs[0],d.inputs[0])
    m['d']=d.name;out=d.outputs[0]
    if leaf:
        ti=nt.nodes.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(S+'/out/foliage.png');ti.image.alpha_mode='CHANNEL_PACKED';nt.links.new(ti.outputs[0],d.inputs[0]);tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');gt=nt.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.4
        nt.links.new(ti.outputs[1],gt.inputs[0]);tl=nt.nodes.new('ShaderNodeBsdfTranslucent');nt.links.new(ti.outputs[0],tl.inputs[0]);m2=nt.nodes.new('ShaderNodeMixShader');m2.inputs[0].default_value=.35;nt.links.new(d.outputs[0],m2.inputs[1]);nt.links.new(tl.outputs[0],m2.inputs[2])
        nt.links.new(gt.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(m2.outputs[0],mx.inputs[2]);out=mx.outputs[0]
    nt.links.new(out,o.inputs[0]);im=nt.nodes.new('ShaderNodeTexImage');im.name='BK';nt.nodes.active=im;return m
def obj(name,P,I,mt,C=None,uvs=()):
    me=bpy.data.meshes.new(name);me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype(np.float32).ravel());F_=len(I)//3;me.loops.add(len(I));me.loops.foreach_set('vertex_index',I.astype(np.int32));me.polygons.add(F_);me.polygons.foreach_set('loop_start',np.arange(0,len(I),3,dtype=np.int32))
    me.update(calc_edges=True)
    for n,u in uvs:l=me.uv_layers.new(name=n);l.data.foreach_set('uv',u[I].astype(np.float32).ravel())
    if C is not None:c=me.color_attributes.new('C','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel())
    me.materials.append(mt);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
MV=mat('vc',0);ML=mat('leaf',0,True);MP=mat('probe',0);MLM=mat('lmm',0)
def cat(D,skip=()):
    P,C,I,L,b=[],[],[],[],0
    for m,d in D.items():
        if m in skip:continue
        P.append(d['P']);C.append(np.clip(d['T']*np.array(mean[m.split('~')[0]]),0,.95));I.append(d['I']+b);b+=len(d['P'])
        if 'L' in d:L.append(d['L'])
    return np.concatenate(P),np.concatenate(I),np.concatenate(C),np.concatenate(L) if L else None
for o_ in SECT:   # the rest of the neighbourhood only blocks and bounces light
    if o_ is SEC or o_['name']=='T' or T_=='T':continue
    l_,v_=lmesh(o_,False),gather(o_);P,I,Cc,_=cat(l_);obj('x',P,I,MV,Cc);P,I,Cc,_=cat(v_,('leaf','placa'));obj('x',P,I,MV,Cc)
    if 'leaf' in v_:d=v_['leaf'];obj('x',d['P'],d['I'],ML,None,[('uv',d['U'])])
if T_!='T':   # repeated trees and poles
    v_=gather([q for q in SECT if q['name']=='T'][0]);FLAT[0]=0;pro={}
    for m,d in v_.items():
        t=d['I'].reshape(-1,3);k=np.round(d['P'][t[:,0],0]/20).astype(int);lo_=d['P'][t[:,0],1]>15
        for i in range(12):
            tt=t[(k==i)&~lo_]
            if len(tt):u,inv=np.unique(tt,return_inverse=True);P=d['P'][u]-[i*20,0,0];o=obj('p',P,inv.ravel(),ML if m=='leaf' else MV,None if m=='leaf' else np.clip(d['T'][u]*np.array(mean[m]),0,.95),[('uv',d['U'][u])]);pro.setdefault(i,[]).append(o.data);bpy.data.objects.remove(o)
    LX=[(x,y,z,p,s_) for x,y,p,s_,z in INST['trees']]+[(x,y,0,8+a,1) for x,y,a in INST['poles']]
    for x,y,z,p,s_ in LX:
        for me in pro[p]:o=bpy.data.objects.new('i',me);o.location=(x,y,z+float(hill(y)));o.scale=(s_,)*3;sc.collection.objects.link(o)
P,I,Cc,Lu=cat(LM);oL=obj('LM',P,I,MLM,Cc,[('lm',Lu)]);P,I,Cc,_=cat(VL,('leaf',));obj('VL',P,I,MV,Cc)
if 'leaf' in VL:d=VL['leaf'];obj('LEAF',d['P'],d['I'],ML,None,[('uv',d['U'])])
# probe cloud
PP=np.concatenate([d['Q'] for d in VL.values()]);PN=np.concatenate([d['N'] for d in VL.values()]);n=len(PP);PS=int(math.ceil(math.sqrt(n)/16)*16);print('vl verts',n,'tris',sum(len(d['I']) for d in VL.values())//3,'lm tris',sum(len(d['I']) for d in LM.values())//3,'probe',PS)
off=np.concatenate([np.full(len(d['P']),.06 if m=='leaf' else .012) for m,d in VL.items()])[:,None]
ax=np.where(np.abs(PN[:,2:])<.9,V(0,0,1),V(1,0,0));T1=np.cross(ax,PN);T1/=np.linalg.norm(T1,axis=1,keepdims=True);T2=np.cross(PN,T1);c=PP+PN*off;e=.002
qv=np.stack([c-T1*e-T2*e,c+T1*e-T2*e,c+T1*e+T2*e,c-T1*e+T2*e],1).reshape(-1,3);ii=np.arange(n);tx_=(ii%PS);ty=(ii//PS);qu=np.stack([np.stack([tx_+a,ty+b],1) for a,b in((0,0),(1,0),(1,1),(0,1))],1).reshape(-1,2)/PS
qi=(ii[:,None]*4+np.array([0,1,2,0,2,3])).ravel();oP=obj('PR',qv,qi,MP,None,[('lm',qu)])
def cloud(name,c,nn,mt):
    n=len(c);PS_=int(math.ceil(math.sqrt(n)/16)*16);ax=np.where(np.abs(nn[:,2:])<.9,V(0,0,1),V(1,0,0));a=nz_(np.cross(ax,nn));b_=np.cross(nn,a);e=.002
    qv=np.stack([c-a*e-b_*e,c+a*e-b_*e,c+a*e+b_*e,c-a*e+b_*e],1).reshape(-1,3);ii=np.arange(n);qu=np.stack([np.stack([ii%PS_+a_,ii//PS_+b],1) for a_,b in((0,0),(1,0),(1,1),(0,1))],1).reshape(-1,2)/PS_
    o=obj(name,qv,(ii[:,None]*4+np.array([0,1,2,0,2,3])).ravel(),mt,None,[('lm',qu)]);return o,PS_,n
nz_=lambda v_:v_/np.maximum(1e-9,np.linalg.norm(v_,axis=1,keepdims=True))
GH=np.array([.22,.64,1.06,1.48,1.9,3.2,4.5,5.8,7.1]);g0,g1,g2,g3=SEC['grid'];VOL=not RAWT and T_!='T'
if T_=='MV':g0,g1,g2,g3=-852,660,-888,182;GH=np.array([.3,1.6])
sa,sb=(4,1) if T_=='MV' else(.5,.25);gx,gy=np.arange(g0,g1,sa),np.arange(g2,g3,sa);fx,fy=np.arange(g0,g1,sb),np.arange(g2,g3,sb)
def grid(ax_,ay):Zg,Xg,Yg=np.meshgrid(GH,ax_,ay,indexing='ij');q=np.stack([Xg,Yg,Zg],-1).reshape(-1,3);return world(q,SEC['M'],SEC['t'])
so_=lambda k:np.array([(q+[0,0,0]) if len(q)==6 else q for q in k['col']['solids']],float).reshape(-1,9)
SO=np.concatenate([so_(k) for k in SECT if k.get('col') and not k['col'].get('giro')]);SG=[(k['M'],k['t'],so_(k)) for k in SECT if k.get('col') and k['col'].get('giro')]
def free(P):   # sample points that are not inside a wall or a house
    z=P[:,2]-hill(P[:,1]);ok=np.ones(len(P),bool)
    for P,q in [(P,q) for q in SO]+[(L_,q) for M_,t_,Q_ in SG for L_ in(np.column_stack([(P[:,:2]-t_)@M_,P[:,2]]),) for q in Q_]:
        m=(P[:,0]>q[0])&(P[:,0]<q[1])&(P[:,1]>q[2])&(P[:,1]<q[3])&(z>q[4]);
        if m.any():top=q[5] if q[8]==0 else q[5]-np.abs(P[m][:,int(q[6])]-q[7])*q[8];i=np.where(m)[0];ok[i[z[i]<top]]=False
    return ok
def bakecloud(P,N,ok,passes,ch=350000):   # small groups keep memory low
    out=[np.zeros((len(P),3),np.float32) for _ in passes];ii=np.where(ok)[0]
    for c in range(0,len(ii),ch):
        j=ii[c:c+ch];o,ps,n=cloud('G',P[j],N[j],MP)
        for a in('diffuse','glossy','transmission','shadow','volume_scatter'):setattr(o,'visible_'+a,False)
        for k,(pre,sm,fl) in enumerate(passes):pre();out[k][j]=bake(o,ps,sm,fl,0).reshape(-1,3)[:n]
        me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    return out
for a in('diffuse','glossy','transmission','shadow','volume_scatter'):setattr(oP,'visible_'+a,False)
W=bpy.data.worlds.new('w');sc.world=W;W.use_nodes=True;wn=W.node_tree;bg=wn.nodes['Background'] if 'Background' in wn.nodes else wn.nodes.new('ShaderNodeBackground')
wo=[x for x in wn.nodes if x.type=='OUTPUT_WORLD'] or [wn.nodes.new('ShaderNodeOutputWorld')];wn.links.new(bg.outputs[0],wo[0].inputs[0]);en=wn.nodes.new('ShaderNodeTexEnvironment');en.image=bpy.data.images.load(S+'/out/sky_blender.hdr');wn.links.new(en.outputs[0],bg.inputs[0])
l=bpy.data.lights.new('s','SUN');l.angle=math.radians(.9);l.energy=math.pi;so=bpy.data.objects.new('s',l);sc.collection.objects.link(so)
from mathutils import Vector
LO=[]
for x,y,z,e in LAMPS:   # house lamps
    ld=bpy.data.lights.new('lamp','POINT');ld.energy=e*2.6;ld.color=(1,.80,.56);ld.shadow_soft_size=.12;lo_=bpy.data.objects.new('lamp',ld);lo_.location=(x,y,z+float(hill(y)));sc.collection.objects.link(lo_);LO.append(lo_)
def sky():
    bg.inputs[1].default_value=1;so.hide_render=True
    for q in LO:q.hide_render=False
def sun():
    bg.inputs[1].default_value=0;so.hide_render=False
    for q in LO:q.hide_render=True
so.rotation_mode='QUATERNION';so.rotation_quaternion=Vector(SUN).to_track_quat('Z','Y')
sc.render.bake.margin=3;sc.render.bake.use_clear=True;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=3;sc.cycles.transparent_max_bounces=12;sc.cycles.use_adaptive_sampling=False;sc.cycles.sample_clamp_indirect=1.5 if T_=='A' else 6
def bake(o,size,samples,filt,margin=3):
    im=bpy.data.images.new('b',size,size,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
    for m in o.data.materials:m.node_tree.nodes['BK'].image=im;m.node_tree.nodes.active=m.node_tree.nodes['BK']
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;sc.cycles.samples=samples;t=time.time()
    bpy.ops.object.bake(type='DIFFUSE',pass_filter=filt,margin=margin,use_clear=True);a=np.empty(size*size*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);a=a.reshape(size,size,4)[...,:3];print('bake',o.name,size,samples,filt,round(time.time()-t,1),'s max',a.max(),'mean',a.mean(),flush=True);return a
res={}
for o,k,s2 in((oL,'L',INDS),(oP,'P',PS)) if T_!='MV' else ():
    mg=3 if k=='L' else 0
    sky();res[k+'sky']=bake(o,s2,NI*(3 if k=='P' and Q=='final' else 1),{'DIRECT','INDIRECT'},mg)
    sun();res[k+'bounce']=bake(o,s2,NI//2,{'INDIRECT'},mg)
if VOL:
    q=grid(gx,gy);DIR=np.array([[0,0,1],[1,0,.15],[-1,0,.15],[0,1,.15],[0,-1,.15]],float);ok=free(q);res['Aok']=ok.reshape(len(GH),len(gx),len(gy));print('grid',len(q)*5,'free',ok.mean(),flush=True)
    res['Asky'],res['Abounce']=bakecloud(np.tile(q,(5,1)),nz_(np.repeat(DIR,len(q),0)),np.tile(ok,5),((sky,8 if Q=='draft' else 32,{'DIRECT','INDIRECT'}),(sun,4 if Q=='draft' else 12,{'INDIRECT'})))
sun()
# sun visibility: receiver normals forced toward the sun
sc.cycles.max_bounces=0
for m in(MLM,MP):
    nt=m.node_tree;c=nt.nodes.new('ShaderNodeCombineXYZ')
    for i in range(3):c.inputs[i].default_value=SUN[i]
    nt.links.new(c.outputs[0],nt.nodes[m['d']].inputs['Normal'])
if T_!='MV':res['Lsun']=bake(oL,LMS,NS,{'DIRECT'})[...,0];res['Psun']=bake(oP,PS,32,{'DIRECT'},0)[...,0]
if VOL:q=grid(fx,fy);ok=free(q);res['Bsun']=bakecloud(q,np.tile(SUN,(len(q),1)),ok,((sun,8,{'DIRECT'}),))[0][:,0];res['gs']=np.array([len(gx),len(gy),len(fx),len(fy),len(GH)])
if T_=='MV':LM=VL={}
res['g0']=np.array([g0,g2]);np.savez(S+f'/out/bake_{Q}_{T_}.npz',**res);pickle.dump(dict(LM=LM,VL=VL,sz=sz,rot=rot,pos=pos,LMS=LMS,PS=PS,SUN=SUN,isl=isl,til=SEC.get('til'),raw=bool(SEC.get('raw'))),open(S+f'/out/scene_{Q}_{T_}.pkl','wb'));print('total',time.time()-t0)
