"""Find open sheet components; keep closed solids and translucent surfaces unchanged."""
from collections import defaultdict, Counter

def mark_sheets(groups):
    faces = [(g, f) for g, fs in groups.items() for f in fs
             if not g.startswith('door_') and g not in ('glazing', 'cab_glass')]
    parent = list(range(len(faces)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    edges = defaultdict(list)
    def point(v):return tuple(round(x, 6) for x in v)
    for i, (_, f) in enumerate(faces):
        vs = [point(v) for v in f['v']]
        for a, b in zip(vs, vs[1:]+vs[:1]):
            if a != b:edges[tuple(sorted((a, b)))].append(i)
    for ids in edges.values():
        for i in ids[1:]:parent[root(i)] = root(ids[0])
    open_roots = {root(ids[0]) for ids in edges.values() if len(ids) != 2}
    # Existing two-sided decals have a reverse polygon already. Avoid duplicates.
    signatures = defaultdict(set)
    def key(vs):
        return min(tuple(vs[i:]+vs[:i]) for i in range(len(vs)))
    for g, f in faces:signatures[g].add(key([point(v) for v in f['v']]))
    counts = Counter()
    for i, (g, f) in enumerate(faces):
        vs = [point(v) for v in f['v']]
        if root(i) in open_roots and key(vs[::-1]) not in signatures[g]:
            f['twoSided'] = True
            counts[g] += 1
    return dict(counts)

def expanded_faces(fs):
    for f in fs:
        yield f
        if f.get('twoSided'):
            # Retain the first vertex so both sides use the SAME triangle fan.
            rev = dict(f)
            rev['_backSide'] = True
            for key in ('v', 'uv'):rev[key] = f[key][:1]+f[key][:0:-1]
            yield rev

if __name__ == '__main__':
    import json, pathlib
    data=json.loads((pathlib.Path(__file__).parent/'geometry.json').read_text())
    for name, groups in data.items():print(name, mark_sheets(groups))
