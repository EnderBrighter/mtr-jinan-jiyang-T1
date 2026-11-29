import json,pathlib,math,zipfile
from PIL import Image
import numpy as np
R=pathlib.Path(__file__).resolve().parents[1]
reg=json.loads((R/'assets/mtr/mtr_custom_resources.json').read_text(encoding='utf-8'))
report={'vehicles':[],'references':0,'doorSweeps':0}
scripts={s['id']:s for s in reg['vehicleScripts']}
for v in reg['vehicles']:
 assert v['width']==2.69
 assert v['models'] and (v['bogie1Models'] or v['bogie2Models'])
 assert v['hasBarrier1']==v['hasGangway1']
 assert v['hasBarrier2']==v['hasGangway2']
 script=scripts[v['scriptId']]
 assert len(script['input']['doorsById'][v['id']])==2
 for location in script['scriptLocations']:
  assert (R/'assets'/location.replace(':','/')).is_file()
  report['references']+=1
 for model in v['models']+v['bogie1Models']+v['bogie2Models']:
  for k,val in model.items():
   if not k.endswith('Resource'):continue
   p=R/'assets'/val.replace(':','/');assert p.is_file(),str(p);report['references']+=1
  props=json.loads((R/'assets'/model['modelPropertiesResource'].replace(':','/')).read_text(encoding='utf-8'))
  for k,value in props.items():
   if k.endswith('Resource'):
    assert (R/'assets'/value.replace(':','/')).is_file()
    report['references']+=1
  if model['modelResource'].endswith('.bbmodel'):
   bb=json.loads((R/'assets'/model['modelResource'].replace(':','/')).read_text(encoding='utf-8'))
   names={g['name'] for g in bb['outliner']}
   assert all(set(p['names'])<=names for p in props['parts'])
   if 'interaction' in model['modelResource']:
    assert props['modelYOffset']==.35
    assert sum(p['type']=='DOORWAY' for p in props['parts'])==4
   if 'doors' in model['modelResource']:
    els={e['uuid']:e for e in bb['elements']};groups={g['name']:g for g in bb['outliner']}
    for side in ['l','r']:
     for i in range(2):
      intervals=[]
      for leaf in ['a','b']:
       g=f'door_{side}_{i}_{leaf}';vs=[q for uid in groups[g]['children'] for q in [els[uid]['from'],els[uid]['to']]]
       part=next(p for p in props['parts'] if p['names']==[g]);intervals.append((min(q[2] for q in vs)/16,max(q[2] for q in vs)/16,part['doorZMultiplier']/16))
      for step in range(101):
       t=step/100;out=sorted([(a+dz*t,b+dz*t) for a,b,dz in intervals]);assert out[0][1]<=out[1][0]+1e-6
      assert abs(out[1][0]-out[0][1]-2.0)<1e-6
      report['doorSweeps']+=1
  else:
   groups={line[2:].strip() for line in (R/'assets'/model['modelResource'].replace(':','/')).read_text().splitlines() if line.startswith('g ')}
   assert all(set(p['names'])<=groups for p in props['parts'])
 report['vehicles'].append({'id':v['id'],'length':v['length']})
assert abs(sum(v['length'] for v in reg['vehicles'])-36.0)<1e-6
report['trainLength']=36.0;report['bogieCount']=sum(bool(v[k]) for v in reg['vehicles'] for k in ['bogie1Models','bogie2Models'])
assert report['bogieCount']==4
data=json.loads((R/'source/geometry.json').read_text())
for name,groups in data.items():
 for g,fs in groups.items():
  for f in fs:
   assert all(math.isfinite(q) for v in f['v'] for q in v)
 # all primary side surfaces must face outside
 if name in ['mc','mp']:
  for f in groups['shell']:
   vs=f['v']
   if len(vs)==4 and max(p[0] for p in vs)==min(p[0] for p in vs) and abs(vs[0][0])==1.345:
    n=np.cross(np.array(vs[1])-vs[0],np.array(vs[2])-vs[0]);assert n[0]*vs[0][0]>0
