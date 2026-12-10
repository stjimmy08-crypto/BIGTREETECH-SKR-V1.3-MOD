"""Convierte los iconos del tema Unified Material al estilo HUD (petróleo + cian + ámbar)."""
import os, sys, colorsys
from collections import Counter
from PIL import Image, ImageDraw
SRC, OUT = sys.argv[1], sys.argv[2]
BG = (5, 8, 15)            # fondo de la pantalla
FILL1, FILL2 = (12, 70, 88), (7, 30, 41)   # degradado azul petróleo
SHADOW = (3, 14, 20)
CY, AM, WH = (28, 200, 255), (255, 158, 0), (216, 246, 255)
AMBER = {"stop", "shut_down", "disconnect", "leveling_off", "cooldown", "eeprom_reset", "reset_value"}
KEEP_HUE = {"rgb_red", "rgb_green", "rgb_blue", "rgb_white", "rgb_off"}
SKIP = {"logo"}

def mix(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def lum(p): return .299 * p[0] + .587 * p[1] + .114 * p[2]

def frame_mask(w, h, cut, inset=0, s=4):
    W, H, c, k = w * s, h * s, cut * s, inset * s
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(c + k, k), (W - 1 - k, k), (W - 1 - k, H - 1 - c - k), (W - 1 - c - k, H - 1 - k), (k, H - 1 - k), (k, c + k)], fill=255)
    return m.resize((w, h), Image.LANCZOS)

def recolor(im, name, box=None):
    """Recolorea la región box (x0,y0,x1,y1) de im tomando su color dominante como fondo."""
    px = im.load(); x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    B = Counter(px[x, y] for x in range(x0, x1) for y in range(y0, y1)).most_common(1)[0][0]
    glyph = AM if name in AMBER else CY
    hb = colorsys.rgb_to_hsv(*[c / 255 for c in B])
    out = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            p = px[x, y]
            t = ((x - x0) + (y - y0)) / ((x1 - x0) + (y1 - y0))
            base = mix(FILL1, FILL2, t)
            # cuánto se acerca al blanco desde el fondo (antialias del símbolo)
            num = [(p[i] - B[i]) / (255 - B[i]) for i in range(3) if 255 - B[i] > 25]
            a = max(0.0, min(1.0, sum(num) / len(num))) if num else 0.0
            hp = colorsys.rgb_to_hsv(*[c / 255 for c in p])
            if name in KEEP_HUE and hp[1] > .45 and (hb[1] < .2 or abs(hp[0] - hb[0]) > .04):
                out[(x, y)] = p; continue
            if a > .04 and lum(p) >= lum(B):
                out[(x, y)] = mix(base, glyph, a)
            elif lum(p) < lum(B) - 6:
                d = min(1.0, (lum(B) - lum(p)) / max(lum(B), 1))
                out[(x, y)] = mix(base, SHADOW, min(1.0, d * 1.6))
            else:
                out[(x, y)] = base
    for (x, y), c in out.items(): px[x, y] = c

def frame(im, name, cut=12):
    w, h = im.size
    edge = AM if name in AMBER else CY
    m_out, m_in = frame_mask(w, h, cut), frame_mask(w, h, cut, inset=1.6)
    bg = Image.new("RGB", (w, h), BG)
    res = Image.composite(im, bg, m_out)
    ring = Image.new("RGB", (w, h), edge)
    ring_mask = Image.eval(Image.merge("L", [m_out]), lambda v: v)
    # anillo = exterior menos interior
    rm = Image.new("L", (w, h)); po, pi, pr = m_out.load(), m_in.load(), rm.load()
    for y in range(h):
        for x in range(w): pr[x, y] = max(0, po[x, y] - pi[x, y])
    res = Image.composite(ring, res, rm)
    return res

done = 0
for f in sorted(os.listdir(SRC)):
    if not f.endswith(".png"): continue
    n = f[:-4]; im = Image.open(os.path.join(SRC, f)).convert("RGB")
    if n in SKIP: im.save(os.path.join(OUT, f)); continue
    if n.startswith("printing_"):
        w, h = im.size; recolor(im, n, (0, 0, h, h))
        dr = ImageDraw.Draw(im)
        for x in range(h, w):
            t = (x - h) / (w - h); dr.line([(x, 0), (x, h - 1)], fill=mix((9, 38, 50), (7, 22, 32), t))
        im = frame(im, n, cut=8)
    else:
        orig = im.copy(); recolor(im, n)
        if n.startswith("status_") or n == "infobox":
            # franjas blancas de lectura -> franja oscura con borde cian
            op, dr = orig.load(), ImageDraw.Draw(im); top = None
            for y in range(im.height):
                if sum(1 for x in range(im.width) if op[x, y] == (255, 255, 255)) > .8 * im.width:
                    dr.line([(0, y), (im.width - 1, y)], fill=(9, 40, 54)); top = y if top is None else top
            if top is not None: dr.line([(0, top), (im.width - 1, top)], fill=CY)
        im = frame(im, n, cut=14 if im.width >= 95 else 10)
    im.save(os.path.join(OUT, f), optimize=True); done += 1
print(done, "iconos convertidos")
