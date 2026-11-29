import bpy,bmesh,json,pathlib,math,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from surface_sides import expanded_faces
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parents[1]
data=json.loads((R/'source/geometry.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
im=bpy.data.images.load(str(R/'assets/mtr/jiyang/textures/atlas.png'));im.pack()
materials={}
for c in sorted({f['c'] for groups in data.values() for fs in groups.values() for f in fs}):
 mt=bpy.data.materials.new(c);mt.use_nodes=True;bs=mt.node_tree.nodes.get('Principled BSDF');tx=mt.node_tree.nodes.new('ShaderNodeTexImage');tx.image=im;mt.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
 bs.inputs['Roughness'].default_value=.52 if c in ['wood','floor','lining','cove','blue'] else .30;bs.inputs['Metallic'].default_value=.25 if c in ['silver','steel','roof','paint'] else 0
 if c in ['glass','paint']:
  mt.node_tree.links.new(tx.outputs['Alpha'],bs.inputs['Alpha']);mt.blend_method='CLIP'
 if c in ['cab_frosted','cab_clear']:
  mt.node_tree.links.new(tx.outputs['Alpha'],bs.inputs['Alpha']);mt.blend_method='BLEND';mt.use_screen_refraction=False
 if c=='screen':
  mt.node_tree.links.new(tx.outputs['Color'],bs.inputs['Emission']);bs.inputs['Emission Strength'].default_value=.85
 if c=='light':mt.node_tree.links.new(tx.outputs['Color'],bs.inputs['Emission']);bs.inputs['Emission Strength'].default_value=.7
 mt.use_backface_culling=True;materials[c]=mt
fleet_materials={}
for number in [2,3]:
 tex=bpy.data.images.load(str(R/('assets/mtr/jiyang/textures/atlas_'+str(number)+'.png')));tex.pack()
 mt=materials['fleet'].copy();mt.name='Car '+str(number)+' plate'
 for n in mt.node_tree.nodes:
  if n.type=='TEX_IMAGE':n.image=tex
 fleet_materials[number]=mt
keys=list(materials)
def instance(name,offset,reverse=False):
 for g,fs in data[name].items():
  if g=='taillights':continue
  verts=[];faces=[];uvs=[];cols=[]
  for f in expanded_faces(fs):
   idx=len(verts)
   for x,y,z in f['v']:
    if reverse:x,z=-x,-z
    verts.append((x,-(z+offset),y))
   uvs.extend([(u,1-v) for u,v in f['uv']]);faces.append(tuple(range(idx,len(verts))));cols.append(f['c'])
  me=bpy.data.meshes.new(name+'_'+g);me.from_pydata(verts,[],faces);me.update();uv=me.uv_layers.new()
  for i,l in enumerate(me.loops):uv.data[i].uv=uvs[l.vertex_index]
  for key,mat in materials.items():
   if key=='fleet' and (name=='mp' or reverse):mat=fleet_materials[2 if name=='mp' else 3]
   me.materials.append(mat)
  for p,c in zip(me.polygons,cols):p.material_index=keys.index(c)
  bm=bmesh.new();bm.from_mesh(me)
  if not any(f.get('twoSided') for f in fs):bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
  bm.to_mesh(me);bm.free();me.use_auto_smooth=True;me.auto_smooth_angle=math.radians(35)
  ob=bpy.data.objects.new(name+'_'+g,me);bpy.context.collection.objects.link(ob);ob['reverse']=reverse
  for p in me.polygons:
   points=[me.vertices[i].co for i in p.vertices]
   flat_side=max(v.x for v in points)-min(v.x for v in points)<1e-6 and abs(abs(points[0].x)-1.345)<1e-5
   p.use_smooth=g not in ['lcd','passenger_lcd','cab_glass'] and not flat_side
instance('mc',-12);instance('mp',0);instance('mc',12,True)
for z in [-15.8,-4.85,4.85,15.8]:instance('bogie',z)
# Blender preview of the normally game-generated bellow at zero yaw.
bellows=[]
for shade in [.25,.33]:
 material=bpy.data.materials.new('Articulation preview rubber')
 material.diffuse_color=(shade,shade+.017,shade+.016,1)
 bellows.append(material)
for center in [-6,6]:
 for rib in range(13):
  y=-center-.25+.50*rib/12
  for x in [-1.292,1.292]:
   bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,1.696))
   ob=bpy.context.object;ob.dimensions=(.021,.03,2.953)
   ob.name='Native articulation preview, outer rib'
   ob.data.materials.append(bellows[rib%2])
  bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,3.174))
  ob=bpy.context.object;ob.dimensions=(2.599,.031,.029)
  ob.name='Native articulation preview, upper rib'
  ob.data.materials.append(bellows[rib%2])
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));ob=bpy.context.object;ob.name='Studio';mt=bpy.data.materials.new('studio');mt.diffuse_color=(.12,.15,.18,1);ob.data.materials.append(mt)
sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.use_gtao=True;sc.eevee.gtao_distance=3;sc.eevee.gtao_factor=1.15;sc.eevee.taa_render_samples=64
sc.world.color=(.4,.4,.4);sc.view_settings.view_transform='Standard';sc.view_settings.look='Medium High Contrast';sc.view_settings.exposure=0;sc.view_settings.gamma=1
for loc,power,size in [((7,12,15),3500,12),((-6,0,10),2800,15),((3,-17,12),3000,10),((7,23,5),1450,9)]:
 bpy.ops.object.light_add(type='AREA',location=loc);li=bpy.context.object;li.data.energy=power;li.data.shape='DISK';li.data.size=size;li.rotation_euler=(Vector((0,0,1))-li.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.lens=44
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
def render(name,loc,target,res,ortho=None):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.data.ortho_scale=ortho
 sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=str(R/'preview'/name);bpy.ops.render.render(write_still=True)
render('v8_exterior.png',(19,25,9),(0,0,1.65),(1800,1000),35)
render('v8_side.png',(35,0,6),(0,0,1.6),(2000,650),38)
render('v8_front.png',(6.7,25,3.6),(0,14,1.53),(1200,1000))
render('v8_cab_join.png',(9.65,16.6,3.2),(0,14,1.70),(1400,900),9.9)
for z in [-12,-7,0,7,12]:
 bpy.ops.object.light_add(type='AREA',location=(0,z,2.73));li=bpy.context.object;li.data.energy=65;li.data.size=1.6
render('v8_interior.png',(.28,10.8,1.86),(0,-4,1.6),(1600,900))
render('v8_gangway.png',(.30,3.7,1.75),(0,6.3,1.70),(1400,1100))
render('v8_door_and_seats.png',(.82,9.9,1.88),(-1.12,12.8,1.63),(1380,1000))
cam.data.lens=18
render('v8_middle_seats.png',(0,3.8,1.9),(0,-5,1.15),(1500,900))
render('v8_seat_plinth.png',(0,2.9,1.75),(1.0,4.8,.90),(1500,1000))
render('v8_driver.png',(.02,16.0,1.66),(0,16.95,1.20),(1500,1000))
render('v8_cab_partition.png',(.25,13.1,1.65),(0,15.45,1.60),(1400,1100))
render('v8_signs.png',(.30,14.4,2.42),(-.82,15.30,2.60),(1200,800))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'source/jiyang_sfy08_v8.blend'))

