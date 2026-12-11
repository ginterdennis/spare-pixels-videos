"""078 "Where do shooting stars come from?" (daily current-affairs explainer, made 11 Dec 2026 for Sat 12 Dec).

The Geminid meteor shower peaks the night of Sun Dec 13-14, 2026 (NASA, Dec 8): up to 120 an hour under a perfect
dark sky (EarthSky; NASA: 150 under perfect conditions, about one a minute from a truly dark site), the crescent Moon
sets around 9 PM. Unlike most showers (comets) the Geminids come from an asteroid, 3200 Phaethon (3.17 miles wide,
NASA), which passes the Sun within half of Mercury's distance (EarthSky, National Geographic); pieces broke off it.
Look: a VINTAGE STAR-ATLAS PRINT (brand/README.md: space -> vintage star-atlas print / paper planetarium, no glow):
cream rag paper with grain, navy engraving ink, a vermilion accent, a hand-tinted blue/ochre wash, engraved
coordinate grid and neatline border, star dots sized by brightness, meteors as tapered ink strokes. No glow anywhere.
Running number: SHOOTING STARS AN HOUR gauge (0 -> 120, max mark "UP TO 120"), rewinds to 0 at the loop seam.

    python3 render.py stills | big dir t... | part k n | concat n
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, prog, clamp01
from timing import T, A, END, S2, S2B, S3, S4, S4B, S5, S6, S7, T_BACK, words_abs

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
TAU = 2 * math.pi

# ---------------------------------------------------------------- palette: atlas paper + engraving inks
PAPER = (240, 231, 208)
PAPER2 = (228, 215, 186)
INK = (30, 40, 66)           # navy engraving ink
INK2 = (104, 106, 116)
FAINT = (170, 160, 140)
RED = (184, 56, 36)          # vermilion
OCHRE = (205, 150, 62)
SUNC = (232, 186, 92)
WASH = (150, 178, 202)       # hand-tinted blue
LAND = (156, 170, 112)
WHITE = (250, 245, 232)

SERIF_TF = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf")
_FC = {}


def sfont(size):
    k = round(size, 1)
    if k not in _FC:
        _FC[k] = skia.Font(SERIF_TF, k)
    return _FC[k]


def sw(s, size, tracking=0.0):
    return sfont(size).measureText(s) + tracking * size * max(0, len(s) - 1)


def ST(cv, s, x, y, size, rgb=INK, a=1.0, align="l", tracking=0.0):
    """Serif caps (Liberation Serif Bold, OFL) for the atlas titles."""
    if a <= 0:
        return sw(s, size, tracking)
    w = sw(s, size, tracking)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    f = sfont(size)
    if tracking == 0:
        cv.drawString(s, x0, y, f, paint(rgb, a))
    else:
        for ch in s:
            cv.drawString(ch, x0, y, f, paint(rgb, a))
            x0 += f.measureText(ch) + tracking * size
    return w


def LB(cv, s, x, y, size=30, rgb=INK, a=1.0, align="l"):
    """Small engraved labels: Oswald caps with tracking."""
    return text(cv, s, x, y, "Oswald-Bold", size, rgb, a, align, 0.06)


def win(t, t0, t1, fi=0.3, fo=0.3):
    if t < t0 - 1e-9 or t >= t1:
        return 0.0
    a = 1.0
    if fi > 0:
        a = min(a, (t - t0) / fi)
    if fo > 0:
        a = min(a, (t1 - t) / fo)
    return clamp01(a)


def pop(t, t0, d=0.35):
    u = clamp01((t - t0) / d)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2 if u > 0 else 0.0


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def zoom_about(cv, fx, fy, z):
    cv.save()
    cv.translate(fx, fy)
    cv.scale(z, z)
    cv.translate(-fx, -fy)


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def circ(cx, cy, r):
    p = skia.Path()
    p.addCircle(cx, cy, r)
    return p


def dashed(w, on=14, off=10, rgb=INK, a=1.0):
    p = paint(rgb, a, stroke=w)
    p.setPathEffect(skia.DashPathEffect.Make([on, off], 0))
    return p


# ---------------------------------------------------------------- paper texture (static -> exact loop)
def _img(arr):
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.ColorType.kRGBA_8888_ColorType)


def _grain():
    rng = np.random.default_rng(78)
    n = rng.normal(0, 1, (480, 270)).astype(np.float32)
    from scipy.ndimage import zoom as _z, gaussian_filter
    big = _z(n, 4, order=1)[:1920, :1080]
    fine = rng.normal(0, 1, (1920, 1080)).astype(np.float32)
    v = gaussian_filter(big, 3) * 0.6 + fine * 0.4
    v = (v - v.mean()) / (v.std() + 1e-6)
    a = np.clip(np.abs(v) * 9, 0, 24).astype(np.uint8)
    yy, xx = np.mgrid[0:1920, 0:1080]
    vig = (((xx - 540) / 540.0) ** 2 + ((yy - 960) / 960.0) ** 2)            # foxed, darker edges
    rgba = np.zeros((1920, 1080, 4), np.uint8)
    dark = v < 0
    rgba[..., 0] = np.where(dark, 110, 255)
    rgba[..., 1] = np.where(dark, 86, 250)
    rgba[..., 2] = np.where(dark, 50, 236)
    rgba[..., 3] = np.clip(a + np.clip(vig - 0.55, 0, 1) * 70 * dark, 0, 255).astype(np.uint8)
    return _img(rgba)


GRAIN = _grain()


def paper(cv):
    cv.drawPaint(paint(PAPER))


def neatline(cv, a=1.0):
    """The atlas plate border: double rule with degree ticks."""
    cv.drawRect(skia.Rect(28, 28, 1052, 1892), paint(INK, a * 0.85, stroke=5))
    cv.drawRect(skia.Rect(44, 44, 1036, 1876), paint(INK, a * 0.7, stroke=2))
    for k in range(0, 41):
        y = 44 + k * (1832 / 40)
        L = 12 if k % 5 == 0 else 6
        cv.drawLine(28, y, 28 + L + 16, y, paint(INK, a * 0.6, stroke=2))
        cv.drawLine(1052, y, 1036 - L, y, paint(INK, a * 0.6, stroke=2))
    for k in range(0, 23):
        x = 44 + k * (992 / 22)
        L = 12 if k % 5 == 0 else 6
        cv.drawLine(x, 28, x, 44 + L, paint(INK, a * 0.6, stroke=2))
        cv.drawLine(x, 1892, x, 1876 - L, paint(INK, a * 0.6, stroke=2))


# ---------------------------------------------------------------- the sky chart (screen coordinates at camera 1.0)
RAD = (770.0, 430.0)                     # the radiant, near Castor
GEM = [(752, 448), (842, 515), (700, 560), (640, 690), (606, 812), (548, 930), (788, 640), (734, 760), (694, 884),
       (626, 1000), (500, 1010), (890, 600)]
GEM_LINES = [(0, 2), (2, 3), (3, 4), (4, 5), (1, 6), (6, 7), (7, 8), (8, 9), (3, 7), (5, 10), (6, 11), (0, 1)]
GEM_MAG = [9, 10, 5, 6, 5, 5, 6, 5, 5, 5, 4, 4]


def _stars():
    rng = np.random.default_rng(1213)
    out = []
    for _ in range(330):
        x, y = rng.uniform(-80, 1160), rng.uniform(-80, 1700)
        m = rng.choice([1.4, 1.9, 2.5, 3.3, 4.4, 6.0], p=[0.34, 0.27, 0.18, 0.11, 0.07, 0.03])
        out.append((x, y, m))
    return out


STARS = _stars()


def star(cv, x, y, r, a=1.0, rgb=INK):
    cv.drawCircle(x, y, r, paint(rgb, a))
    if r >= 4.2:
        cv.drawCircle(x, y, r + 4, paint(rgb, a * 0.8, stroke=1.6))
        for k in range(4):
            ang = k * math.pi / 2 + math.pi / 4
            cv.drawLine(x + math.cos(ang) * (r + 5), y + math.sin(ang) * (r + 5),
                        x + math.cos(ang) * (r + 13), y + math.sin(ang) * (r + 13), paint(rgb, a, stroke=1.8))


def grid(cv, a=1.0):
    p = paint(INK, a * 0.22, stroke=2)
    for k in range(9):                                   # declination arcs
        cv.drawCircle(540, 3600, 1750 + k * 260, p)
    for k in range(-7, 8):                               # hour lines converging on the pole far below
        ang = math.radians(-90 + k * 7.5)
        cv.drawLine(540 + math.cos(ang) * 1700, 3600 + math.sin(ang) * 1700, 540 + math.cos(ang) * 4200,
                    3600 + math.sin(ang) * 4200, p)
    # the ecliptic: dashed ochre curve
    q = skia.Path()
    q.moveTo(-60, 1220)
    q.cubicTo(300, 980, 700, 860, 1140, 840)
    cv.drawPath(q, dashed(3, 18, 12, OCHRE, a * 0.8))


def gemini(cv, a=1.0, labels=0.0):
    for i, j in GEM_LINES:
        cv.drawLine(*GEM[i], *GEM[j], paint(INK, a * 0.55, stroke=2.4))
    for (x, y), m in zip(GEM, GEM_MAG):
        star(cv, x, y, m * 0.75, a)
    if labels > 0:
        LB(cv, "CASTOR", GEM[0][0] - 24, GEM[0][1] - 26, 26, INK, a * labels, "r")
        LB(cv, "POLLUX", GEM[1][0] + 22, GEM[1][1] + 8, 26, INK, a * labels)
        ST(cv, "GEMINI", 570, 760, 46, INK, a * labels, "r", 0.18)


def radiant_mark(cv, t, a=1.0):
    if a <= 0:
        return
    for k, r in enumerate((26, 44)):
        p = dashed(3, 7, 6, RED, a)
        cv.save()
        cv.translate(*RAD)
        cv.rotate((t * (20 if k else -30)) % 360 if False else 0)
        cv.drawCircle(0, 0, r, p)
        cv.restore()
    cv.drawLine(RAD[0] - 60, RAD[1], RAD[0] - 32, RAD[1], paint(RED, a, stroke=3))
    cv.drawLine(RAD[0] + 32, RAD[1], RAD[0] + 60, RAD[1], paint(RED, a, stroke=3))
    cv.drawLine(RAD[0], RAD[1] - 60, RAD[0], RAD[1] - 32, paint(RED, a, stroke=3))
    cv.drawLine(RAD[0], RAD[1] + 32, RAD[0], RAD[1] + 60, paint(RED, a, stroke=3))


def _meteors(seed, n, r0=(40, 420), L=(260, 620), d=(0.42, 0.75), spread=None):
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        t0 = (k + rng.uniform(0, 0.8)) * END / n
        th = rng.uniform(0, TAU) if spread is None else rng.uniform(*spread)
        out.append((t0, th, rng.uniform(*r0), rng.uniform(*L), rng.uniform(*d), rng.uniform(6.5, 11.0)))
    return out


METEORS = _meteors(7, int(END * 3.2), r0=(60, 520), L=(380, 820), d=(0.5, 0.85), spread=(math.radians(95), math.radians(250)))
METEORS += [(END - 0.22, math.radians(128), 380, 900, 0.8, 11.0), (END - 0.05, math.radians(200), 120, 760, 0.75, 9.5),
            (END - 0.4, math.radians(160), 520, 700, 0.85, 10.0), (END - 0.30, math.radians(115), 700, 700, 0.9, 12.0),
            (END - 0.35, math.radians(95), 650, 600, 0.9, 11.0), (END - 0.2, math.radians(60), 200, 500, 0.7, 10.0)]
BURST = _meteors(8, int(END * 9.0), r0=(30, 160), L=(260, 560), d=(0.4, 0.65))


def meteor(cv, hx, hy, dx, dy, tail, w, a, head=True):
    """A tapered ink stroke with a vermilion head (engraving style, no glow)."""
    if a <= 0.01 or tail < 4:
        return
    nx, ny = -dy, dx
    tx, ty = hx - dx * tail, hy - dy * tail
    cv.drawPath(poly([(tx, ty), (hx + nx * w / 2, hy + ny * w / 2), (hx + dx * w * 0.6, hy + dy * w * 0.6),
                      (hx - nx * w / 2, hy - ny * w / 2)]), paint(INK, a))
    for k in (0.35, 0.6):                                    # engraved speed hatches along the trail
        mx, my = hx - dx * tail * k, hy - dy * tail * k
        cv.drawLine(mx + nx * w * 1.1, my + ny * w * 1.1, mx + nx * w * 2.2 - dx * 14, my + ny * w * 2.2 - dy * 14,
                    paint(INK, a * 0.6, stroke=1.6))
    if head:
        cv.drawCircle(hx, hy, w * 0.75, paint(RED, a))
        cv.drawCircle(hx, hy, w * 0.75 + 4, paint(INK, a * 0.8, stroke=1.6))


def meteors(cv, t, lst, origin=RAD, a=1.0, speed=1.0):
    for (t0, th, r0, L, d, w) in lst:
        tau = (t - t0) % END
        d2 = d / speed
        if tau >= d2:
            continue
        u = tau / d2
        dx, dy = math.cos(th), math.sin(th)
        e = 1 - (1 - u) ** 2
        hx, hy = origin[0] + dx * (r0 + L * e), origin[1] + dy * (r0 + L * e)
        tail = min(L * e, L * 0.75) * (1 - 0.4 * u)
        al = a * min(1.0, u / 0.12) * (1 - smooth((u - 0.7) / 0.3))
        meteor(cv, hx, hy, dx, dy, tail, w, al)


def landscape(cv, a=1.0):
    """Engraved hills, a row of pines and a parked pickup at the bottom of the plate."""
    hill = skia.Path()
    hill.moveTo(0, 1600)
    hill.cubicTo(220, 1530, 380, 1560, 520, 1585)
    hill.cubicTo(700, 1615, 860, 1530, 1080, 1560)
    hill.lineTo(1080, 1920)
    hill.lineTo(0, 1920)
    hill.close()
    cv.drawPath(hill, paint(INK, a))
    for k in range(14):                                     # pines
        x = 600 + k * 34 + (k % 3) * 7
        y0 = 1598 - 8 * math.sin(k * 0.9)
        h = 60 + 26 * ((k * 37) % 5) / 4
        cv.drawPath(poly([(x - 16, y0 + 6), (x, y0 - h), (x + 16, y0 + 6)]), paint(INK, a))
    # pickup truck silhouette (side view) on the left hill
    cv.save()
    cv.translate(170, 1530)
    body = poly([(0, 30), (0, 6), (70, 6), (86, -22), (140, -22), (150, 6), (176, 8), (178, 30)])
    cv.drawPath(body, paint(INK, a))
    cv.drawPath(poly([(92, -16), (134, -16), (140, 2), (84, 2)]), paint(PAPER2, a * 0.9))
    for wx in (34, 144):
        cv.drawCircle(wx, 32, 15, paint(INK, a))
        cv.drawCircle(wx, 32, 6, paint(PAPER2, a))
    cv.restore()
    # hatching on the hill face
    for k in range(40):
        x = 30 + k * 26
        cv.drawLine(x, 1650 + (k % 4) * 6, x + 18, 1700 + (k % 4) * 6, paint(PAPER2, a * 0.25, stroke=2))


def moon(cv, x, y, r, a=1.0):
    """Waxing crescent (about 18% lit), engraved."""
    p = circ(x, y, r)
    q = circ(x - r * 0.62, y - r * 0.08, r * 0.92)
    cres = skia.Op(p, q, skia.PathOp.kDifference_PathOp)
    cv.drawPath(cres, paint(WHITE, a))
    cv.drawPath(cres, paint(INK, a, stroke=3))
    cv.drawCircle(x, y, r, paint(INK, a * 0.35, stroke=1.5))


def cam(t):
    """Periodic camera drift over the loop length."""
    ph = TAU * t / END
    return 1.035 + 0.02 * math.sin(ph), 10 * math.sin(ph + 0.6), 8 * math.cos(ph)


def sky(cv, t, a=1.0, zoom=1.0, focus=(540, 960), burst=0.0, labels=0.0, land=1.0, main=1.0, shift=(0, 0)):
    z, dx, dy = cam(t)
    cv.save()
    cv.translate(dx + shift[0], dy + shift[1])
    zoom_about(cv, 540, 900, z)
    zoom_about(cv, focus[0], focus[1], zoom)
    grid(cv, a)
    for x, y, m in STARS:
        star(cv, x, y, m * 1.25, a * 0.9)
    gemini(cv, a, labels)
    radiant_mark(cv, t, a * max(labels, 0.0))
    if main > 0:
        meteors(cv, t, METEORS, a=a * main)
    if burst > 0:
        meteors(cv, t, BURST, a=a * burst, speed=1.1)
    moon(cv, 150, 1380, 44, a)
    cv.restore()
    cv.restore()
    cv.restore()
    if land > 0:
        landscape(cv, a * land)


# ---------------------------------------------------------------- hook panel (frame 0 and the loop end)
HOOK_Y = 600


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    r = skia.Rect(70, HOOK_Y, 1010, HOOK_Y + 400)
    cv.drawRect(skia.Rect(r.left() + 12, r.top() + 12, r.right() + 12, r.bottom() + 12), paint(INK, a * 0.85))
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(r, paint(INK, a, stroke=6))
    cv.drawRect(skia.Rect(r.left() + 14, r.top() + 14, r.right() - 14, r.bottom() - 14), paint(INK, a, stroke=2))
    ST(cv, "WHERE DO", 540, HOOK_Y + 128, 104, INK, a, "c")
    s2 = "SHOOTING STARS"
    size2 = min(116, 116 * 830 / sw(s2, 116))
    w2 = ST(cv, s2, 540, HOOK_Y + 248, size2, RED, a, "c")
    yy = HOOK_Y + 270
    q = skia.Path()
    q.moveTo(540 - w2 / 2, yy)
    q.cubicTo(540 - w2 / 4, yy + 12, 540 + w2 / 4, yy - 6, 540 + w2 / 2, yy + 4)
    cv.drawPath(q, paint(RED, a, stroke=8))
    ST(cv, "COME FROM?", 540, HOOK_Y + 362, 104, INK, a, "c")


# ---------------------------------------------------------------- the running number: SHOOTING STARS AN HOUR
T_REW0 = T_BACK + 0.05
T_REW1 = END - 0.12
KEYS = [(0.0, 0), (A["stakes"], 18), (S2B, 30), (T["road"], 54), (S4, 60), (A["each"], 64), (S5, 86),
        (S6, 92), (S7, 104), (A["crumb"], 120)]


def rate(t):
    if t >= T_REW0:
        return 120 * (1 - smooth((t - T_REW0) / (T_REW1 - T_REW0)))
    for (t0, v0), (t1, v1) in zip(KEYS, KEYS[1:]):
        if t0 <= t < t1:
            return v0 + (v1 - v0) * (t - t0) / max(1e-6, t1 - t0)
    return 120


def gauge(cv, t, a=1.0):
    x, y, w, h = 90, 236, 560, 170
    n = int(round(rate(t)))
    r = skia.Rect(x, y, x + w, y + h)
    cv.drawRect(skia.Rect(x + 8, y + 8, x + w + 8, y + h + 8), paint(INK, a * 0.8))
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(r, paint(INK, a, stroke=4))
    cv.drawRect(skia.Rect(x, y, x + w, y + 46), paint(INK, a))
    LB(cv, "SHOOTING STARS AN HOUR", x + 18, y + 34, 28, WHITE, a)
    pulse = pop(t, A["n120"], 0.25) * (1 - prog(t, A["n120"] + 0.4, 0.3)) + \
        pop(t, A["crumb"], 0.25) * (1 - prog(t, A["crumb"] + 0.4, 0.3))
    cv.save()
    cv.translate(x + 22, y + 150)
    cv.scale(1 + 0.12 * pulse, 1 + 0.12 * pulse)
    ST(cv, f"{n}", 0, 0, 100, INK, a)
    cv.restore()
    # the scale bar 0..120 with the max mark
    bx0, bx1, by = x + 210, x + w - 30, y + 118
    cv.drawRect(skia.Rect(bx0, by - 14, bx1, by + 14), paint(PAPER2, a))
    cv.drawRect(skia.Rect(bx0, by - 14, bx0 + (bx1 - bx0) * n / 120, by + 14), paint(RED, a))
    cv.drawRect(skia.Rect(bx0, by - 14, bx1, by + 14), paint(INK, a, stroke=3))
    for k in range(13):
        xx = bx0 + (bx1 - bx0) * k / 12
        cv.drawLine(xx, by + 14, xx, by + (26 if k % 6 == 0 else 20), paint(INK, a, stroke=2))
    LB(cv, "0", bx0, by + 50, 22, INK2, a, "c")
    LB(cv, "60", (bx0 + bx1) / 2, by + 50, 22, INK2, a, "c")
    k = pop(t, A["n120"] - 0.04, 0.3) if A["n120"] - 0.04 <= t < T_REW0 else 0.0
    if k > 0:
        cv.save()
        cv.translate(bx1, by + 47)
        cv.scale(min(k, 1.2), min(k, 1.2))
        LB(cv, "UP TO 120", 0, 0, 24, RED, 1.0 * a, "r")
        cv.restore()
    else:
        LB(cv, "120", bx1, by + 50, 22, INK2, a, "c")


# ---------------------------------------------------------------- stamps / small parts
def stamp(cv, t, t0, s, x, y, size=70, rgb=RED, rot=-8.0, a=1.0, d=0.28):
    k = pop(t, t0, d)
    if k <= 0 or a <= 0:
        return
    al = a * clamp01((t - t0) / 0.06)
    w = sw(s, size) + size * 0.8
    h = size * 1.3
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    sc = 1.0 + 0.6 * (1 - min(k, 1.0)) if k < 1 else 1.0 + (k - 1) * 0.5
    cv.scale(sc, sc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 8, 8)
    cv.drawRRect(rr, paint(WHITE, 0.88 * al))
    cv.drawRRect(rr, paint(rgb, al, stroke=7))
    rr2 = skia.RRect.MakeRectXY(skia.Rect(-w / 2 + 11, -h / 2 + 11, w / 2 - 11, h / 2 - 11), 5, 5)
    cv.drawRRect(rr2, paint(rgb, al, stroke=2.5))
    ST(cv, s, 0, size * 0.36, size, rgb, al, "c")
    cv.restore()


def ribbon(cv, s, cx, y, size=58, a=1.0, rgb=RED):
    """Atlas cartouche banner."""
    if a <= 0:
        return
    w = sw(s, size, 0.08) + 90
    h = size * 1.5
    x0, x1 = cx - w / 2, cx + w / 2
    for sgn in (-1, 1):
        xe = x0 if sgn < 0 else x1
        cv.drawPath(poly([(xe, y - h / 2 + 18), (xe + sgn * 60, y - h / 2 + 18), (xe + sgn * 36, y + 18),
                          (xe + sgn * 60, y + h / 2 + 18), (xe, y + h / 2 + 18)]), paint(PAPER2, a))
        cv.drawPath(poly([(xe, y - h / 2 + 18), (xe + sgn * 60, y - h / 2 + 18), (xe + sgn * 36, y + 18),
                          (xe + sgn * 60, y + h / 2 + 18), (xe, y + h / 2 + 18)]), paint(INK, a, stroke=3))
    r = skia.Rect(x0, y - h / 2, x1, y + h / 2)
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(r, paint(INK, a, stroke=4))
    ST(cv, s, cx, y + size * 0.35, size, rgb, a, "c", 0.08)


def sun(cv, x, y, r, a=1.0, rays=16):
    for k in range(rays):
        ang = TAU * k / rays
        L = r * (0.55 if k % 2 else 0.85)
        cv.drawPath(poly([(x + math.cos(ang - 0.09) * r * 1.02, y + math.sin(ang - 0.09) * r * 1.02),
                          (x + math.cos(ang) * (r + L), y + math.sin(ang) * (r + L)),
                          (x + math.cos(ang + 0.09) * r * 1.02, y + math.sin(ang + 0.09) * r * 1.02)]), paint(SUNC, a))
        cv.drawPath(poly([(x + math.cos(ang - 0.09) * r * 1.02, y + math.sin(ang - 0.09) * r * 1.02),
                          (x + math.cos(ang) * (r + L), y + math.sin(ang) * (r + L)),
                          (x + math.cos(ang + 0.09) * r * 1.02, y + math.sin(ang + 0.09) * r * 1.02)]),
                     paint(INK, a, stroke=2))
    cv.drawCircle(x, y, r, paint(SUNC, a))
    for k in range(5):                                        # engraved shading arcs
        cv.drawArc(skia.Rect(x - r + 6 + k * 5, y - r + 6 + k * 5, x + r - 6 - k * 5, y + r - 6 - k * 5), 20, 110,
                   False, paint(OCHRE, a, stroke=2))
    cv.drawCircle(x, y, r, paint(INK, a, stroke=4))


def earth(cv, x, y, r, a=1.0):
    cv.drawCircle(x, y, r, paint(WASH, a))
    cv.save()
    cv.clipPath(circ(x, y, r), doAntiAlias=True)
    cv.drawPath(poly([(x - r * 0.6, y - r * 0.5), (x - r * 0.1, y - r * 0.7), (x + r * 0.1, y - r * 0.2),
                      (x - r * 0.2, y + r * 0.3), (x - r * 0.55, y + r * 0.1)]), paint(LAND, a))
    cv.drawPath(poly([(x + r * 0.3, y + r * 0.1), (x + r * 0.8, y), (x + r * 0.7, y + r * 0.7),
                      (x + r * 0.35, y + r * 0.6)]), paint(LAND, a))
    for k in range(6):
        cv.drawLine(x + r * 0.2 + k * r * 0.14, y - r, x + r * 0.2 + k * r * 0.14 + r * 0.5, y + r,
                    paint(INK, a * 0.35, stroke=1.6))
    cv.restore()
    cv.drawCircle(x, y, r, paint(INK, a, stroke=3))


def rock(cv, x, y, r, a=1.0, rot=0.0, crack=0.0, seed=3):
    rng = np.random.default_rng(seed)
    n = 11
    rs = [r * rng.uniform(0.78, 1.12) for _ in range(n)]
    pts = [(x + math.cos(rot + TAU * k / n) * rs[k], y + math.sin(rot + TAU * k / n) * rs[k] * 0.86) for k in range(n)]
    p = poly(pts)
    cv.drawPath(p, paint((176, 160, 136), a))
    cv.save()
    cv.clipPath(p, doAntiAlias=True)
    for k in range(9):
        xx = x - r + k * r * 0.28
        cv.drawLine(xx, y + r, xx + r * 0.9, y - r * 0.2, paint(INK, a * 0.45, stroke=max(1.2, r * 0.035)))
    cv.drawCircle(x - r * 0.3, y - r * 0.15, r * 0.16, paint(INK, a * 0.5, stroke=max(1.2, r * 0.03)))
    cv.drawCircle(x + r * 0.35, y + r * 0.25, r * 0.12, paint(INK, a * 0.5, stroke=max(1.2, r * 0.03)))
    if crack > 0:
        q = poly([(x - r * 0.1, y - r), (x + r * 0.05, y - r * 0.4), (x - r * 0.12, y), (x + r * 0.1, y + r * 0.45),
                  (x, y + r)], close=False)
        cv.drawPath(q, paint(INK, a * crack, stroke=max(2.0, r * 0.07)))
    cv.restore()
    cv.drawPath(p, paint(INK, a, stroke=max(2.0, r * 0.07)))


# ---------------------------------------------------------------- scene 2: the calendar card (stakes)
def scene2(cv, t, a):
    sky(cv, t, a, zoom=1.12, focus=RAD, land=1.0, main=1.0)
    k = pop(t, S2, 0.3)
    cx, cy = 540, 800
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(-3)
    sc = 0.78 + 0.14 * min(k, 1.05)
    cv.scale(sc, sc)
    r = skia.Rect(-270, -330, 270, 330)
    cv.drawRect(skia.Rect(r.left() + 14, r.top() + 14, r.right() + 14, r.bottom() + 14), paint(INK, a * 0.85))
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(skia.Rect(-270, -330, 270, -200), paint(RED, a))
    cv.drawRect(r, paint(INK, a, stroke=6))
    for k2 in range(7):
        cv.drawCircle(-210 + k2 * 70, -330, 12, paint(INK, a))
    ST(cv, "DECEMBER", 0, -240, 66, WHITE, a, "c", 0.1)
    ST(cv, "13", 0, 90, 300, INK, a, "c")
    ST(cv, "SUNDAY NIGHT", 0, 210, 60, INK, a, "c", 0.04)
    moon(cv, -170, 280, 26, a)
    LB(cv, "MOON SETS ABOUT 9 PM", -130, 292, 28, INK2, a)
    cv.restore()
    stamp(cv, t, S2 + 0.02, "PEAK NIGHT", 560, 1215, 60, RED, -6, a)


# ---------------------------------------------------------------- scene 3/4: the loop track becomes Earth's orbit
TC = (540, 870)
TRX, TRY = 330, 350
LAP = 2.7


def track_pt(th, m=0.0):
    rx = lerp(TRX, 330, m)
    ry = lerp(TRY, 330, m)
    return TC[0] + rx * math.cos(th), TC[1] + ry * math.sin(th)


def car(cv, x, y, ang, a=1.0):
    cv.save()
    cv.translate(x, y)
    cv.rotate(math.degrees(ang))
    body = skia.RRect.MakeRectXY(skia.Rect(-46, -24, 46, 24), 12, 12)
    cv.drawRRect(body, paint(RED, a))
    cv.drawRRect(body, paint(INK, a, stroke=3.5))
    cv.drawRect(skia.Rect(8, -18, 24, 18), paint(WASH, a))
    cv.drawRect(skia.Rect(8, -18, 24, 18), paint(INK, a, stroke=2.5))
    cv.drawRect(skia.Rect(-34, -16, -22, 16), paint(WASH, a))
    cv.drawRect(skia.Rect(-34, -16, -22, 16), paint(INK, a, stroke=2.5))
    cv.restore()


GRAVEL = [(np.random.default_rng(5).normal(0, 1, (60, 2)))][0]


def gravel(cv, x, y, a=1.0, spread=1.0, rot=0.0):
    for k, (u, v) in enumerate(GRAVEL):
        gx = x + (u * 22 * math.cos(rot) - v * 60 * spread * math.sin(rot))
        gy = y + (u * 22 * math.sin(rot) + v * 60 * spread * math.cos(rot))
        cv.drawCircle(gx, gy, 3.2 + (k % 3), paint(INK2 if k % 4 else INK, a))


def car_theta(t):
    return -math.pi / 2 + TAU * (t - S3) / LAP


def scene3(cv, t, a):
    m = smooth((t - S4) / 0.6) if t >= S4 else 0.0               # 0 = road, 1 = orbit
    grid(cv, a * 0.5)
    # the road
    rw = lerp(66, 4, m)
    road = skia.Path()
    road.addOval(skia.Rect(TC[0] - lerp(TRX, 330, m), TC[1] - lerp(TRY, 330, m), TC[0] + lerp(TRX, 330, m),
                           TC[1] + lerp(TRY, 330, m)))
    cv.drawPath(road, paint(INK, a, stroke=rw + 8))
    cv.drawPath(road, paint(PAPER2 if m < 0.5 else INK, a, stroke=max(1.0, rw)))
    if m < 0.9:
        cv.drawPath(road, dashed(3, 18, 16, WHITE, a * (1 - m)))
    # the Sun in the middle on "Sun"
    ks = pop(t, A["sun1"] - 0.05, 0.4)
    if ks > 0:
        sun(cv, TC[0], TC[1], 70 * min(ks, 1.1), a)
    if t < S4 + 0.1:
        LB(cv, "1 LOOP = 1 YEAR", 540, 470, 44, INK, a * prog(t, A["loop1"] - 0.1, 0.25) * (1 - m), "c")
    # the gravel patch on the right-hand curve
    gx, gy = track_pt(0.0, m)
    kg = prog(t, A["gravel"] - 0.05, 0.25)
    if kg > 0:
        gravel(cv, gx, gy, a * kg, spread=lerp(0.55, 3.2, m), rot=lerp(0.0, -0.5, m))
        if t < S4 + 0.3:
            LB(cv, "GRAVEL", gx - 70, gy + 8, 34, INK, a * kg * (1 - m), "r")
    kc = prog(t, A["curve1"] - 0.05, 0.25)
    if kc > 0 and t < S4 + 0.5:
        cv.drawCircle(gx, gy, 78, dashed(5, 12, 9, RED, a * kc * (1 - m)))
    # the car, later the Earth
    if t >= A["car"] - 0.1 and t < S4 + 0.6:
        th = car_theta(t)
        x, y = track_pt(th, 0)
        car(cv, x, y, th + math.pi / 2, a * prog(t, A["car"] - 0.1, 0.2) * (1 - m))
        if abs(((th + math.pi) % TAU) - math.pi) < 0.25 and kg > 0:          # passing the gravel: sparks
            for j in range(6):
                ang = j * 1.05 + t * 9
                cv.drawLine(x + math.cos(ang) * 40, y + math.sin(ang) * 40, x + math.cos(ang) * 58,
                            y + math.sin(ang) * 58, paint(INK, a * (1 - m), stroke=3))
    if m > 0:
        th = lerp(1.3, 0.0, smooth((t - S4) / max(0.3, A["curve2"] - S4)))
        x, y = track_pt(th, 1)
        earth(cv, x, y, 36, a * m)
        LB(cv, "EARTH", x - 50, y + 10, 30, INK, a * m, "r")
        LB(cv, "SUN", TC[0], TC[1] + 120, 30, INK, a * m, "c")
        kd = prog(t, A["december"] - 0.05, 0.3)
        stamp(cv, t, A["december"], "DECEMBER", 790, 520, 52, RED, 8, a * kd)


# ---------------------------------------------------------------- scene 4b: the air, each grain burns up
GRAINS = [(0.05, 760, 0.0), (0.42, 470, 0.15), (0.75, 900, -0.1), (1.05, 620, 0.05), (1.35, 340, 0.2),
          (1.6, 820, -0.05), (1.9, 540, 0.1), (2.15, 700, 0.0), (2.4, 420, 0.12)]
EC = (540, 2350)
ER = 1180
AIR = 150


def scene4b(cv, t, a):
    grid(cv, a * 0.4)
    for x, y, m in STARS[:120]:
        star(cv, x, y * 0.6, m * 0.8, a * 0.6)
    # the air band (hatched wash) and the Earth
    cv.drawCircle(*EC, ER + AIR, paint(WASH, a * 0.45))
    cv.save()
    cv.clipPath(circ(*EC, ER + AIR), doAntiAlias=True)
    for k in range(-30, 30):
        x = 540 + k * 22
        cv.drawLine(x, 1000, x + 160, 1300, paint(INK, a * 0.18, stroke=2))
    cv.restore()
    cv.drawCircle(*EC, ER + AIR, dashed(3, 10, 8, INK, a * 0.8))
    cv.drawCircle(*EC, ER, paint(WASH, a))
    cv.save()
    cv.clipPath(circ(*EC, ER), doAntiAlias=True)
    cv.drawPath(poly([(160, 1150), (420, 1170), (600, 1240), (380, 1320), (120, 1300)]), paint(LAND, a))
    cv.drawPath(poly([(700, 1180), (980, 1200), (1000, 1320), (760, 1330)]), paint(LAND, a))
    cv.restore()
    cv.drawCircle(*EC, ER, paint(INK, a, stroke=5))
    LB(cv, "AIR", 160, 1110, 40, INK, a * prog(t, A["air"] - 0.1, 0.25))
    LB(cv, "GRIT", 820, 520, 40, INK, a * prog(t, A["grain"] - 0.1, 0.25), "c")
    # grains from the upper right; each flares where it hits the air
    for (dt, x_hit, wob) in GRAINS:
        t0 = S4B + dt
        tau = t - t0
        if tau < 0 or tau > 1.1:
            continue
        ang = math.radians(118 + wob * 20)
        dx, dy = math.cos(ang), math.sin(ang)
        # point where it reaches the air band
        hy = EC[1] - math.sqrt(max(0, (ER + AIR) ** 2 - (x_hit - EC[0]) ** 2))
        travel = 520
        sx, sy = x_hit - dx * travel, hy - dy * travel
        u_in = 0.35                                              # time to reach the air
        if tau < u_in:
            e = tau / u_in
            px, py = sx + dx * travel * e, sy + dy * travel * e
            cv.drawCircle(px, py, 9, paint(INK, a))
            cv.drawLine(px - dx * 30, py - dy * 30, px, py, paint(INK, a * 0.5, stroke=2))
        else:
            u = (tau - u_in) / 0.75
            px, py = x_hit + dx * 110 * u, hy + dy * 110 * u
            meteor(cv, px, py, dx, dy, 150 * min(1, u * 3), 10, a * (1 - smooth((u - 0.5) / 0.5)))
            kf = 1 - clamp01(u * 1.6)
            if kf > 0:
                for j in range(8):
                    aa = TAU * j / 8
                    cv.drawLine(px + math.cos(aa) * 12, py + math.sin(aa) * 12, px + math.cos(aa) * (24 + 20 * (1 - kf)),
                                py + math.sin(aa) * (24 + 20 * (1 - kf)), paint(RED, a * kf, stroke=3))


# ---------------------------------------------------------------- scene 5: specimen cards (COMET vs ROCK)
def card(cv, x0, y0, x1, y1, a, title, sub, num):
    cv.drawRect(skia.Rect(x0 + 10, y0 + 10, x1 + 10, y1 + 10), paint(INK, a * 0.8))
    cv.drawRect(skia.Rect(x0, y0, x1, y1), paint(WHITE, a))
    cv.drawRect(skia.Rect(x0, y0, x1, y1), paint(INK, a, stroke=5))
    cv.drawRect(skia.Rect(x0 + 12, y0 + 12, x1 - 12, y1 - 12), paint(INK, a, stroke=1.5))
    LB(cv, num, x0 + 30, y0 + 50, 26, INK2, a)
    ST(cv, title, (x0 + x1) / 2, y1 - 120, 74, INK, a, "c", 0.06)
    LB(cv, sub, (x0 + x1) / 2, y1 - 60, 34, INK2, a, "c")


def comet_drawing(cv, x, y, a, t):
    for k in range(13):
        ang = math.radians(-52 + (k - 6) * 2.4)
        L = 330 - abs(k - 6) * 18
        w = 3 if k % 3 else 2
        cv.drawLine(x, y, x + math.cos(ang) * L, y + math.sin(ang) * L, paint(WASH if k % 2 else INK, a * 0.8, stroke=w))
    for k in range(18):
        u = ((k * 0.37 + t * 0.25) % 1.0)
        ang = math.radians(-52 + (k % 7 - 3) * 3)
        cv.drawCircle(x + math.cos(ang) * 320 * u, y + math.sin(ang) * 320 * u, 2.5, paint(INK, a * (1 - u)))
    cv.drawCircle(x, y, 26, paint(WHITE, a))
    cv.drawCircle(x, y, 26, paint(INK, a, stroke=4))
    for k in range(3):
        cv.drawCircle(x - 6 + k * 6, y + 4 - k * 5, 3, paint(WASH, a))


def scene5(cv, t, a):
    grid(cv, a * 0.4)
    kl = pop(t, A["icy"] - 0.25, 0.35)
    if kl > 0:
        cv.save()
        cv.translate(310, 820)
        cv.scale(min(kl, 1.05), min(kl, 1.05))
        cv.translate(-310, -820)
        card(cv, 110, 470, 510, 1170, a, "COMET", "ICE + DUST", "FIG. 1")
        comet_drawing(cv, 230, 900, a, t)
        cv.restore()
        LB(cv, "MOST SHOWERS", 310, 450, 32, RED, a * prog(t, A["comets"], 0.25), "c")
    kr = pop(t, A["this"] - 0.1, 0.35)
    if kr > 0:
        cv.save()
        cv.translate(760, 820)
        cv.scale(min(kr, 1.05), min(kr, 1.05))
        cv.translate(-760, -820)
        rk = pop(t, A["rock1"] - 0.05, 0.35)
        card(cv, 560, 470, 960, 1170, a, "ROCK" if rk > 0 else "?", "NO ICE" if rk > 0 else "", "FIG. 2")
        if rk > 0:
            cv.save()
            cv.translate(760, 780)
            cv.scale(min(rk, 1.1), min(rk, 1.1))
            rock(cv, 0, 0, 120, a, 0.3)
            cv.restore()
        else:
            ST(cv, "?", 760, 860, 260, INK2, a, "c")
        cv.restore()
        LB(cv, "THE GEMINIDS", 760, 450, 32, RED, a * prog(t, A["this"], 0.25), "c")


# ---------------------------------------------------------------- scene 6: Phaethon's orbit
SC = (540, 700)
AU = 250.0
Q_AU, QQ_AU = 0.14, 2.40
TILT = math.radians(18)


def ph_pt(E):
    """Point on Phaethon's ellipse by eccentric anomaly E (E = 0 at perihelion, which points up)."""
    a_ = (Q_AU + QQ_AU) / 2 * AU
    e = (QQ_AU - Q_AU) / (QQ_AU + Q_AU)
    b_ = a_ * math.sqrt(1 - e * e)
    # focus at the Sun; perihelion direction = up, rotated by TILT
    x = b_ * math.sin(E)
    y = -(a_ * math.cos(E) - a_ * e)
    c, s = math.cos(TILT), math.sin(TILT)
    return SC[0] + x * c - y * s, SC[1] + x * s + y * c