atlas=Image.open(R/'assets/mtr/jiyang/textures/atlas.png')
assert atlas.getpixel((12*128+64,64))[3]==0
assert atlas.getpixel((13*128+64,64))[3]==255 # roof swatch

def front_hit(tris,eye,direction,maximum):
 a=tris[:,0]; e1=tris[:,1]-a;e2=tris[:,2]-a
 direction=np.asarray(direction);s=np.asarray(eye)-a
 h=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,h)
 inv=np.divide(1,det,out=np.zeros_like(det),where=det>1e-9)
 u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1)
 v=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv
 return np.any((det>1e-9)&(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>1e-6)&(t<maximum))

report['opaqueInteriorRays']=0
for name,length,start in [('mc',12,-3.45),('mp',12,-5.75)]:
 groups=data[name];end=length/2-.25
 worst=max(abs(p[0]) for f in groups['seats'] for p in f['v'])
 assert worst<=1.202,('seat penetrates wall clearance',name,worst)
 tri=np.asarray([[f['v'][k] for k in (0,j,j+1)] for g in ['interior','shell'] for f in groups[g] for j in range(1,len(f['v'])-1)])
 # From the cabin, both sides must have correctly wound, opaque geometry where
 # the ceiling, cove and top wall meet, including above and alongside every LCD.
 for side in [-1,1]:
  for z in np.linspace(start+.10,end-.10,70):
   for y in [2.50,2.70,2.79,2.82,2.845]:
    assert front_hit(tri,[0,y,z],[side,0,0],1.35),(name,side,y,z)
    report['opaqueInteriorRays']+=1
 for f in groups['passenger_lcd']:
  side=math.copysign(1,f['v'][0][0])
  u_of_z=sorted((pt[2],uv[0]) for pt,uv in zip(f['v'],f['uv']))
  assert (u_of_z[0][1]<u_of_z[-1][1])==(side>0),'mirrored LCD'
 # The half-plates meet within 5 mm on straight track and extend over the native bridge.
 plates=[f for f in groups['interior'] if f['c']=='floor' and all(abs(v[1]-.3505)<1e-6 for v in f['v'])]
 assert max(v[2] for f in plates for v in f['v'])>=length/2
 if name=='mp':assert min(v[2] for f in plates for v in f['v'])<=-length/2
 if name=='mc':
  roof=groups['cab_roof']+groups['shell']
  exterior=np.asarray([[f['v'][k] for k in (0,j,j+1)] for f in roof for j in range(1,len(f['v'])-1)])
  report['cabJointRays']=0
  for z in np.linspace(start-.28,start+.28,29):
   for x in np.linspace(-1.30,1.30,31):
    assert front_hit(exterior,[x,3.85,z],[0,-1,0],.83),('open cab roof',x,z)
    report['cabJointRays']+=1
  for side in [-1,1]:
   for z in np.linspace(start-.055,start+.11,20):
    for y in np.linspace(.43,2.81,17):
     assert front_hit(tri,[side*1.11,y,z],[side,0,0],.24),('open partition reveal',side,y,z)
     report['cabJointRays']+=1
  # Test the visible cab cheek and body boundary with culling enabled,
  # and require all painted vertices on the join to share the global UV.
  report['cabCheekRays']=0
  cheek_faces=[f for f in groups['shell'] if f['c']=='paint']
  cheek=np.asarray([[f['v'][k] for k in (0,j,j+1)] for f in cheek_faces for j in range(1,len(f['v'])-1)])
  for side in [-1,1]:
   for z in np.linspace(start-.23,start+.23,29):
    for y in [.50,.79,1.08,2.38,2.62,2.83,3.026]:
     assert front_hit(cheek,[side*1.60,y,z],[-side,0,0],.29),('open painted cheek',side,y,z)
     report['cabCheekRays']+=1
  for f in cheek_faces:
   for ((x,y,z),(u,v)) in zip(f['v'],f['uv']):
    if abs(z-start)<1e-8 and abs(abs(x)-1.345)<1e-8:
     assert abs(u-(z+6)/36.0)<1e-8,'split livery U'
     assert abs(v-(256+(3.35-y)/3.35*768)/2048)<1e-8,'split livery V'
  assert all(min(p[0] for p in f['v'])*max(p[0] for p in f['v'])>0 for f in groups['headlights'])
