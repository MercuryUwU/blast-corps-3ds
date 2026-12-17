# Software-render the spinning banner mesh from the HOME Menu banner camera -> GIF.
import sys, math, numpy as np
from PIL import Image
which, out = sys.argv[1], sys.argv[2]
m = np.load(f'/tmp/w/out/{which}-mesh.npz')
pos, vn, f, cls, cols = m['pos'], m['vn'], m['f'], m['cls'], m['cols']
tilt, lift, period = float(m['tilt']), float(m['lift']), float(m['period'])
W, H = 400, 240; eye = np.array([0, 1, 44.786]); fy = 1/math.tan(math.radians(15))
def rotx(a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def roty(a): c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
Ld = np.array([0.3, 0.6, 1.0]); Ld /= np.linalg.norm(Ld)
CULL = float(sys.argv[3]) if len(sys.argv) > 3 else 0
frames = []
nf = 24
for k in range(nf):
    R = rotx(tilt) @ roty(2*math.pi*k/nf)
    P = pos @ R.T + [0, lift, 0]; N = vn @ R.T
    c = P - eye; z = -c[:,2]
    sx = W/2 + c[:,0]/z*fy*H/2; sy = H/2 - c[:,1]/z*fy*H/2
    img = np.zeros((H, W, 3)); img[:] = [0.85, 0.88, 0.92]; zb = np.full((H, W), 1e9)
    for t, ci in zip(f, cls):
        xs, ys, zs = sx[t], sy[t], z[t]
        x0, x1 = int(max(0, xs.min())), int(min(W-1, xs.max())+1)
        y0, y1 = int(max(0, ys.min())), int(min(H-1, ys.max())+1)
        if x1 <= x0 or y1 <= y0: continue
        gy, gx = np.mgrid[y0:y1, x0:x1] + 0.5
        d = (ys[1]-ys[2])*(xs[0]-xs[2]) + (xs[2]-xs[1])*(ys[0]-ys[2])
        if abs(d) < 1e-9: continue
        if CULL * d < 0: continue
        a = ((ys[1]-ys[2])*(gx-xs[2]) + (xs[2]-xs[1])*(gy-ys[2]))/d
        b = ((ys[2]-ys[0])*(gx-xs[2]) + (xs[0]-xs[2])*(gy-ys[2]))/d
        cc = 1-a-b; ins = (a >= 0) & (b >= 0) & (cc >= 0)
        zz = a*zs[0] + b*zs[1] + cc*zs[2]
        nrm = a[...,None]*N[t[0]] + b[...,None]*N[t[1]] + cc[...,None]*N[t[2]]
        nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9
        sub = zb[y0:y1, x0:x1]; upd = ins & (zz < sub)
        sh = 0.35 + 0.75*np.clip(nrm @ Ld, 0, 1)
        col = cols[ci][:3]*sh[...,None] + 0.25*np.clip(nrm @ Ld, 0, 1)[...,None]**30
        sub[upd] = zz[upd]; img[y0:y1, x0:x1][upd] = np.clip(col[upd], 0, 1)
    frames.append(Image.fromarray((img*255).astype(np.uint8)))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(period*1000/nf), loop=0)
Image.fromarray(np.hstack([np.array(frames[i]) for i in (0, 3, 6, 9)])).save(out.replace('.gif', '-strip.png'))
