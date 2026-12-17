import sys, math, numpy as np
sys.path.insert(0, '/tmp/icon/lib')
from PIL import Image, ImageFilter, ImageDraw, ImageChops
which, out = sys.argv[1], sys.argv[2]
V = lambda *a: np.array(a, float)
if which == 'bar':
    import bar_lib as L
    icon_cam = (V(2.3, 1.5, 5.3), V(0, 0.6, 0.15), 0.78)
    ban_cam  = (V(4.4, 1.5, 5.8), V(0, 0.62, 0.0), 0.62)
    bgA = ((120, 200, 255), (18, 70, 160))   # centre, edge
    outline = (40, 28, 0)
elif which == 'blast':
    import blast_lib as L
    icon_cam = (V(3.6, 2.4, 5.2), V(0.7, 1.0, 0), 0.75)
    ban_cam  = (V(3.8, 2.2, 5.6), V(0.7, 1.0, 0), 0.62)
    bgA = ((255, 150, 60), (120, 25, 10))
    outline = (30, 15, 0)
elif which == 'quest':
    import quest_lib as L
    icon_cam = (V(0.6, 0.3, 6.0), V(0, 0.05, 0), 0.8)
    ban_cam  = (V(0.6, 0.3, 6.2), V(0, -0.05, 0), 0.7)
    bgA = ((90, 60, 150), (12, 10, 40))
    outline = (15, 8, 30)
else:
    import ogre_lib as L
    L.SW_ANG = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    icon_cam = (V(1.2, 0.45, 6.0), V(0, -0.12, 0), 0.6)
    ban_cam  = (V(1.4, 0.4, 6.2), V(0, -0.12, 0), 0.6)
    bgA = ((70, 80, 140), (10, 12, 35))
    outline = (25, 10, 5)

def crop(im):
    return im.crop(im.getchannel('A').getbbox())

def with_outline(im, px):
    a = im.getchannel('A')
    grown = a.filter(ImageFilter.MaxFilter(px*2+1)).filter(ImageFilter.GaussianBlur(px*0.35))
    o = Image.new('RGBA', im.size, outline + (0,)); o.putalpha(grown)
    o.alpha_composite(im); return o

def radial(sz, c0, c1, cy=0.45):
    w, h = sz
    y, x = np.mgrid[0:h, 0:w]
    r = np.clip(np.hypot((x - w/2)/w, (y - h*cy)/h) / 0.75, 0, 1)[..., None] ** 1.2
    c = np.array(c0)*(1-r) + np.array(c1)*r
    return Image.fromarray(c.astype(np.uint8), 'RGB').convert('RGBA')

def place(subj, W, H, pad, ground_shadow):
    s = min((W - 2*pad[0]) / subj.width, (H - 2*pad[1]) / subj.height)
    subj = subj.resize((round(subj.width*s), round(subj.height*s)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x, y = (W - subj.width)//2, (H - subj.height)//2
    if ground_shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((x + subj.width*0.06, y + subj.height*0.80, x + subj.width*0.94, y + subj.height*1.02), fill=(0, 0, 0, 120))
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(W/40)))
    else:   # soft drop shadow for emblem
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a = Image.new('L', subj.size, 0); a.paste(subj.getchannel('A'))
        blk = Image.new('RGBA', subj.size, (0, 0, 0, 150)); blk.putalpha(a.point(lambda v: v*150//255))
        sh.alpha_composite(blk, (x + W//60, y + W//40)); layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(W/50)))
    layer.alpha_composite(subj, (x, y)); return layer

S = 8   # supersample factor for the icon
# ---------------- icon (48x48, SMDH has no alpha) ----------------
raw = crop(L.render(768, 768, *icon_cam))
raw = with_outline(raw, 10)
big = 48*S
lay = place(raw, big, big, (2*S, 2*S if which in ('bar', 'blast') else 1.5*S), which in ('bar', 'blast'))
for variant, bg in (('A', radial((big, big), *bgA)), ('B', Image.new('RGBA', (big, big), (235, 238, 242, 255)))):
    b = bg.copy(); b.alpha_composite(lay)
    ic = b.convert('RGB').resize((48, 48), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.6, 35, 2))
    ic.save(f"{out}/{which}-icon{variant}.png")
    b.convert('RGB').resize((256, 256), Image.LANCZOS).save(f"{out}/{which}-icon{variant}-large.png")
# ---------------- banner (256x128, alpha) ----------------
rawb = crop(L.render(1600, 800, *ban_cam))
rawb = with_outline(rawb, 6)
bl = place(rawb, 1024, 512, (60, 22) if which in ('bar', 'blast') else (300, 10), which in ('bar', 'blast'))
bl.resize((256, 128), Image.LANCZOS).save(f"{out}/{which}-banner.png")