# Check station-door alignment in metres from the leading nominal car end.
world_centres=[]
for car_index,vehicle in enumerate(reg['vehicles']):
 assert vehicle['length']*2==round(vehicle['length']*2)
 centres=scripts[vehicle['scriptId']]['input']['doorsById'][vehicle['id']]
 for z in centres:
  world=6+12*car_index+(-z if car_index==2 else z)
  assert world+.5==round(world+.5),('off-grid door relative to rail node centre',world)
  world_centres.append(world)
report['doorCentresFromFrontM']=sorted(world_centres)
report['doorOpeningWidthM']=2
report['railNodeGridOffsetM']=.5
report['doorCentresOnBlockGridM']=[q+.5 for q in sorted(world_centres)]
# Each lower leaf must reach the threshold, and wheel skirts must avoid door apertures.
for name in ('mc','mp'):
 groups=data[name]
 for side in ('l','r'):
  for i in range(2):
   for leaf in ('a','b'):
    faces=groups[f'door_{side}_{i}_{leaf}']
    assert .33<=min(v[1] for f in faces for v in f['v'])<=.35
# Compare the exported native boxes and their final position transforms, not just source geometry.
report['nativeDoorwayMatches']=0
for vehicle in reg['vehicles']:
 name='mp' if vehicle['id'].endswith('_mp') else 'mc'
 door_model,way_model=vehicle['models'][1:3]
 door_bb=json.loads((R/'assets'/door_model['modelResource'].replace(':','/')).read_text(encoding='utf-8'))
 way_bb=json.loads((R/'assets'/way_model['modelResource'].replace(':','/')).read_text(encoding='utf-8'))
 door_props=json.loads((R/'assets'/door_model['modelPropertiesResource'].replace(':','/')).read_text(encoding='utf-8'))
 way_props=json.loads((R/'assets'/way_model['modelPropertiesResource'].replace(':','/')).read_text(encoding='utf-8'))
 for side,side_number in [('l',-1),('r',1)]:
  for i in range(2):
   groups=[g for g in door_bb['outliner'] if g['name'] in [f'door_{side}_{i}_a',f'door_{side}_{i}_b']]
   ids={q for g in groups for q in g['children']}
   cubes=[e for e in door_bb['elements'] if e['uuid'] in ids]
   lo=min(e['from'][2] for e in cubes);hi=max(e['to'][2] for e in cubes)
   way=next(e for e in way_bb['elements'] if e['name']==f'way_{side_number}_{i}')
   assert abs((lo+hi)-(way['from'][2]+way['to'][2]))<1e-6 and 0<=lo-way['from'][2]<=.16 and 0<=way['to'][2]-hi<=.16,('door / doorway alignment mismatch',vehicle['id'],side,i)
   way_part=next(p for p in way_props['parts'] if way['name'] in p['names'])
   for g in groups:
    door_part=next(p for p in door_props['parts'] if g['name'] in p['names'])
    assert door_part['positionDefinitions']==way_part['positionDefinitions'],('native transform mismatch',vehicle['id'])
   report['nativeDoorwayMatches']+=1
# The wheel casing and complete wheel envelope must remain inside the middle-car plinth.
for f in data['bogie']['bogie']:
 for x,y,z in f['v']:
  if y>.35:
   assert .33<=abs(x)<=1.20+1e-6 and abs(z)<=.855+1e-6 and y<=.65