def scene6(cv, t, a):
    grid(cv, a * 0.4)
    for x, y, m in STARS[::3]:
        star(cv, x, y, m * 0.7, a * 0.5)
    # Earth's and Mercury's orbits
    cv.drawCircle(*SC, AU, paint(INK, a, stroke=3))
    km = prog(t, A["mercury"] - 0.05, 0.3)
    cv.drawCircle(*SC, 0.387 * AU, dashed(3 + 3 * km, 9, 7, RED if km > 0.5 else INK, a))
    sun(cv, SC[0], SC[1], 26, a, 12)
    ex, ey = SC[0] + AU * math.cos(math.radians(205)), SC[1] + AU * math.sin(math.radians(205))
    earth(cv, ex, ey, 22, a)
    LB(cv, "EARTH", ex - 30, ey + 50, 28, INK, a, "c")
    LB(cv, "MERCURY", SC[0] + 20, SC[1] + 0.387 * AU + 40, 26, RED if km > 0.5 else INK, a)
    # Phaethon's orbit draws in on "asteroid"
    kd = prog(t, A["asteroid"] - 0.1, 0.9, smooth)
    if kd > 0:
        pts = [ph_pt(math.pi + TAU * j / 240) for j in range(int(240 * kd) + 1)]
        if len(pts) > 1:
            cv.drawPath(poly(pts, close=False), dashed(3, 6, 8, INK, a))
    # the rock moves along: from far out toward the Sun, perihelion on "mercury"
    t_peri = A["mercury"]
    E = math.pi + (math.pi) * smooth(clamp01((t - S6) / (t_peri - S6))) ** 1.0
    if t > t_peri:
        E = TAU + 1.4 * clamp01((t - t_peri) / (END - t_peri)) * 2.2
    rx, ry = ph_pt(E)
    crack = prog(t, A["broke"] - 0.1, 0.2)
    # crumbs spread along the orbit after "pieces"
    kp = prog(t, A["pieces"] - 0.05, 1.6, smooth)
    if kp > 0:
        for j in range(140):
            u = j / 140
            if u > kp:
                break
            EE = E - (u * TAU * 0.98)
            px, py = ph_pt(EE)
            jit = math.sin(j * 12.9898) * 7
            cv.drawCircle(px + jit, py - jit * 0.6, 3.6 if j % 3 else 5, paint(INK, a * (1 - 0.4 * u)))
    rock(cv, rx, ry, 30, a, 0.2 + E * 0.3, crack, seed=4)
    kl = prog(t, A["phaethon"] - 0.1, 0.25)
    if kl > 0:
        lx = min(max(rx + 50, 120), 720)
        ST(cv, "3200 PHAETHON", lx, ry - 18, 44, INK, a * kl)
        LB(cv, "ASTEROID, 3 MILES WIDE", lx, ry + 24, 28, INK2, a * kl)
    stamp(cv, t, A["mercury"] + 0.05, "CLOSER THAN MERCURY", 540, 1230, 46, RED, -4, a)
    kx = prog(t, A["way"] - 0.1, 0.3)
    if kx > 0:
        # where the crumb trail crosses Earth's orbit
        cv.drawCircle(ex, ey, 52, dashed(5, 10, 8, RED, a * kx))


