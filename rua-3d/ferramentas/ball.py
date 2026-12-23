import bpy,sys,numpy as np
S,O=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=S+'/dl/mod/football/football.gltf')
for o in list(bpy.data.objects):
    if 'inflated' not in o.name:bpy.data.objects.remove(o)
o=[o for o in bpy.data.objects if o.type=='MESH'][0];m=o.modifiers.new('d','DECIMATE');m.ratio=.35;bpy.context.view_layer.objects.active=o;o.select_set(True);o.data.materials.clear()
o.parent=None;co=np.array([v.co[:] for v in o.data.vertices]);c=(co.max(0)+co.min(0))/2
for v in o.data.vertices:v.co=[v.co[i]-c[i] for i in range(3)]
o.location=(0,0,0);o.name='bola';bpy.ops.export_scene.gltf(filepath=O+'/bola.glb',export_apply=True,use_selection=True)