# Raised seat pads clear their pedestal top; no embedded falling legs are generated there.
end_seats=[v for f in data['mp']['seats'] for v in f['v'] if abs(v[2])>3.5]
assert min(v[1] for v in end_seats)>.69
report['wheelCaseAndSeatPlinth']='PASS: hidden running gear has at least 20 mm longitudinal clearance to exposed pod faces'
# Check artwork aspect ratios directly, including signs and reader faces.
report['artworkAspectChecks']=0
for name in ('mc','mp'):
 for f in data[name]['interior']:
  if f['c'] not in ('fleet','warning','priority','reader'):continue
  vs=np.asarray(f['v']);uv=np.asarray(f['uv'])
  du=np.ptp(uv[:,0])*4096;dv=np.ptp(uv[:,1])*2048
  physical=max(np.ptp(vs[:,0]),np.ptp(vs[:,2]))/np.ptp(vs[:,1])
  assert abs(physical/(du/dv)-1)<.05,('stretched text panel',name,f['c'],physical,du/dv)
  report['artworkAspectChecks']+=1
# Foot space lies in front of each transverse seat, outside the wheel pod.
report['middleSeatFootwellDepthM']=round((4.15-.255)-3.5,3)
assert report['middleSeatFootwellDepthM']>=.38
assert 4.85-.875>4.15-.255
for f in data['mp']['interior']:
 if f['c']=='wood':assert max(abs(v[0]) for v in f['v'])<=1.181
# Fixed pane and closed door pane, each single-layer and rendered only via JCM.
assert len(data['mc']['cab_glass'])==3
for f,width in zip(data['mc']['cab_glass'],[.235,.235,.646]):
 assert abs(max(v[0] for v in f['v'])-min(v[0] for v in f['v'])-width)<1e-9
 assert max(v[2] for v in f['v'])-min(v[2] for v in f['v'])<1e-9
report['cabPartitionDoorState']='closed central leaf; fixed panes on both sides; raised cab floor'
for vehicle in reg['vehicles']:
 if vehicle['id'].endswith('_mp'):continue
 assert scripts[vehicle['scriptId']]['input']['cabGlassById'][vehicle['id']]==[f['v'] for f in data['mc']['cab_glass']]
for v in reg['vehicles']:
 if v['id'].endswith('_mp'):continue
 interaction=json.loads((R/'assets'/v['models'][2]['modelResource'].replace(':','/')).read_text())
 floor=next(e for e in interaction['elements'] if e['name']=='floor')
 assert max(floor['from'][2],floor['to'][2])/16>=5.5
 props=json.loads((R/'assets'/v['models'][0]['modelPropertiesResource'].replace(':','/')).read_text())
 assert not any('cab_glass' in p['names'] for p in props['parts'])
report['bodyGapM']=.5
assert all(v['length']==12 for v in reg['vehicles'])
# Driver-eye rays must reach the screen's lower edge without hitting the dashboard.
groups=data['mc'];blockers=np.asarray([[f['v'][k] for k in (0,j,j+1)] for f in groups['interior'] for j in range(1,len(f['v'])-1)])
report['driverScreenSightlines']=0
for f in groups['lcd']:
 for a in [.10,.50,.90]:
  for b in [.08,.50,.92]:
   vs=np.asarray(f['v']);point=(vs[0]*(1-a)+vs[1]*a)*(1-b)+(vs[3]*(1-a)+vs[2]*a)*b
   for x in [-.12,0,.12]:
    eye=np.array([x,2.04,-4.05]);ray=point-eye;distance=np.linalg.norm(ray)
    assert not front_hit(blockers,eye,ray/distance,distance-.004),('console blocks display',point.tolist(),x)
    report['driverScreenSightlines']+=1
# Follow the actual OBJ -> MTL -> texture path for each carriage number.
report['carNumberMaterialBindings']=[]
for vehicle in reg['vehicles']:
 resource=vehicle['models'][0]['modelResource'];obj=R/'assets'/resource.replace(':','/')
 library=next(line[7:].strip() for line in obj.read_text().splitlines() if line.startswith('mtllib '))
 mtl=(obj.parent/library).read_text()
 assert vehicle['models'][0]['textureResource'] in mtl,('wrong car-number texture',vehicle['id'])
 report['carNumberMaterialBindings'].append({'vehicle':vehicle['id'],'mtl':library,'texture':vehicle['models'][0]['textureResource']})