# ---------------------------------------------------------------- scene 7: every streak is a crumb
HERO = (33.6, math.radians(150), 120, 560, 1.4, 11)


def scene7_extra(cv, t, a):
    if a <= 0:
        return
    t0, th, r0, L, d, w = HERO
    t0 = A["streak"] - 0.15
    tau = t - t0
    if tau < 0:
        return
    u = clamp01(tau / d)
    z, dx_, dy_ = cam(t)
    dx, dy = math.cos(th), math.sin(th)
    e = 1 - (1 - u) ** 2
    hx, hy = RAD[0] + dx * (r0 + L * e), RAD[1] + dy * (r0 + L * e)
    meteor(cv, hx, hy, dx, dy, min(L * e, L * 0.8), w, a)
    kc = prog(t, A["crumb"] - 0.1, 0.25)
    if kc > 0:
        cv.drawCircle(hx, hy, 46, dashed(5, 10, 7, RED, a * kc))
        cv.drawLine(hx - 30, hy + 40, hx - 60, hy + 110, paint(RED, a * kc, stroke=3))
        LB(cv, "A CRUMB OF PHAETHON", max(hx - 60, 300), hy + 150, 38, RED, a * kc, "c")


# ---------------------------------------------------------------- captions (word by word, the spoken word in red)
CAP_Y = 1400
CAP_MAX_W = 820
CAP_SIZE = 80
CAP_ROLE = "Inter-Black"
CAP_END = END - 0.5
SHOW = {"FAITHAN": "PHAETHON", "PHAETON": "PHAETHON"}


