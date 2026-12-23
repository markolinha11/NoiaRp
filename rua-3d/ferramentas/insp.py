import bpy,sys,glob,os
S=sys.argv[-1]
for d in sorted(os.listdir(S+'/dl/mod')):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=f'{S}/dl/mod/{d}/{d}.gltf')
  print('##',d,[(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions]) for o in bpy.data.objects if o.type=='MESH'][:9])
