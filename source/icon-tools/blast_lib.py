# SDF ray-marcher: an original yellow demolition bulldozer (big push blade,
# cab, tracks) ramming through flying red bricks, for the Blast Corps 3DS
# icon and banner. Same renderer layout as quest_lib (render(W, H, eye,
# target, fov) -> RGBA image).
import numpy as np
from PIL import Image

def length(v): return np.sqrt((v*v).sum(-1))
def V(*a): return np.array(a, float)
def sph(p, c, r): return length(p - c) - r
def cap(p, a, b, r):
    pa = p - a; ba = b - a
    h = np.clip((pa*ba).sum(-1) / (ba*ba).sum(), 0, 1)
    return length(pa - ba*h[...,None]) - r
def rbox(p, c, b, r):
    q = np.abs(p - c) - (b - r)
    return length(np.maximum(q, 0)) + np.minimum(np.max(q, -1), 0) - r
def roty(p, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c*p[...,0] + s*p[...,2], p[...,1], -s*p[...,0] + c*p[...,2]], -1)
def rotz(p, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c*p[...,0] - s*p[...,1], s*p[...,0] + c*p[...,1], p[...,2]], -1)
def cyl_z(p, c, r, h):
    q = p - c
    d = np.stack([np.sqrt(q[...,0]**2 + q[...,1]**2) - r, np.abs(q[...,2]) - h], -1)
    return np.minimum(np.max(d, -1), 0) + length(np.maximum(d, 0))

# The dozer faces +x. Bricks fly off the blade toward +x / up.
BRICKS = [(V(2.15, 1.55, 0.55), 0.5, 0.3), (V(2.55, 0.85, -0.45), -0.4, 0.7), (V(1.95, 2.25, -0.3), 0.9, -0.4),
          (V(2.7, 1.9, 0.25), -0.8, 1.1), (V(2.35, 0.35, 0.75), 0.2, -0.9)]
BRICK_B = V(0.26, 0.13, 0.13)

def body(p):
    hull = rbox(p, V(-0.15, 0.55, 0), V(0.95, 0.38, 0.62), 0.08)
    hood = rbox(p, V(0.45, 0.95, 0), V(0.45, 0.12, 0.5), 0.06)
    cab = rbox(p, V(-0.55, 1.3, 0), V(0.42, 0.45, 0.5), 0.07)
    arms = np.minimum(cap(p, V(0.6, 0.55, 0.55), V(1.35, 0.75, 0.55), 0.08), cap(p, V(0.6, 0.55, -0.55), V(1.35, 0.75, -0.55), 0.08))
    return np.minimum(np.minimum(hull, hood), np.minimum(cab, arms))
def glass(p):
    front = rbox(p, V(-0.14, 1.38, 0), V(0.04, 0.27, 0.4), 0.03)
    side = rbox(p, V(-0.55, 1.38, 0), V(0.3, 0.27, 0.53), 0.03)
    return np.minimum(front, side)
def steel(p):
    # The push blade: a curved plate (a slab bent round a cylinder) with a
    # cutting edge, plus the tracks and the exhaust stack.
    q = p - V(1.55, 0.75, 0)
    curve = np.abs(np.sqrt((q[...,0] + 0.9)**2 + q[...,1]**2) - 0.9) - 0.07
    blade = np.maximum(np.maximum(curve, np.abs(q[...,2]) - 1.05), np.maximum(np.abs(q[...,1]) - 0.72, -q[...,0] - 0.4))
    track = np.minimum(rbox(p, V(-0.1, 0.22, 0.72), V(1.05, 0.24, 0.2), 0.2), rbox(p, V(-0.1, 0.22, -0.72), V(1.05, 0.24, 0.2), 0.2))
    stack = cap(p, V(0.35, 1.0, -0.3), V(0.35, 1.55, -0.3), 0.06)
    return np.minimum(np.minimum(blade, track), stack)
def stripes(p):
    # Black-and-yellow hazard bars on the blade's face: a thin skin over it.
    q = p - V(1.55, 0.75, 0)
    curve = np.abs(np.sqrt((q[...,0] + 0.9)**2 + q[...,1]**2) - 0.9) - 0.075
    face = np.maximum(np.maximum(curve, np.abs(q[...,2]) - 1.0), np.abs(q[...,1] + 0.5) - 0.14)
    return np.maximum(face, -q[...,0] + 0.05)