def _clean(w):
    w = w.strip().upper().replace("’", "'")
    w = w.strip(",.;:!?\"")
    return SHOW.get(w, w)


def _chunks():
    out = []
    for key, ws in words_abs():
        if key == "hook":
            continue
        cur = []
        for i, (w, s, e) in enumerate(ws):
            cur.append((_clean(w), s, e))
            brk = w.strip()[-1:] in ",.?!:" or len(cur) == 3
            words = " ".join(x[0] for x in cur)
            if not brk and i + 1 < len(ws):
                nxt = _clean(ws[i + 1][0])
                if B.measure(words + " " + nxt, CAP_ROLE, CAP_SIZE) > CAP_MAX_W:
                    brk = True
            if brk or i + 1 == len(ws):
                out.append(cur)
                cur = []
    res = []
    for j, ch in enumerate(out):
        t0 = ch[0][1] - 0.06
        t1 = ch[-1][2] + 0.22
        if j + 1 < len(out):
            t1 = min(t1 if out[j + 1][0][1] - ch[-1][2] > 0.45 else out[j + 1][0][1] - 0.06, out[j + 1][0][1] - 0.06)
        t1 = min(t1, CAP_END)
        if t1 > t0 + 0.1:
            res.append((t0, t1, ch))
    return res


CHUNKS = _chunks()


