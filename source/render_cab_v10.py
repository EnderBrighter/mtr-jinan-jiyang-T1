# Targeted preview of the v10 cab, using the established scene and materials.
from pathlib import Path
exec((Path(__file__).parent/'render.py').read_text(encoding='utf-8').split("render('v8_exterior.png'")[0])
for z in [-14,14,16,-16]:
 bpy.ops.object.light_add(type='AREA',location=(0,z,2.73));li=bpy.context.object;li.data.energy=95;li.data.size=1.6
cam.data.lens=24
render('v10_cab_partition_01.png',(0,12.8,1.85),(0,15.3,1.40),(1400,1100))
render('v10_cab_partition_03.png',(0,-12.8,1.85),(0,-15.3,1.40),(1400,1100))
render('v10_cab_step.png',(.55,13.4,1.75),(0,14.95,.90),(1400,1100))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'source/jiyang_sfy08_v10.blend'))
