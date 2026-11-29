"""Verify real exported reverse faces, UVs and culled roof-plenum sightlines."""
import json, pathlib
from collections import Counter
import numpy as np
R = pathlib.Path(__file__).resolve().parents[1]

def read_obj(text):
    vs, uvs, ns, out = [], [], [], []
    group = None
    for line in text.splitlines():
        fields=line.split()
        if not fields:continue
        if fields[0]=='v':vs.append(list(map(float,fields[1:])))
        elif fields[0]=='vt':uvs.append(list(map(float,fields[1:])))
        elif fields[0]=='vn':ns.append(list(map(float,fields[1:])))
        elif fields[0]=='g':group=fields[1]
        elif fields[0]=='f':
            ids=[list(map(int,t.split('/'))) for t in fields[1:]]
            out.append((group,np.array([vs[i-1] for i,_,_ in ids]),
                        np.array([uvs[j-1] for _,j,_ in ids]),np.array([ns[k-1] for _,_,k in ids])))
    return out

def key(g,vs,uv):
    pts=[tuple(f'{q:.6f}' for q in v)+tuple(f'{q:.7f}' for q in t) for v,t in zip(vs,uv)]
    return g,min(tuple(pts[i:]+pts[:i]) for i in range(len(pts)))

def roof_rays(faces, start, pose=1):
    tri=np.array([v for g,v,_,_ in faces if g in ('shell','cab_roof') and np.min(v[:,1])>=2.96])
    tri*=np.array([pose,1,pose])
    a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a
    count=miss=0
    for z in np.linspace(start+.45,5.30,13):
        for y in [3.065,3.12,3.20,3.24]:
            for side in [-1,1]:
                for dz in [-.25,0,.25]:
                    for inside in [True,False]:
                        eye=np.array([0 if inside else side*1.65,y,z])*[pose,1,pose]
                        ray=np.array([side if inside else -side,0,dz])*[pose,1,pose]
                        ray=ray/np.linalg.norm(ray)
                        h=np.cross(ray,e2);det=np.einsum('ij,ij->i',e1,h)
                        inv=np.divide(1,det,out=np.zeros_like(det),where=det>1e-9)
                        s=eye-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1)
                        v=q@ray*inv;t=np.einsum('ij,ij->i',e2,q)*inv
                        hit=np.any((det>1e-9)&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>1e-5)&(t<1.8))
                        miss+=not hit;count+=1
    return {'rays':count,'misses':int(miss)}

def check():
    data=json.loads((R/'source/geometry.json').read_text())
    report={}
    for name,source,start,pose in [('mc','mc',-3.45,1),('mc_tail','mc',-3.45,-1),('mp','mp',-5.75,1),('bogie','bogie',0,1)]:
        faces=read_obj((R/f'assets/mtr/jiyang/models/{name}.obj').read_text())
        exported=Counter(key(g,v,uv) for g,v,uv,_ in faces)
        verified=0;by_group=Counter()
        for g,fs in data[source].items():
            for f in fs:
                if not f.get('twoSided'):continue
                assert not g.startswith('door_') and g not in ('glazing','cab_glass')
                v=f['v'];uv=f['uv']
                # The exporter intentionally omits zero-area source polygons.
                if np.linalg.norm(np.cross(np.subtract(v[1],v[0]),np.subtract(v[2],v[0])))<1e-10:continue
                for j in range(1,len(v)-1):
                    for ids in [(0,j,j+1),(0,j+1,j)]:
                        assert exported[key(g,[v[k] for k in ids],[uv[k] for k in ids])]>0,(name,g,ids)
                    verified+=1
                by_group[g]+=1
        report[name]={'verifiedTrianglePairs':verified,'sheetPolygonsByGroup':dict(by_group),'triangles':len(faces)}
        if name!='bogie':
            rays=roof_rays(faces,start,pose)
            assert rays['misses']==0,(name,rays)
            report[name]['plenumSightlines']=rays
    return report

if __name__=='__main__':print(json.dumps(check(),indent=2))