def captions(cv, t):
    for t0, t1, ch in CHUNKS:
        if not (t0 <= t < t1):
            continue
        ws = [w for w, _, _ in ch]
        s = " ".join(ws)
        gaps = 0.16 * (len(ws) - 1)
        size = min(CAP_SIZE, CAP_SIZE * CAP_MAX_W / max(1.0, B.measure(s, CAP_ROLE, CAP_SIZE) + gaps * CAP_SIZE))
        w = B.measure(s, CAP_ROLE, size) + gaps * size
        k = clamp01((t - t0) / 0.08) * clamp01((t1 - t) / 0.06)
        x0 = 540 - w / 2
        padx, h = 30, size * 1.34
        r = skia.Rect.MakeXYWH(x0 - padx, CAP_Y - size * 0.96, w + 2 * padx, h)
        cv.drawRect(skia.Rect.MakeXYWH(r.left() + 8, r.top() + 8, r.width(), r.height()), paint(INK, 0.9 * k))
        cv.drawRect(r, paint(WHITE, k))
        cv.drawRect(r, paint(INK, k, stroke=4))
        sp = B.measure(" ", CAP_ROLE, size) + 0.16 * size
        x = x0
        f = B.font(CAP_ROLE, round(size, 1))
        for (wd, ws_, we) in ch:
            ww = B.measure(wd, CAP_ROLE, size)
            on = ws_ - 0.03 <= t < max(we, ws_ + 0.12)
            if on:
                cv.drawRect(skia.Rect(x - 6, CAP_Y + 10, x + ww + 6, CAP_Y + 20), paint(RED, k))
            cv.drawString(wd, x, CAP_Y, f, paint(RED if on else INK, k))
            x += ww + sp


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    paper(cv)
    if t < S2 or t >= S7:
        sky(cv, t, 1.0)
        if t >= S7:
            scene7_extra(cv, t, 1.0 - prog(t, T_BACK - 0.35, 0.3))
    elif t < S2B:
        scene2(cv, t, 1.0)
    elif t < S3:
        kz = smooth((t - S2B) / 0.5)
        sky(cv, t, 1.0, zoom=lerp(1.0, 1.12, kz), focus=(700, 720), burst=1.0, main=0.5,
            labels=prog(t, S2B, 0.3), land=0.0, shift=(-170, 80))
        ribbon(cv, "THE GEMINIDS", 540, 1140, 62, prog(t, S2B, 0.25) * (1 - 0.0))
    elif t < S4B:
        scene3(cv, t, 1.0)
    elif t < S5:
        scene4b(cv, t, 1.0)
    elif t < S6:
        scene5(cv, t, 1.0)
    else:
        scene6(cv, t, 1.0)
    cv.drawImage(GRAIN, 0, 0)
    neatline(cv)
    hk = 1.0 if t < S2 else prog(t, T_BACK, 0.6)
    hook_block(cv, t, hk)
    gauge(cv, t)
    B.watermark(cv)
    captions(cv, t)
    return surf


