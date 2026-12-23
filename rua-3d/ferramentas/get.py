import json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor as T
S=sys.argv[1]
UA={'User-Agent':'scene-builder/1.0'}
def g(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def tex(n):
  j=json.loads(g(f'https://api.polyhaven.com/files/{n}'));r=[]
  for k,o in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('AO','ao')):
    if k in j:
      u=j[k]['1k']['jpg']['url'];p=f'{S}/dl/tex/{n}_{o}.jpg'
      if not os.path.exists(p):open(p,'wb').write(g(u))
      r.append(o)
  return n,r
def mod(n):
  j=json.loads(g(f'https://api.polyhaven.com/files/{n}'))['gltf']['1k']['gltf'];d=f'{S}/dl/mod/{n}'
  fs=[(f'{n}.gltf',j['url'])]+[(k,v['url']) for k,v in j['include'].items()]
  for k,u in fs:
    p=os.path.normpath(os.path.join(d,k));assert p.startswith(d)
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p):open(p,'wb').write(g(u))
  return n,len(fs)
def safe(f):
  def w(x):
    try:return f(x)
    except Exception as e:return x,'ERR',str(e)
  return w
TX="asphalt_02 asphalt_04 worn_asphalt clean_asphalt concrete_pavement concrete_floor_worn_001 grooved_concrete_driveway cracked_concrete concrete_wall_008 white_plaster_02 white_plaster_rough_01 painted_plaster_wall worn_plaster_wall grey_plaster_02 clay_roof_tiles clay_roof_tiles_02 clay_roof_tiles_03 roof_07 brick_wall_09 large_red_bricks red_bricks_04 rusty_corrugated_iron corrugated_iron_02 rusty_metal_02 painted_metal_shutter rusty_metal_sheet red_dirt_mud_01 sandy_gravel coast_sand_01 grass_path_2 sparse_grass bark_brown_02 dirt_floor concrete_layers_02 box_profile_metal_sheet square_tiles_02 stone_tile_wall withered_grass".split()
MD="shrub_02 shrub_03 shrub_04 shrub_sorrel_01 weed_plant_02 pachira_aquatica_01 covered_car cement_bag power_box_01 exterior_aircon_unit water_manhole_cover plastic_monobloc_chair_01 fern_02 anthurium_botany_01 potted_plant_02 calathea_orbifolia_01 football trashbag wooden_ladder periwinkle_plant rusted_spade_01 wooden_bucket_01".split()
with T(12) as t:
  a=t.map(safe(tex),TX);b=t.map(safe(mod),MD)
  for r in list(a)+list(b):print(*r)