def wheels(p):
    d = 1e9
    for x in (-0.85, -0.3, 0.25, 0.8):
        for z in (0.72, -0.72):
            d = np.minimum(d, cyl_z(p, V(x, 0.22, z), 0.17, 0.23))
    return d
def bricks(p):
    d = 1e9
    for c, a, b in BRICKS:
        q = rotz(roty(p - c, a), b)
        d = np.minimum(d, rbox(q, V(0, 0, 0), BRICK_B, 0.025))
    return d

PARTS = [('Paint', body), ('Steel', steel), ('Glass', glass), ('Hazard', stripes), ('Hub', wheels), ('Brick', bricks)]

def scene(p):
    ds = [fn(p) for _, fn in PARTS]
    d = ds[0]; mat = np.ones(d.shape, int)
    for i, di in enumerate(ds[1:], start=2):
        mat = np.where(di < d, i, mat); d = np.minimum(d, di)
    return d, mat
def normal(p):
    e = 1e-3; n = np.zeros_like(p)
    for i in range(3):
        o = np.zeros(3); o[i] = e
        n[...,i] = scene(p + o)[0] - scene(p - o)[0]
    return n / np.maximum(length(n)[...,None], 1e-9)

def render(W, H, eye, target, fov):
    f = target - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    ys, xs = np.mgrid[0:H, 0:W]
    sx = (xs + 0.5 - W/2) / H * fov; sy = -(ys + 0.5 - H/2) / H * fov
    rd = f + sx[...,None]*r + sy[...,None]*u; rd /= length(rd)[...,None]
    ro = np.broadcast_to(eye, rd.shape).copy()
    t = np.zeros((H, W)); hit = np.zeros((H, W), bool)
    for _ in range(140):
        p = ro + rd*t[...,None]; d, _m = scene(p)
        hit |= d < 1e-3; t = np.where(hit, t, t + d*0.85); t = np.minimum(t, 30)
    p = ro + rd*t[...,None]; _, mat = scene(p); n = normal(p)
    L = np.array([-0.35, 0.8, 0.55]); L /= np.linalg.norm(L)
    diff = np.clip((n*L).sum(-1), 0, 1)[...,None]
    v = -rd; hv = L + v; hv /= length(hv)[...,None]
    nh = np.clip((n*hv).sum(-1), 0, 1)[...,None]
    ndv = np.clip((n*v).sum(-1), 0, 1)[...,None]
    fres = 0.04 + 0.96*(1 - ndv)**5
    amb = 0.28 + 0.12*n[...,1:2]
    paint = V(1.0, 0.72, 0.05)*(amb + 0.85*diff) + nh**40*0.55 + fres*0.15
    steel = V(0.42, 0.44, 0.48)*(amb + 0.8*diff) + nh**30*0.5 + fres*0.25
    glass = V(0.2, 0.45, 0.7)*(0.35 + 0.4*diff) + nh**80*1.0 + fres*0.6
    # Hazard bars: diagonal black/yellow bands along the blade's width.
    band = (np.floor((p[...,2] + p[...,1]) * 3.2) % 2 == 0)[...,None]
    hazard = np.where(band, V(1.0, 0.8, 0.05), V(0.06, 0.06, 0.06))*(amb + 0.85*diff) + nh**40*0.4
    hub = V(0.15, 0.15, 0.16)*(amb + 0.7*diff) + nh**20*0.2
    brick = V(0.72, 0.2, 0.12)*(amb + 0.85*diff) + nh**15*0.12
    cols = [paint, steel, glass, hazard, hub, brick]
    col = cols[0]
    for i, c in enumerate(cols[1:], start=2):
        col = np.where(mat[...,None] == i, c, col)
    col = np.clip(col, 0, 1) ** (1/1.4)
    rgba = np.concatenate([col, hit[...,None].astype(float)], -1)
    return Image.fromarray((rgba*255).astype(np.uint8), 'RGBA')