def render_range(path, f0, f1):
    import kit
    tmp = path[:-4] + ".tmp.mp4"
    w = kit.Writer(tmp, crf=16)
    for f in range(f0, f1):
        w.write(B.to_rgb(frame(f / FPS)))
    w.close()
    os.replace(tmp, path)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.8, S2 + 0.4, A["n120"] + 0.3, A["sun1"] + 0.5, A["gravel"] + 0.4,
                                                    A["december"] + 0.5, A["burns"] + 0.2, A["comets"] + 0.3,
                                                    A["rock1"] + 0.4, A["phaethon"] + 0.5, A["mercury"] + 0.4,
                                                    A["way"] + 0.3, A["crumb"] + 0.4, T_BACK + 0.3, END - 1 / FPS]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 8, 480 * ((len(ims) + 7) // 8)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 8) * 270, (i // 8) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "big":
        d = sys.argv[2]
        os.makedirs(d, exist_ok=True)
        for x in sys.argv[3:]:
            B.to_pil(frame(float(x))).save(os.path.join(d, f"big_{x}.jpg"), quality=90)
    elif cmd == "part":
        k, n = int(sys.argv[2]), int(sys.argv[3])
        f0, f1 = NF * k // n, NF * (k + 1) // n
        render_range(os.path.join(HERE, f"part{k}.mp4"), f0, f1)
        print("part", k, f0, f1)
    elif cmd == "concat":
        n = int(sys.argv[2])
        lst = os.path.join(HERE, "parts.txt")
        open(lst, "w").write("".join(f"file 'part{k}.mp4'\n" for k in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(HERE, "v078.silent.mp4")], check=True)
        print("v078.silent.mp4", NF, "frames")
