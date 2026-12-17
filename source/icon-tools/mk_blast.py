# Build a spinning banner glTF from the Blast Corps icon SDF (blast_lib).
import sys, json, struct, math, numpy as np
sys.path.insert(0, '/tmp/icon/lib')
from skimage.measure import marching_cubes
import fast_simplification as fs
which, out = sys.argv[1], sys.argv[2]
V = lambda *a: np.array(a, float)
import blast_lib as L
lo, hi, res = V(-1.35, -0.1, -1.25), V(3.1, 2.6, 1.25), 0.025
center = V(0.85, 1.1, 0); scale = 4.2; tilt = 0.25; period = 5.0; lift = 0.0
parts = [('Paint', L.body, (1.0, 0.72, 0.05, 1), 0.35, 900), ('Steel', L.steel, (0.42, 0.44, 0.48, 1), 0.3, 900),
         ('Glass', L.glass, (0.2, 0.45, 0.7, 1), 0.1, 200),
         ('Hub', L.wheels, (0.15, 0.15, 0.16, 1), 0.5, 500), ('Brick', L.bricks, (0.72, 0.2, 0.12, 1), 0.7, 250)]
SW = []
def blade_mesh(*a): raise RuntimeError
meshes = []
def grad(fn, p):
    e = 1e-3; n = np.zeros_like(p)
    for i in range(3):
        o = np.zeros(3); o[i] = e
        n[:, i] = fn(p + o) - fn(p - o)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
ax = [np.arange(lo[i], hi[i] + res, res) for i in range(3)]
G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
for nm, fn, col, rough, budget in parts:
    if fn is None:
        Ps, VNs, Fs = [], [], []
        for a_, o_, s_ in SW:
            P_, VN_, F_ = blade_mesh(a_, o_, s_); Fs.append(F_ + sum(len(x) for x in Ps)); Ps.append(P_); VNs.append(VN_)
        P, VN, F = np.concatenate(Ps), np.concatenate(VNs), np.concatenate(Fs)
        meshes.append((nm, col, rough, P, VN, F)); print(nm, 'analytic', len(F)); continue
    D = np.concatenate([fn(G[i:i+8]) for i in range(0, G.shape[0], 8)], 0)
    verts, faces, _, _ = marching_cubes(D, 0.0, spacing=(res, res, res))
    verts = verts + lo
    verts, inv = np.unique(np.round(verts, 6), axis=0, return_inverse=True)
    faces = inv.reshape(-1)[faces]
    faces = faces[(faces[:,0] != faces[:,1]) & (faces[:,1] != faces[:,2]) & (faces[:,0] != faces[:,2])]
    v2, f2 = verts.astype(np.float64), faces.astype(np.int64)
    for _ in range(8):
        if len(f2) <= budget * 1.05: break
        v2, f2 = fs.simplify(v2, f2, target_count=budget, agg=8)
    v2 = v2.astype(float)
    fnrm = np.cross(v2[f2[:,1]] - v2[f2[:,0]], v2[f2[:,2]] - v2[f2[:,0]])
    if (np.einsum('ij,ij->i', fnrm, grad(fn, v2[f2].mean(1))) < 0).mean() > 0.5:
        f2 = f2[:, ::-1].copy()
    meshes.append((nm, col, rough, v2, grad(fn, v2), f2))
    print(nm, len(verts), '->', len(v2), 'verts', len(f2), 'tris')
# --- build glTF

bin_ = bytearray(); bviews = []; accs = []; prims = []
def add(data, target, comp, typ, count, mn=None, mx=None):
    while len(bin_) % 4: bin_.append(0)
    off = len(bin_); bin_.extend(data)
    bviews.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data), **({'target': target} if target else {})})
    a = {'bufferView': len(bviews)-1, 'componentType': comp, 'type': typ, 'count': count}
    if mn is not None: a['min'] = mn; a['max'] = mx
    accs.append(a); return len(accs) - 1
materials = []
allp, alln, allf, allc, cols = [], [], [], [], []
for nm, col, rough, v2, vn, f2 in meshes:
    p = ((v2 - center) * scale).astype(np.float32); n = vn.astype(np.float32)
    idx = f2.astype(np.uint16)
    pa = add(p.tobytes(), 34962, 5126, 'VEC3', len(p), p.min(0).tolist(), p.max(0).tolist())
    na = add(n.tobytes(), 34962, 5126, 'VEC3', len(n))
    ia = add(idx.tobytes(), 34963, 5123, 'SCALAR', idx.size)
    materials.append({'name': nm, 'pbrMetallicRoughness': {'baseColorFactor': list(col), 'metallicFactor': 0.0, 'roughnessFactor': rough}})
    prims.append({'attributes': {'POSITION': pa, 'NORMAL': na}, 'indices': ia, 'material': len(materials)-1})
    off = sum(len(a) for a in allp); allp.append(p); alln.append(n); allf.append(f2 + off); allc.append(np.full(len(f2), len(cols))); cols.append(col)
pos, vn, f2, cls = np.concatenate(allp), np.concatenate(alln), np.concatenate(allf), np.concatenate(allc)
# spin keys: 13 keys, 30 degrees apart (rewritten as plain Y-euler later)
N = 12
times = np.array([period * i / N for i in range(N + 1)], np.float32)
quats = np.array([[0, math.sin(math.pi * i / N), 0, math.cos(math.pi * i / N)] for i in range(N + 1)], np.float32)
ta = add(times.tobytes(), None, 5126, 'SCALAR', len(times), [0.0], [float(period)])
qa = add(quats.tobytes(), None, 5126, 'VEC4', len(quats))
tq = [math.sin(tilt/2), 0, 0, math.cos(tilt/2)]
g = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
     'nodes': [{'name': 'tilt', 'rotation': tq, 'translation': [0, lift, 0], 'children': [1]},
               {'name': 'spin', 'mesh': 0}],
     'meshes': [{'name': 'model', 'primitives': prims}], 'materials': materials,
     'animations': [{'name': 'spin', 'channels': [{'sampler': 0, 'target': {'node': 1, 'path': 'rotation'}}],
                     'samplers': [{'input': ta, 'output': qa, 'interpolation': 'LINEAR'}]}],
     'accessors': accs, 'bufferViews': bviews, 'buffers': [{'uri': which + '.bin', 'byteLength': len(bin_)}]}
open(f'{out}/{which}.bin', 'wb').write(bin_)
json.dump(g, open(f'{out}/{which}.gltf', 'w'), indent=1)
np.savez(f'{out}/{which}-mesh.npz', pos=pos, vn=vn, f=f2, cls=cls, cols=np.array(cols), tilt=tilt, lift=lift, period=period)
