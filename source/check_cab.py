"""Check v10 cab envelope and native FLOOR walking heights (not an in-game test)."""
import json,pathlib,math
R=pathlib.Path(__file__).resolve().parents[1]
def check():
 data=json.loads((R/'source/geometry.json').read_text(encoding='utf-8'))
 mc=data['mc']; panes=mc['cab_glass']
 assert len(panes)==3
 assert all(abs(v[2]+2.875)<1e-7 for p in panes for v in p['v'])
 assert all(v[0]<0 for v in panes[0]['v']) and all(v[0]>0 for v in panes[1]['v'])
 assert abs(sum(v[0] for v in panes[2]['v']))<1e-9
 assert abs(max(v[0] for v in panes[2]['v'])-min(v[0] for v in panes[2]['v'])-.646)<1e-9
 bb=json.loads((R/'assets/mtr/jiyang/models/mc_interaction.bbmodel').read_text(encoding='utf-8'))
 # MTR BlockbenchElement rounds extents to integer pixels, preserving the origin.
 # Convert its returned bounds back into the source geometry's local convention.
 floors=[]
 for e in bb['elements']:
  if e['name'] not in ('floor','floor_cab','floor_cab_step'):continue
  a,b=e['from'],e['to'];size=[math.floor(b[i]-a[i]+.5) for i in range(3)]
  floors.append((e['name'],-b[0]/16,(-b[0]+size[0])/16,-(a[2]+size[2])/16,-a[2]/16,.35+b[1]/16))
 assert len(floors)==3
 cab=next(f for f in floors if f[0]=='floor_cab')
 step=next(f for f in floors if f[0]=='floor_cab_step')
 assert abs(cab[5]-.71)<1e-8 and abs(step[5]-.53)<1e-8
 assert abs(cab[4]-step[3])<1e-8
 assert step[4]<=-2.5-.10  # Keep the passenger doorway clear.
 for f in data['bogie']['bogie']:
  for x,y,z in f['v']:
   if y<=.35:continue
   assert cab[1]<=x<=cab[2] and cab[3]<=z-3.8<=cab[4]
   assert y+.05<cab[5]
 # All four corners of a 0.6 m player remain supported on entry and exit.
 samples=[]
 for i in range(301):
  z=-2.1-i*.01;heights=[]
  for x in [-.3,.3]:
   for dz in [-.3,.3]:
    eligible=[f[5] for f in floors if f[1]<=x<=f[2] and f[3]<=z+dz<=f[4]]
    assert eligible,(x,z+dz)
    heights.append(max(eligible))
  samples.append(max(heights))
 assert {round(y,2) for y in samples}=={.35,.53,.71}
 assert all(-1e-8<=b-a<=.180001 for a,b in zip(samples,samples[1:]))
 assert all(-.180001<=b-a<=1e-8 for a,b in zip(samples[::-1],samples[-2::-1]))
 for suffix in ('','_reverse'):
  props=json.loads((R/f'assets/mtr/jiyang/properties/mc_interaction{suffix}.json').read_text(encoding='utf-8'))
  assert set(props['parts'][0]['names'])=={'floor','floor_cab','floor_cab_step'}
  assert props['parts'][0]['type']=='FLOOR'
  assert all(p['type'] in ('FLOOR','DOORWAY') for p in props['parts'])
  assert len([p for p in props['parts'] if p['type']=='DOORWAY'])==4
 # Upper floor and closed glass threshold meet; no old white wheel-pod lids remain.
 assert any(all(abs(v[1]-.71)<1e-8 for v in f['v']) for f in mc['cab_platform'])
 assert not any(f['c']=='lining' and all(abs(v[1]-.698)<1e-7 for v in f['v']) for f in mc['interior'])
 return {'status':'PASS: analytic native-floor bounds and 0.6 m player route; not game validation','floorHeightsM':[.35,.53,.71],'partitionZ':-2.875,'doorWidthM':.646,'glassPanes':3,'playerRouteSamples':len(samples)*2,'runningGearCovered':True,'doorwayClearanceM':round(-2.5-step[4],3)}
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))

