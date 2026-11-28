# Local QA for the cab upper-corner seam; uses the established vehicle scene.
from pathlib import Path
exec((Path(__file__).parent/'render.py').read_text(encoding='utf-8').split("render('v8_exterior.png'")[0])
for z in [-14,14,16,-16]:
 bpy.ops.object.light_add(type='AREA',location=(0,z,2.73));li=bpy.context.object;li.data.energy=95;li.data.size=1.6
cam.data.lens=32
render('v11_cab_corner_01.png',(.20,14.05,2.40),(.67,14.88,2.69),(1300,1000))
render('v11_cab_corner_03.png',(-.20,-14.05,2.40),(-.67,-14.88,2.69),(1300,1000))
cam.data.lens=24
render('v11_cab_partition.png',(0,12.8,1.85),(0,15.3,1.40),(1400,1100))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'source/jiyang_sfy08_v11.blend'))