# Diagnostic preview: exported native DOORWAY boxes, actual door openings and a block grid.
for ob in list(bpy.context.scene.objects):
 if '_door_' in ob.name:
  leaf=ob.name.split('.')[0].split('_')[-1]
  movement=-1 if leaf=='a' else 1
  ob.location.y=-movement*(-1 if ob.get('reverse',False) else 1)
way=json.loads((R/'assets/mtr/jiyang/models/mc_interaction.bbmodel').read_text(encoding='utf-8'))
green=bpy.data.materials.new('Native doorway diagnostic');green.diffuse_color=(.05,1,.18,1)
bs=None
for e in way['elements']:
 if not e['name'].startswith('way_'):continue
 # BB coordinates are negated to match the native flipped position definition.
 xa,xb=sorted([-e['from'][0]/16,-e['to'][0]/16]);za,zb=sorted([-e['from'][2]/16,-e['to'][2]/16])
 points=[(xa,-(za-12),.365),(xb,-(za-12),.365),(xb,-(zb-12),.365),(xa,-(zb-12),.365)]
 curve=bpy.data.curves.new('DOORWAY bounds','CURVE');curve.dimensions='3D';curve.bevel_depth=.014;curve.bevel_resolution=2
 poly=curve.splines.new('POLY');poly.points.add(4)
 for pt,co in zip(poly.points,points+[points[0]]):pt.co=(*co,1)
 ob=bpy.data.objects.new('Native boarding boundary',curve);bpy.context.collection.objects.link(ob);ob.data.materials.append(green)
for j in range(13):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(2.04,6+j,.16));ob=bpy.context.object;ob.dimensions=(1,1,.25)
 mat=bpy.data.materials.get('Grid '+str(j%2)) or bpy.data.materials.new('Grid '+str(j%2));mat.diffuse_color=((.3,.34,.37,1) if j%2 else (.7,.72,.69,1));ob.data.materials.append(mat)
render('v8_doorway_alignment.png',(11,12,7),(0,12,1.2),(1800,1000),13)