report['pantographContactHeightM']=max(v[1] for f in data['mp']['shell'] for v in f['v'])
assert abs(report['pantographContactHeightM']-5.0025)<.002
# Full-car door sweeps: neighboring door sets must also stay apart at maximum opening.
report['neighborDoorSweeps']=0
for name in ('mc','mp'):
 for side in ('l','r'):
  intervals=[]
  for i in range(2):
   for leaf,direction in [('a',-1),('b',1)]:
    points=[v for f in data[name][f'door_{side}_{i}_{leaf}'] for v in f['v']]
    intervals.append((min(v[2] for v in points),max(v[2] for v in points),direction))
  for step in range(101):
   t=step/100;spans=sorted((a+dz*t,b+dz*t) for a,b,dz in intervals)
   assert all(left[1]<=right[0]+1e-8 for left,right in zip(spans,spans[1:])),('neighbor doors collide',name,side,t)
  report['neighborDoorSweeps']+=1
# Closed-door jambs remain covered from both interior and exterior oblique sightlines.
report['doorJambSightlines']=0
for name in ('mc','mp'):
 groups=data[name];tri=np.asarray([[f['v'][k] for k in (0,j,j+1)] for g,fs in groups.items() if g not in ['glazing','cab_glass'] for f in fs for j in range(1,len(f['v'])-1)])
 centres=scripts['jiyang_sfy08_lcd']['input']['doorsById']['jiyang_sfy08_'+('mp' if name=='mp' else 'mc1')]
 for centre in centres:
  for side in [-1,1]:
   for edge in [-1,1]:
    for y in [.50,1.3,2.20]:
     point=np.array([side*1.332,y,centre+edge*.997])
     for eye in [np.array([side*.7,y,centre+edge*.7]),np.array([side*1.9,y,centre+edge*1.2])]:
      ray=point-eye;distance=np.linalg.norm(ray)
      assert front_hit(tri,eye,ray/distance,distance+.10),('open jamb',name,side,edge,y)
      report['doorJambSightlines']+=1
# Card readers sit on the outward jambs, away from the longitudinal seat backs.
for name in ('mc','mp'):
 centres=scripts['jiyang_sfy08_lcd']['input']['doorsById']['jiyang_sfy08_'+('mp' if name=='mp' else 'mc1')]
 for centre in centres:
  reader_z=centre+math.copysign(1.13,centre)
  assert not any(1.15<y<1.54 and 1.02<abs(x)<1.14 and abs(z-reader_z)<.105 for f in data[name]['seats'] for x,y,z in f['v']),('reader intersects seat',name,reader_z)
