"""Reproduce the reported roof-plenum angle, with backface culling enabled."""
from pathlib import Path
import sys,json
prefix=(Path(__file__).parent/'render.py').read_text(encoding='utf-8').split("render('v8_exterior.png'")[0]
suffix='after'
if '--geometry' in sys.argv:
 path=sys.argv[sys.argv.index('--geometry')+1]
 prefix=prefix.replace("data=json.loads((R/'source/geometry.json').read_text())",'data=json.loads(Path('+repr(path)+').read_text())')
 suffix='before'
exec(prefix)
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=32
for ob in bpy.data.objects:
 if ob.type=='MESH':
  for p in ob.data.polygons:p.use_smooth=False
cam.data.lens=22
# Eye between the passenger ceiling and outer roof, facing down the train.
render('v13_plenum_'+suffix+'.png',(0,13.0,3.09),(0,3.0,3.09),(1200,800))
render('v13_tail_plenum_'+suffix+'.png',(0,-13.0,3.09),(0,-3.0,3.09),(1200,800))
render('v13_middle_plenum_'+suffix+'.png',(0,3.8,3.09),(0,-4.8,3.09),(1200,800))
if suffix=='after':
 render('v13_exterior.png',(19,25,9),(0,0,1.65),(1400,800),35)
