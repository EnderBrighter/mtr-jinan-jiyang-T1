"""Check the exported cab roof return with backface culling, in both car poses."""
import pathlib
import numpy as np

R = pathlib.Path(__file__).resolve().parents[1]

def check():
    counts = {}
    for name, pose in [('mc', 1), ('mc_tail', -1)]:
        vertices, triangles = [], []
        group = None
        for line in (R / f'assets/mtr/jiyang/models/{name}.obj').read_text().splitlines():
            if line.startswith('v '):
                vertices.append([float(v) for v in line[2:].split()])
            elif line.startswith('g '):
                group = line[2:]
            elif line.startswith('f ') and group == 'interior':
                triangles.append([vertices[int(v.split('/')[0])-1] for v in line[2:].split()])
        triangles = np.asarray(triangles) * [pose, 1, pose]
        a = triangles[:, 0]
        e1, e2 = triangles[:, 1]-a, triangles[:, 2]-a
        def hit(eye, direction):
            h = np.cross(direction, e2)
            det = np.einsum('ij,ij->i', e1, h)
            inv = np.divide(1, det, out=np.zeros_like(det), where=det>1e-9)
            s = np.asarray(eye)-a
            u = np.einsum('ij,ij->i', s, h)*inv
            q = np.cross(s, e1)
            v = q@direction*inv
            t = np.einsum('ij,ij->i', e2, q)*inv
            return np.any((det>1e-9)&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>.001)&(t<.9))
        xs = [1.12+.225*np.cos(i*np.pi/16) for i in range(8,-1,-1)]
        ys = [3.05+.225*np.sin(i*np.pi/16) for i in range(8,-1,-1)]
        count = 0
        for x in np.linspace(-1.32, 1.32, 45):
            top = float(np.interp(abs(x), xs, ys))-.055
            for y in np.linspace(2.98, top, 13):
                # Rearward from the high cab and forward from above the passenger ceiling.
                for z, direction in [(-4.1, 1), (-2.8, -1)]:
                    for lateral in [-.12, 0, .12]:
                        target = np.array([pose*x, y, pose*-3.45])
                        eye = np.array([pose*(x+lateral), y, pose*z])
                        ray = target-eye
                        ray /= np.linalg.norm(ray)
                        assert hit(eye, ray), ('open roof return', name, x, y, z, lateral)
                        count += 1
        counts[name] = count
    return {'status': 'PASS', 'culledSightlines': counts, 'gameTest': 'not performed'}

if __name__ == '__main__':
    print(check())