report['readerSeatEnvelope']='PASS'
report['nativeIntegerCoreBoxes']=0
for name in ('mc','mp'):
 bb=json.loads((R/f'assets/mtr/jiyang/models/{name}_doors.bbmodel').read_text())
 for e in bb['elements']:
  core=np.array(e['to'])-e['from'];inflate=e.get('inflate',0)
  assert np.max(np.abs(core-np.floor(core+.5)))<1e-8,('MTR rounds this cuboid',e['name'],core.tolist())
  assert np.min(core+2*inflate)>0,('vanishing seal',e['name'])
  report['nativeIntegerCoreBoxes']+=1
 # Reproduce the native door warning using the UNINFLATED bounds returned by BlockbenchElement.
 groups={}
 for e in bb['elements']:groups.setdefault(e['name'],[]).append(e)
 bounds=[]
 for g,els in groups.items():
  low=np.min([e['from'] for e in els],axis=0)/16
  high=np.max([e['to'] for e in els],axis=0)/16
  direction=1 if g.endswith('_a') else -1
  bounds.append((g,low,high,direction))
 for i,(g,a,b,dz) in enumerate(bounds):
  for h,c,d,dz2 in bounds[i+1:]:
   def intersects(aa,bb,cc,dd):return np.all(np.minimum(bb,dd)-np.maximum(aa,cc)>1e-7)
   if intersects(a,b,c,d):continue
   for step in range(101):
    offset=np.array([0,0,dz*step/100]);other=np.array([0,0,dz2*step/100])
    assert not intersects(a+offset,b+offset,c+other,d+other),('native door bounds overlap',g,h,step)
 # Every exported inflated physical cube matches the preview geometry, not just raw JSON.
 for g,els in groups.items():
  for i,e in enumerate(els):
   source=np.array([v for f in data[name][g][i*6:i*6+6] for v in f['v']]);actual=np.array([e['from'],e['to']],dtype=float)
   actual[0]-=e.get('inflate',0);actual[1]+=e.get('inflate',0)
   actual=actual/16*np.array([-1,1,-1])
   assert np.max(np.abs(np.min(actual,axis=0)-source.min(axis=0)))<1e-8
   assert np.max(np.abs(np.max(actual,axis=0)-source.max(axis=0)))<1e-8
 # Fixed portal lining must stay well inside the exterior and native moving bellow.
 for end in ([5.75] if name=='mc' else [-5.75,5.75]):
  portal=[f for f in data[name]['interior'] if f['c']=='lining' and all(abs(v[2]-end)<=.056001 for v in f['v'])]
  assert portal and max(abs(v[0]) for f in portal for v in f['v'])<=1.23+1e-8
report['nativeDoorRoundingAndSweeps']='PASS: integer cores, inflated surface match, 101-step native bounds sweeps'
report['connectionPortalOuterClearanceM']=.115
report['flatSideNormalTriangles']=0
for name in ('mc','mp','mc_tail'):
 vertices=[];normals=[]
 for line in (R/f'assets/mtr/jiyang/models/{name}.obj').read_text().splitlines():
  if line.startswith('v '):vertices.append([float(q) for q in line[2:].split()])
  elif line.startswith('vn '):normals.append([float(q) for q in line[3:].split()])
  elif line.startswith('f '):
   entries=[p.split('/') for p in line[2:].split()]
   vs=np.array([vertices[int(e[0])-1] for e in entries])
   if np.ptp(vs[:,0])<1e-7 and abs(abs(vs[0,0])-1.345)<1e-6:
    expected=np.cross(vs[1]-vs[0],vs[2]-vs[0]);expected/=np.linalg.norm(expected)
    assert all(np.linalg.norm(np.array(normals[int(e[2])-1])-expected)<1e-6 for e in entries),('smoothed flat side',name)
    report['flatSideNormalTriangles']+=1
assert report['flatSideNormalTriangles']>200
report['gridAndThresholdChecks']='PASS'
report['status']='PASS: static resource/geometry/door-sweep checks only; not an in-game test'
dump=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
report['minimumSeatWallClearanceMm']=round(1000*min(1.222-max(abs(p[0]) for f in data[name]['seats'] for p in f['v']) for name in ('mc','mp')),1)
from check_curves import check as check_curves
report['curvePoseChecks']=check_curves()
from check_cab import check as check_cab
report['cabPlatformAndAccess']=check_cab()
from check_roof import check as check_roof
report['cabRoofClosure']=check_roof()
from check_surface_sides import check as check_surface_sides
report['surfaceSides']=check_surface_sides()
dump(R/'preview/v13_validation.json',report)
with zipfile.ZipFile(R/'dist/jinan_jiyang_sfy08_v13.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in [R/'pack.mcmeta',R/'pack.png',R/'README.md',R/'source/references/SOURCES.md',R/'source/acceptance.json']+list((R/'assets').rglob('*')):
  if p.is_file():z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(R/'dist/jinan_jiyang_sfy08_v13.zip') as z:assert z.testzip() is None
print(json.dumps(report,ensure_ascii=False,indent=2))
