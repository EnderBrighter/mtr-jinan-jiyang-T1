"""Local roof-seam preview with game-like backface culling (not an in-game capture)."""
from pathlib import Path
exec((Path(__file__).parent/'render.py').read_text(encoding='utf-8').split("render('v8_exterior.png'")[0])
sc.render.engine='BLENDER_EEVEE'
sc.eevee.taa_render_samples=32
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.name.startswith('mc_interior'):
  for polygon in ob.data.polygons:polygon.use_smooth=False
for z in [14.8,-14.8]:
 bpy.ops.object.light_add(type='AREA',location=(0,z,2.98))
 li=bpy.context.object;li.data.energy=80;li.data.size=1.6
cam.data.lens=24
render('v12_cab_roof_01.png',(0,16.1,2.76),(0,13.8,2.78),(1200,800))
render('v12_cab_roof_03.png',(0,-16.1,2.76),(0,-13.8,2.78),(1200,800))
render('v12_cab_roof_high.png',(0,16.1,3.08),(0,13.8,2.94),(1200,800))
