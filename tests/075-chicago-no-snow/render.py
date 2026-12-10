"""075 "Where is Chicago's snow?" (daily current-affairs explainer, made 10 Dec 2026 for Fri 11 Dec).

On Dec 6, 2026 Chicago (O'Hare) passed its latest first snowflake on record (Dec 5, 1999; NWS Chicago, records since
the 1880s): no snow since Mar 18. Cause named by NWS / NOAA: a very strong El Nino (Pacific trade winds weaken, warm
water sloshes east, the jet stream shifts south, less cold air from Canada; the northern US runs mild). Nino-3.4
(5N-5S, 170W-120W) was +2.3 C = +4.1 F in November (NOAA CPC, Dec 10).
Look: a NEWSPAPER WEATHER PAGE (brand/README.md: weather/climate data -> newspaper weather page, bold flat colour):
newsprint paper with grain and halftone dots, ink outlines, flat printed colours, condensed headline type (Oswald),
Franklin-style kickers (Libre Franklin), weather-map symbols (cold front, L, rain cloud). No glow anywhere.
Running number: DAYS WITHOUT SNOW (since Mar 18) racing on frame 0, landing on 263 (= Dec 6) on the stakes beat.

    python3 render.py stills | big dir t... | part k n | concat n
"""
import sys, os, math, json, random, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, circle_path, prog, clamp01
from timing import T, A, END, S2, S3, S4, S5, S6, S7, T_BACK, words_abs

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))

# ---------------------------------------------------------------- palette: newsprint + flat printed inks
PAPER = (244, 239, 228)
PAPER2 = (236, 229, 214)
INK = (29, 29, 27)
INK2 = (92, 88, 80)
BLUE = (46, 111, 183)        # cold / snow (weather-page blue)
LBLUE = (169, 203, 232)
SEA = (206, 225, 236)
SKY = (196, 207, 214)        # rainy sky
CITY = (150, 164, 176)
CITY2 = (122, 137, 151)
ORANGE = (236, 120, 40)      # warm water / the plow
RED = (205, 55, 40)          # stamps, hot
YELLOW = (243, 198, 75)
GREEN = (120, 168, 78)
DGREEN = (86, 132, 60)
LAND = (238, 228, 196)
LAND2 = (226, 213, 176)
WHITE = (252, 250, 245)
WARM = (240, 140, 60)
WARM2 = (222, 92, 46)
COLD = (92, 150, 205)

HEAD = "Oswald-Bold"
KICK = "LibreFranklin-Black"
KICK2 = "LibreFranklin-ExtraBold"
BODY = "LibreFranklin-Bold"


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


def lerpc(c1, c2, u):
    return tuple(c1[i] + (c2[i] - c1[i]) * u for i in range(3))


def scaled(cv, x, y, s):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)


def zoom_about(cv, fx, fy, z):
    cv.save()
    cv.translate(fx, fy)
    cv.scale(z, z)
    cv.translate(-fx, -fy)


def per(n_approx):
    """A period that tiles the loop: END / round(END / n_approx)."""
    return END / max(1, round(END / n_approx))


def poly(pts, close=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def smooth_path(pts, close=False, tension=0.5):
    """Catmull-Rom through the points."""
    p = skia.Path()
    n = len(pts)
    p.moveTo(*pts[0])
    rng = range(n if close else n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (close or i + 2 < n) else pts[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        p.cubicTo(*c1, *c2, *p2)
    if close:
        p.close()
    return p


def fillstroke(cv, path, fill, a=1.0, ink=INK, w=5.0):
    if fill is not None:
        cv.drawPath(path, paint(fill, a))
    if w > 0:
        cv.drawPath(path, paint(ink, a, stroke=w))


def T_(cv, s, x, y, size, rgb=INK, a=1.0, role=HEAD, align="l", tracking=0.0):
    return text(cv, s, x, y, role, size, rgb, a, align, tracking)


def tw(s, size, role=HEAD, tracking=0.0):
    return B.measure(s, role, size, tracking)


# ---------------------------------------------------------------- print textures (static, so the loop is exact)
def _img(arr):
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.ColorType.kRGBA_8888_ColorType)


def _grain():
    rng = np.random.default_rng(75)
    n = rng.normal(0, 1, (480, 270)).astype(np.float32)
    from scipy.ndimage import zoom as _z, gaussian_filter
    big = _z(n, 4, order=1)[:1920, :1080]
    fine = rng.normal(0, 1, (1920, 1080)).astype(np.float32)
    v = gaussian_filter(big, 3) * 0.6 + fine * 0.4
    v = (v - v.mean()) / (v.std() + 1e-6)
    a = np.clip(np.abs(v) * 9, 0, 22).astype(np.uint8)
    rgba = np.zeros((1920, 1080, 4), np.uint8)
    dark = v < 0
    rgba[..., 0] = np.where(dark, 60, 255)
    rgba[..., 1] = np.where(dark, 52, 252)
    rgba[..., 2] = np.where(dark, 40, 240)
    rgba[..., 3] = a
    return _img(rgba)


GRAIN = _grain()


def _dots(step=11, r=2.1, rgb=INK, alpha=255, angle=0):
    s = step * 2
    arr = np.zeros((s, s, 4), np.uint8)
    yy, xx = np.mgrid[0:s, 0:s] + 0.5
    m = np.zeros((s, s))
    for cx, cy in ((step / 2, step / 2), (step * 1.5, step * 1.5), (step * 1.5, step / 2), (step / 2, step * 1.5)):
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        m = np.maximum(m, np.clip(r + 0.5 - d, 0, 1))
    arr[..., 0], arr[..., 1], arr[..., 2] = rgb
    arr[..., 3] = (m * alpha).astype(np.uint8)
    return _img(arr)


DOTS_INK = _dots(10, 1.7, INK, 255)
DOTS_BLUE = _dots(12, 2.2, BLUE, 255)
DOTS_RED = _dots(10, 2.0, WARM2, 255)


def halftone(cv, path, img, a=0.25):
    p = skia.Paint(AntiAlias=True)
    p.setShader(img.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(), skia.Matrix.RotateDeg(15)))
    p.setAlphaf(clamp01(a))
    cv.drawPath(path, p)


def paper(cv, rgb=PAPER):
    cv.drawPaint(paint(rgb))


def grain(cv):
    cv.drawImage(GRAIN, 0, 0)


# ---------------------------------------------------------------- small drawings
def snowflake(cv, x, y, r, rgb=BLUE, a=1.0, w=None, rot=0.0):
    w = w or max(1.6, r * 0.16)
    p = paint(rgb, a, stroke=w)
    for k in range(6):
        th = rot + k * math.pi / 3
        dx, dy = math.cos(th), math.sin(th)
        cv.drawLine(x, y, x + dx * r, y + dy * r, p)
        for f in (0.55,):
            bx, by = x + dx * r * f, y + dy * r * f
            for s in (-1, 1):
                th2 = th + s * 0.75
                cv.drawLine(bx, by, bx + math.cos(th2) * r * 0.36, by + math.sin(th2) * r * 0.36, p)


def cloud_path(x, y, s):
    p = skia.Path()
    for cx, cy, r in ((-0.42, 0.10, 0.34), (-0.08, -0.12, 0.44), (0.36, 0.04, 0.36), (0.0, 0.18, 0.32)):
        p.addCircle(x + cx * s, y + cy * s, r * s)
    p2 = skia.Path()
    p2.addRect(skia.Rect(x - 0.62 * s, y + 0.06 * s, x + 0.66 * s, y + 0.42 * s))
    out = skia.Op(p, p2, skia.PathOp.kUnion_PathOp)
    return out


def rain_cloud(cv, x, y, s, t, a=1.0, fill=(214, 220, 226), drops=True):
    c = cloud_path(x, y, s)
    fillstroke(cv, c, fill, a, w=max(2.5, s * 0.05))
    if drops:
        pr = per(0.6)
        for i in range(5):
            dx = (-0.45 + i * 0.22) * s
            ph = ((t / pr) + i * 0.37) % 1.0
            yy = y + 0.55 * s + ph * 0.45 * s
            cv.drawLine(x + dx + 6, yy, x + dx - 4, yy + 0.16 * s, paint(BLUE, a * (1 - ph * 0.6), stroke=max(3, s * 0.06)))


def stamp(cv, t, t0, s, x, y, size=70, rgb=RED, rot=-8.0, a=1.0, d=0.28):
    k = pop(t, t0, d)
    if k <= 0:
        return
    al = a * clamp01((t - t0) / 0.06)
    w = tw(s, size) + size * 0.7
    h = size * 1.25
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    sc = 1.0 + 0.6 * (1 - min(k, 1.0)) if k < 1 else 1.0 + (k - 1) * 0.5
    cv.scale(sc, sc)
    r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -h / 2, w / 2, h / 2), 10, 10)
    cv.drawRRect(r, paint(PAPER, 0.85 * al))
    cv.drawRRect(r, paint(rgb, al, stroke=7))
    r2 = skia.RRect.MakeRectXY(skia.Rect(-w / 2 + 11, -h / 2 + 11, w / 2 - 11, h / 2 - 11), 6, 6)
    cv.drawRRect(r2, paint(rgb, al, stroke=2.5))
    T_(cv, s, 0, size * 0.36, size, rgb, al, align="c")
    cv.restore()


def kicker(cv, s, x, y, size=34, rgb=INK, a=1.0, align="l", rule=True):
    w = T_(cv, s, x, y, size, rgb, a, role=KICK, align=align, tracking=0.04)
    if rule:
        x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
        cv.drawLine(x0, y + size * 0.32, x0 + w, y + size * 0.32, paint(rgb, a, stroke=3))
    return w


# ---------------------------------------------------------------- the running number: DAYS WITHOUT SNOW
N0 = 214.0           # on frame 0 (racing); lands on 263 (Mar 18 -> Dec 6) on the stakes beat
N1 = 263.0
T_REW0 = T_BACK + 0.05
T_REW1 = END - 0.10


def days(t):
    if t < A["stakes"]:
        u = clamp01(t / A["stakes"])
        return N0 + (N1 - N0) * (u ** 1.6)
    if t < T_REW0:
        return N1
    return N1 - (N1 - N0) * smooth((t - T_REW0) / (T_REW1 - T_REW0))


def counter_box(cv, t, a=1.0):
    x, y, w, h = 90, 236, 470, 168
    n = int(round(days(t)))
    pulse = pop(t, A["stakes"] - 0.03, 0.22) * (1 - prog(t, A["stakes"] + 0.3, 0.3))
    r = skia.Rect(x, y, x + w, y + h)
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(r, paint(INK, a, stroke=4))
    cv.drawRect(skia.Rect(x, y, x + w, y + 44), paint(INK, a))
    T_(cv, "CHICAGO: DAYS WITHOUT SNOW", x + 16, y + 31, 23, WHITE, a, role=KICK2, tracking=0.02)
    scaled(cv, x + 18, y + 146, 1 + 0.10 * pulse)
    T_(cv, f"{n}", 0, 0, 104, INK, a, role=HEAD)
    cv.restore()
    lbl = "SINCE MAR 18" if t < A["stakes"] - 0.02 or t >= T_REW0 else "ON DEC 6"
    T_(cv, lbl, x + w - 18, y + 96, 30, INK2, a, role=KICK2, align="r")
    if A["stakes"] - 0.02 <= t < T_REW0:
        snowflake(cv, x + w - 52, y + 132, 20, BLUE, a * 0.9)
        cv.drawLine(x + w - 80, y + 104, x + w - 24, y + 160, paint(RED, a, stroke=6))


def record_stamp(cv, t, a=1.0):
    if A["stakes"] - 0.05 <= t < T_REW0:
        k = 1 - prog(t, S3 - 0.4, 0.3)
        stamp(cv, t, A["stakes"] - 0.04, "RECORD", 700, 328, 60, RED, -9, a * k)


# ---------------------------------------------------------------- scene 1: a Chicago street in the rain, the plow
P_WHEEL = per(0.9)
P_BEACON = per(1.2)
P_ROAD = per(0.75)
P_RAIN = per(0.55)
ROAD_Y = 1415.0


def _rain():
    rng = random.Random(9)
    return [(rng.uniform(-200, 1180), rng.uniform(0, 1920), rng.uniform(40, 90), rng.uniform(0.25, 0.55), rng.randint(1, 2))
            for _ in range(170)]


RAIN = _rain()


def rain(cv, t, a=1.0, y0=0, y1=1920):
    for x, y, L, al, sp in RAIN:
        yy = (y + 1920 * sp * (t / P_RAIN) * 0.5) % 1920
        xx = x - (yy - y) * 0.18
        if y0 <= yy <= y1:
            cv.drawLine(xx, yy, xx - L * 0.18, yy + L, paint(BLUE, a * al, stroke=3))


def _skyline():
    rng = random.Random(4)
    out = []
    x = -20
    while x < 1100:
        w = rng.uniform(70, 150)
        h = rng.uniform(150, 420)
        if 380 < x < 520:
            h = 620                              # a tall tower
        if 700 < x < 820:
            h = 520
        out.append((x, w, h, rng.random()))
        x += w + rng.uniform(-10, 14)
    return out


SKYLINE = _skyline()
HORIZON_Y = 1180.0


def street(cv, t, a=1.0):
    # sky
    cv.drawRect(skia.Rect(0, 0, 1080, HORIZON_Y), paint(SKY, a))
    halftone(cv, poly([(0, 0), (1080, 0), (1080, HORIZON_Y), (0, HORIZON_Y)]), DOTS_INK, 0.06 * a)
    # far clouds (slow, periodic drift)
    pc = per(END)
    for i, (cx, cy, s) in enumerate(((150, 600, 260), (620, 520, 330), (1000, 640, 240), (-330, 560, 300))):
        xx = (cx + 1400 * ((t / pc) % 1.0) + 200) % 1400 - 200
        cv.drawPath(cloud_path(xx, cy, s), paint((180, 190, 198), a))
    # skyline
    for x, w, h, r in SKYLINE:
        top = HORIZON_Y - h
        col = CITY if r < 0.5 else CITY2
        cv.drawRect(skia.Rect(x, top, x + w, HORIZON_Y), paint(col, a))
        cv.drawRect(skia.Rect(x, top, x + w, HORIZON_Y), paint(INK, a * 0.55, stroke=2.5))
        for wy in np.arange(top + 22, HORIZON_Y - 20, 30):
            for wx in np.arange(x + 12, x + w - 14, 22):
                cv.drawRect(skia.Rect(wx, wy, wx + 9, wy + 14), paint((206, 214, 220), a * 0.75))
        if h > 600:
            cv.drawLine(x + w / 2, top, x + w / 2, top - 90, paint(INK, a * 0.6, stroke=5))
    # grass verge + curb + road
    cv.drawRect(skia.Rect(0, HORIZON_Y, 1080, HORIZON_Y + 70), paint(GREEN, a))
    off = 1080 * ((t / P_ROAD) % 1.0) / 4
    for i in range(-2, 30):
        gx = i * 45 + off % 45
        cv.drawLine(gx, HORIZON_Y + 8, gx + 6, HORIZON_Y - 10, paint(DGREEN, a, stroke=4))
    cv.drawRect(skia.Rect(0, HORIZON_Y + 70, 1080, HORIZON_Y + 92), paint((200, 196, 186), a))
    cv.drawRect(skia.Rect(0, HORIZON_Y + 92, 1080, 1920), paint((118, 122, 126), a))
    halftone(cv, poly([(0, HORIZON_Y + 92), (1080, HORIZON_Y + 92), (1080, 1920), (0, 1920)]), DOTS_INK, 0.10 * a)
    # lane dashes (scroll left -> the plow drives right... it faces left, so the road runs right)
    dl = 270.0
    o = (dl * ((t / P_ROAD) % 1.0) * 2) % dl
    for i in range(-1, 6):
        x0 = i * dl + o - 60
        cv.drawRect(skia.Rect(x0, 1560, x0 + 150, 1580), paint(YELLOW, a))
    # puddles with ripples
    for px, py, pw in ((170, 1640, 260), (760, 1700, 320)):
        r = skia.Rect(px - pw / 2, py - 26, px + pw / 2, py + 26)
        cv.drawOval(r, paint((96, 104, 112), a))
        cv.drawOval(r, paint(LBLUE, a * 0.35, stroke=3))
        pr = per(0.8)
        for j in range(2):
            ph = ((t / pr) + j * 0.5 + px * 0.001) % 1.0
            rr = skia.Rect(px - pw * 0.4 * ph, py - 18 * ph, px + pw * 0.4 * ph, py + 18 * ph)
            cv.drawOval(rr, paint(LBLUE, a * (1 - ph) * 0.8, stroke=3))


def plow(cv, t, x, y, s, a=1.0):
    """A city snowplow truck, side view, facing left, plow blade raised (nothing to plow)."""
    bounce = 3.0 * math.sin(2 * math.pi * t / per(0.45))
    cv.save()
    cv.translate(x, y + bounce)
    cv.scale(s, s)
    OR = (232, 116, 32)
    OR2 = (205, 92, 22)
    # exhaust stack
    fillstroke(cv, poly([(434, 40), (448, 40), (448, 160), (434, 160)]), (140, 140, 140), a, w=4)
    # dump body
    body = poly([(440, 150), (985, 150), (985, 400), (440, 400)])
    fillstroke(cv, body, OR, a, w=6)
    for rx in range(500, 980, 70):
        cv.drawLine(rx, 160, rx, 392, paint(OR2, a, stroke=10))
    cv.drawRect(skia.Rect(440, 150, 985, 178), paint(OR2, a))
    cv.drawRect(skia.Rect(440, 150, 985, 400), paint(INK, a, stroke=6))
    # salt spreader at the back
    fillstroke(cv, poly([(985, 300), (1030, 300), (1018, 380), (995, 380)]), (90, 90, 92), a, w=4)
    sp = 2 * math.pi * t / per(0.3)
    cv.drawLine(1006 - 22 * math.cos(sp), 392, 1006 + 22 * math.cos(sp), 392, paint(INK, a, stroke=6))
    # cab + hood
    cab = poly([(228, 96), (420, 96), (430, 110), (430, 400), (160, 400), (160, 250), (228, 230)])
    fillstroke(cv, cab, OR, a, w=6)
    fillstroke(cv, poly([(250, 118), (404, 118), (404, 236), (250, 236)]), (176, 196, 210), a, w=5)
    for k in range(4):                                     # rain streaks on the window
        cv.drawLine(276 + k * 34, 128 + (k % 2) * 30, 266 + k * 34, 178 + (k % 2) * 30, paint(WHITE, a * 0.7, stroke=3))
    cv.drawLine(300, 300, 360, 300, paint(INK, a, stroke=5))      # door handle
    cv.drawLine(244, 250, 244, 396, paint(OR2, a, stroke=4))
    cv.drawLine(428, 110, 428, 396, paint(OR2, a, stroke=4))
    fillstroke(cv, poly([(150, 318), (182, 318), (182, 352), (150, 352)]), YELLOW, a, w=4)   # headlight
    # beacon on the roof: a flat amber dome with turning stripes (printed, no glow)
    fillstroke(cv, poly([(300, 96), (344, 96), (344, 84), (300, 84)]), (60, 60, 60), a, w=3)
    dome = skia.Path()
    dome.addArc(skia.Rect(298, 46, 346, 110), 180, 180)
    dome.close()
    fillstroke(cv, dome, YELLOW, a, w=4)
    ph = (t / P_BEACON) % 1.0
    for k in range(2):
        xx = 300 + 44 * ((ph + k * 0.5) % 1.0)
        cv.save()
        cv.clipPath(dome, True)
        cv.drawRect(skia.Rect(xx - 6, 40, xx + 6, 100), paint(ORANGE, a))
        cv.restore()
    cv.drawPath(dome, paint(INK, a, stroke=4))
    # chassis + bumper
    cv.drawRect(skia.Rect(150, 396, 1000, 432), paint((52, 52, 54), a))
    cv.drawRect(skia.Rect(112, 340, 160, 420), paint((70, 70, 72), a))
    # plow arm + raised blade (a curved moldboard)
    fillstroke(cv, poly([(60, 300), (124, 338), (124, 372), (60, 344)]), (70, 70, 72), a, w=4)
    blade = smooth_path([(-40, 150), (-10, 210), (18, 300), (40, 400), (74, 430), (90, 396), (70, 320), (52, 230), (36, 150), (12, 124)], close=True)
    fillstroke(cv, blade, (44, 46, 50), a, w=5)
    cv.drawLine(36, 410, 86, 426, paint(YELLOW, a, stroke=8))
    for mx in (-30, 30):                                   # plow marker poles
        cv.drawLine(mx, 150, mx - 4, 30, paint(INK, a, stroke=5))
        cv.drawCircle(mx - 4, 30, 9, paint(RED, a))
    # wheels
    ang = 360.0 * (t / P_WHEEL)
    for wx in (300, 770, 892):
        cv.drawCircle(wx, 452, 76, paint((34, 34, 36), a))
        cv.drawCircle(wx, 452, 76, paint(INK, a, stroke=5))
        cv.drawCircle(wx, 452, 36, paint((190, 190, 186), a))
        cv.save()
        cv.translate(wx, 452)
        cv.rotate(-ang)
        for k in range(5):
            th = k * 2 * math.pi / 5
            cv.drawCircle(22 * math.cos(th), 22 * math.sin(th), 5, paint(INK, a))
        cv.drawLine(-30, 0, 30, 0, paint((120, 120, 116), a, stroke=3))
        cv.restore()
    # spray off the back wheels (periodic)
    pr = per(0.4)
    for j in range(6):
        ph = ((t / pr) + j / 6) % 1.0
        sx = 960 + 80 * ph
        sy = 500 - 60 * math.sin(math.pi * ph)
        cv.drawCircle(sx, sy, 7 * (1 - ph) + 2, paint(LBLUE, a * (1 - ph)))
    cv.restore()


HOOK_Y = 470


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    size = 110
    r = skia.Rect(70, HOOK_Y - 4, 1010, HOOK_Y + 252)
    cv.drawRect(skia.Rect(r.left() + 10, r.top() + 10, r.right() + 10, r.bottom() + 10), paint(INK, a * 0.85))
    cv.drawRect(r, paint(WHITE, a))
    cv.drawRect(r, paint(INK, a, stroke=5))
    T_(cv, "WHERE IS", 90, HOOK_Y + 112, size, INK, a)
    w = T_(cv, "CHICAGO'S ", 90, HOOK_Y + 112 + size * 1.02, size, INK, a)
    w2 = T_(cv, "SNOW?", 90 + w, HOOK_Y + 112 + size * 1.02, size, BLUE, a)
    yy = HOOK_Y + 112 + size * 1.02 + 22
    cv.drawPath(smooth_path([(96 + w, yy), (90 + w + w2 * 0.5, yy + 10), (90 + w + w2 + 6, yy - 2)]), paint(BLUE, a, stroke=10))


def scene1(cv, t, a):
    if a <= 0:
        return
    street(cv, t, a)
    rain(cv, t, a * 0.9, 0, 1920)
    plow(cv, t, 100, 905, 0.95, a)


# ---------------------------------------------------------------- scene 2: the record page (140 winters, the date ruler)
def day_x(day):        # day 0 = Oct 1; Dec 15 = day 75
    return 120 + (day / 75.0) * 820


D_OCT31, D_DEC5, D_DEC6 = 30, 65, 66
GRID = [(140 + (i % 20) * 41.5, 690 + (i // 20) * 38) for i in range(140)]


def scene2(cv, t, a):
    if a <= 0:
        return
    paper(cv)
    # headline
    k0 = prog(t, S2 - 0.02, 0.08)
    T_(cv, "CHICAGO'S FIRST SNOWFLAKE", 90, 520, 66, INK, a * k0)
    cv.drawLine(90, 548, 990, 548, paint(INK, a * k0, stroke=4))
    cv.drawLine(90, 556, 990, 556, paint(INK, a * k0, stroke=1.5))
    # 140 winters, one flake each, all by Dec 5
    k1 = prog(t, S2, 1.6, ease=lambda u: u)
    n_on = int(140 * k1)
    T_(cv, "140", 90, 650, 86, BLUE, a * prog(t, S2 - 0.02, 0.1))
    T_(cv, "WINTERS ON RECORD, 1886-2025", 250, 640, 34, INK, a * prog(t, S2, 0.2), role=KICK2)
    T_(cv, "EVERY ONE HAD ITS FIRST FLAKE BY DEC 5", 250, 676, 26, INK2, a * prog(t, A["records"], 0.3), role=BODY)
    for i, (gx, gy) in enumerate(GRID):
        if i < n_on:
            snowflake(cv, gx, gy + 18, 14, BLUE, a, w=3.2, rot=0.3 * i)
        else:
            cv.drawCircle(gx, gy + 18, 3, paint(INK2, a * 0.35))
    # the empty 2026 slot
    k26 = prog(t, A["records"] + 0.2, 0.3)
    if k26 > 0:
        bx, by = 140 - 18, 690 + 7 * 38 + 6
        r = skia.Rect(bx, by, bx + 178, by + 50)
        pe = paint(RED, a * k26, stroke=4)
        pe.setPathEffect(skia.DashPathEffect.Make([12, 8], 0))
        cv.drawRect(r, pe)
        T_(cv, "2026: NONE", bx + 89, by + 37, 30, RED, a * k26, align="c")
    # the date ruler
    kr = prog(t, A["first"] - 0.35, 0.35)
    if kr > 0:
        ar = a * kr
        y = 1120
        cv.drawLine(day_x(0), y, day_x(75), y, paint(INK, ar, stroke=5))
        for dd, lab in ((0, "OCT 1"), (31, "NOV 1"), (61, "DEC 1")):
            cv.drawLine(day_x(dd), y - 16, day_x(dd), y + 16, paint(INK, ar, stroke=4))
            T_(cv, lab, day_x(dd), y + 56, 30, INK2, ar, role=KICK2, align="c")
        for dd in range(0, 76, 5):
            cv.drawLine(day_x(dd), y - 7, day_x(dd), y + 7, paint(INK, ar, stroke=2))
        # normal first flake
        xn = day_x(D_OCT31)
        snowflake(cv, xn, y - 46, 22, BLUE, ar, w=4)
        T_(cv, "NORMAL: OCT 31", xn, y - 86, 30, BLUE, ar, role=KICK2, align="c")
        # old record flag (Dec 5, 1999)
        xr = day_x(D_DEC5)
        tip = prog(t, A["never"] + 0.05, 0.35)
        cv.save()
        cv.translate(xr, y)
        cv.rotate(28 * tip)
        cv.drawLine(0, 0, 0, -150, paint(INK, ar, stroke=5))
        fillstroke(cv, poly([(0, -150), (96, -128), (0, -106)]), RED, ar, w=3)
        cv.restore()
        T_(cv, "OLD RECORD", xr - 16, y - 112, 30, RED, ar, role=KICK2, align="r")
        T_(cv, "DEC 5, 1999", xr - 16, y - 78, 30, RED, ar, role=KICK2, align="r")
        # the 2026 marker slides from Oct 31 to Dec 6
        u = smooth((t - (A["first"] + 0.15)) / (A["late"] - A["first"] - 0.1))
        xm = day_x(lerp(D_OCT31, D_DEC6 + 0.6, u))
        km = prog(t, A["first"], 0.25)
        if km > 0:
            cv.drawRect(skia.Rect(day_x(D_OCT31), y - 6, xm, y + 6), paint(RED, ar * km * 0.85))
            pin = poly([(xm, y - 8), (xm - 22, y + 40), (xm + 22, y + 40)])
            fillstroke(cv, pin, RED, ar * km, w=3)
            T_(cv, "2026", xm, y + 100, 40, RED, ar * km, align="c")
            T_(cv, "NO SNOW YET", xm, y + 140, 28, RED, ar * km, role=KICK2, align="c")
        stamp(cv, t, A["never"] + 0.08, "NEVER THIS LATE", 540, 830, 72, RED, -6, a)


# ---------------------------------------------------------------- scenes 3-4: the bathtub becomes the Pacific
def water_geom(t):
    """(x0, x1, ybot, ysurf_mean, tilt, warm_left, warm_right) for the water body; tilt > 0: higher on the left."""
    m = smooth((t - S4) / 0.9)                          # tub -> ocean
    x0, x1 = lerp(185, 60, m), lerp(895, 1020, m)
    ybot, ysurf = lerp(1095, 1160, m), lerp(860, 865, m)
    # wind pushes the warm layer west (left); in scene 4 the winds weaken and it sloshes east (right)
    p1 = smooth((t - A["blow"] - 0.3) / (A["piles"] - A["blow"] + 0.2))
    tilt = 26 * p1
    wl, wr = lerp(70, 128, p1), lerp(70, 22, p1)
    if t >= S4:
        p2 = smooth((t - A["sloshed"] + 0.15) / 1.3)
        tilt = lerp(tilt, -6, p2)
        wl, wr = lerp(wl, 40, p2), lerp(wr, 112, p2)
        wob = 6 * math.sin(2 * math.pi * (t - A["sloshed"]) / 0.9) * math.exp(-max(0.0, t - A["sloshed"] - 0.8)) * (t > A["sloshed"])
        tilt += wob
    return x0, x1, ybot, ysurf, tilt, wl, wr, m


def surf_y(x, x0, x1, ysurf, tilt, t, amp=7.0):
    u = (x - x0) / (x1 - x0)
    pw = per(1.1)
    return ysurf - tilt * (1 - 2 * u) + amp * math.sin(2 * math.pi * (u * 3 - t / pw))


def water(cv, t, a):
    x0, x1, ybot, ysurf, tilt, wl, wr, m = water_geom(t)
    xs = np.linspace(x0, x1, 60)
    top = [(x, surf_y(x, x0, x1, ysurf, tilt, t)) for x in xs]
    body = poly(top + [(x1, ybot), (x0, ybot)])
    cv.drawPath(body, paint(COLD, a))
    halftone(cv, body, DOTS_INK, 0.08 * a)
    warm = [(x, y + lerp(wl, wr, (x - x0) / (x1 - x0))) for x, y in top]
    wp = poly(top + warm[::-1])
    cv.drawPath(wp, paint(WARM, a))
    halftone(cv, wp, DOTS_RED, 0.25 * a)
    cv.drawPath(poly(warm, close=False), paint(WARM2, a, stroke=4))
    cv.drawPath(poly(top, close=False), paint(INK, a, stroke=5))
    return x0, x1, ybot, ysurf, tilt, wl, wr, m


def wind(cv, t, a, x0, x1, y, strength=1.0, label=None):
    """Streaks flowing right-to-left (east to west) over the water; no arrowheads."""
    if a <= 0 or strength <= 0.01:
        return
    pw = per(0.7)
    for row in range(3):
        yy = y - row * 34
        for j in range(5):
            ph = ((t / pw) + j / 5 + row * 0.13) % 1.0
            xh = x1 - (x1 - x0) * ph
            L = 150 * strength
            al = a * min(1.0, 4 * ph, 4 * (1 - ph)) * (0.1 + 0.9 * strength ** 1.5)
            pth = smooth_path([(xh + L, yy + 6), (xh + L * 0.5, yy - 4), (xh, yy)])
            cv.drawPath(pth, paint(INK, al, stroke=5 * (0.6 + 0.4 * strength)))
            cv.drawCircle(xh, yy, 4.5, paint(INK, al))
    if label:
        T_(cv, label, (x0 + x1) / 2, y - 120, 40, INK, a, role=KICK, align="c", tracking=0.03)


def tub(cv, a):
    if a <= 0:
        return
    outer = smooth_path([(150, 780), (170, 1110), (230, 1160), (850, 1160), (910, 1110), (930, 780)])
    rim = poly([(130, 770), (950, 770), (950, 800), (130, 800)])
    cv.save()
    shell = skia.Path(outer)
    shell.lineTo(930, 780)
    shell.lineTo(150, 780)
    shell.close()
    inner = smooth_path([(185, 800), (200, 1080), (250, 1105), (830, 1105), (880, 1080), (895, 800)])
    inner.close()
    ring = skia.Op(shell, inner, skia.PathOp.kDifference_PathOp)
    fillstroke(cv, ring, WHITE, a, w=6)
    fillstroke(cv, rim, WHITE, a, w=6)
    for fx in (240, 840):                                    # claw feet
        fillstroke(cv, smooth_path([(fx - 30, 1150), (fx - 36, 1200), (fx - 10, 1214), (fx + 10, 1214), (fx + 36, 1200), (fx + 30, 1150)], close=True), (200, 170, 70), a, w=5)
    # faucet at the left end
    fillstroke(cv, poly([(160, 700), (178, 700), (178, 772), (160, 772)]), (190, 190, 186), a, w=4)
    fillstroke(cv, poly([(160, 700), (240, 700), (240, 718), (160, 718)]), (190, 190, 186), a, w=4)
    cv.restore()


def lands(cv, t, a):
    if a <= 0:
        return
    # west (Asia / Australia) and east (South America, the Andes)
    west = poly([(-20, 760), (40, 742), (78, 762), (120, 790), (120, 1240), (-20, 1240)])
    east = poly([(960, 790), (990, 700), (1015, 650), (1040, 690), (1060, 720), (1100, 740), (1100, 1240), (960, 1240)])
    fillstroke(cv, west, GREEN, a, w=5)
    fillstroke(cv, east, GREEN, a, w=5)
    cv.drawRect(skia.Rect(-20, 1160, 1100, 1260), paint((150, 132, 100), a))
    cv.drawLine(-20, 1160, 1100, 1160, paint(INK, a, stroke=5))
    T_(cv, "ASIA, AUSTRALIA", 96, 1222, 34, WHITE, a, role=KICK2)
    T_(cv, "SOUTH AMERICA", 984, 1222, 34, WHITE, a, role=KICK2, align="r")


def storm_cloud(cv, t, x, y, s, a):
    if a <= 0:
        return
    pr = per(2.0)
    bob = 6 * math.sin(2 * math.pi * t / pr)
    fillstroke(cv, cloud_path(x, y + bob, s), (232, 232, 228), a, w=5)
    fillstroke(cv, poly([(x - 0.7 * s, y + bob + 0.40 * s), (x + 0.75 * s, y + bob + 0.40 * s), (x + 0.6 * s, y + bob + 0.55 * s), (x - 0.55 * s, y + bob + 0.55 * s)]), (170, 176, 182), a, w=4)
    for i in range(4):
        ph = ((t / per(0.5)) + i * 0.27) % 1.0
        dx = (-0.45 + i * 0.3) * s
        yy = y + bob + 0.62 * s + ph * 70
        cv.drawLine(x + dx, yy, x + dx - 8, yy + 26, paint(BLUE, a * (1 - ph), stroke=5))


def scene34(cv, t, a):
    if a <= 0:
        return
    paper(cv)
    m = smooth((t - S4) / 0.9)
    # headline
    if t < S4 + 0.3:
        k = prog(t, S3, 0.25) * (1 - prog(t, S4 - 0.1, 0.3))
        T_(cv, "BLOW ACROSS A BATHTUB", 90, 560, 70, INK, a * k)
        cv.drawLine(90, 588, 990, 588, paint(INK, a * k, stroke=4))
    k4 = prog(t, A["pacific"] - 0.15, 0.3)
    if k4 > 0:
        T_(cv, "THE PACIFIC OCEAN", 90, 560, 70, INK, a * k4)
        cv.drawLine(90, 588, 990, 588, paint(INK, a * k4, stroke=4))
        T_(cv, "SEEN FROM THE SIDE, ALONG THE EQUATOR", 90, 636, 28, INK2, a * k4, role=BODY)
    lands(cv, t, a * m)
    x0, x1, ybot, ysurf, tilt, wl, wr, mm = water(cv, t, a)
    tub(cv, a * (1 - m))
    # the wind: your breath, then the trade winds; they weaken on "weakened"
    st = 1.0
    if t >= S4:
        st = 1.0 - 0.8 * smooth((t - A["weakened"] + 0.1) / 0.6)
    kw = prog(t, A["blow"] - 0.05, 0.25)
    lab = None
    if t < S4 + 0.2:
        lab = "YOUR BREATH" if kw > 0 else None
        wind(cv, t, a * kw * (1 - m), 240, 860, 750, 1.0, None)
        T_(cv, "YOUR BREATH", 540, 668, 40, INK, a * kw * (1 - prog(t, S4 - 0.1, 0.3)), role=KICK, align="c")
    kt = prog(t, A["trade"] - 0.05, 0.3)
    if t >= S4 - 0.1:
        wind(cv, t, a * kt, 160, 940, 792, st)
        lbl = "TRADE WINDS" if t < A["weakened"] - 0.1 else "TRADE WINDS: WEAK"
        T_(cv, lbl, 540, 690, 40, INK if st > 0.5 else RED, a * kt, role=KICK, align="c")
    # labels on the water
    kp = prog(t, A["piles"] - 0.1, 0.3)
    if kp > 0 and t < A["sloshed"] - 0.2:
        xl = x0 + 40
        T_(cv, "WARM WATER", xl, ysurf - tilt + 56, 34, WHITE, a * kp, role=KICK)
        T_(cv, "PILES UP HERE", xl, ysurf - tilt + 94, 30, WHITE, a * kp, role=KICK2)
    ks = prog(t, A["sloshed"] + 0.25, 0.35)
    if ks > 0:
        T_(cv, "WARM WATER", x1 - 40, ysurf + tilt + 56, 34, WHITE, a * ks, role=KICK, align="r")
        T_(cv, "SLOSHES EAST", x1 - 40, ysurf + tilt + 94, 30, WHITE, a * ks, role=KICK2, align="r")
    kc = prog(t, A["piles"] + 0.4, 0.4) * m
    if t > S4:
        T_(cv, "COLD WATER", 540, ybot - 40, 32, WHITE, a * m * 0.95, role=KICK, align="c")
    # the storm cloud rides on the warm water (heat and moisture rise into the air)
    if t >= S4:
        p2 = smooth((t - A["sloshed"] + 0.15) / 1.3)
        cx = lerp(230, 790, p2)
        storm_cloud(cv, t, cx, 740 - 20 * p2, 92 + 22 * p2, a * prog(t, S4 + 0.3, 0.4))


# ---------------------------------------------------------------- scenes 5-7: the weather map
GEO = json.load(open(os.path.join(HERE, "geo.json")))


def merc(lat):
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def mp(lon, lat):
    """map units: x = longitude (0-360, Pacific-centred), y = -Mercator latitude (degrees)."""
    return ((lon + 360) % 360, -merc(max(-80, min(80, lat))))


def _country_paths():
    out = {}
    for name, rings in GEO.items():
        p = skia.Path()
        for ring in rings:
            pts = [mp(lo, la) for lo, la in ring]
            p.addPoly([skia.Point(*q) for q in pts], True)
        out[name] = p
    return out


CP = _country_paths()
LAKES = {
    "Superior": [(46.6, -92.1), (47.0, -91.0), (47.8, -89.9), (48.0, -89.0), (48.8, -88.2), (48.6, -87.0), (48.0, -85.0), (47.3, -84.6), (46.5, -84.5), (46.4, -85.5), (46.7, -86.5), (46.4, -87.4), (46.8, -88.2), (46.9, -89.5), (46.6, -90.8)],
    "Michigan": [(41.62, -87.3), (42.0, -87.65), (42.6, -87.82), (43.4, -87.9), (44.5, -87.5), (45.2, -87.4), (45.8, -86.6), (45.95, -85.6), (45.8, -84.8), (45.2, -85.4), (44.8, -86.0), (44.0, -86.5), (43.2, -86.3), (42.3, -86.3), (41.8, -86.7)],
    "Huron": [(45.9, -84.6), (46.1, -83.8), (45.9, -82.5), (45.3, -81.6), (44.5, -81.6), (43.3, -81.7), (43.0, -82.4), (43.6, -82.6), (44.0, -83.0), (44.2, -83.5), (44.9, -83.3), (45.4, -83.9), (45.8, -84.3)],
    "Erie": [(41.7, -83.4), (42.0, -83.1), (42.5, -81.5), (42.8, -80.2), (42.9, -79.0), (42.6, -79.2), (42.1, -80.3), (41.5, -81.6), (41.4, -82.7)],
    "Ontario": [(43.2, -79.8), (43.6, -79.4), (44.0, -77.5), (44.2, -76.4), (43.5, -76.2), (43.3, -77.6), (43.3, -79.0)],
}
LAKE_P = skia.Path()
for _ring in LAKES.values():
    LAKE_P.addPoly([skia.Point(*mp(lo, la)) for la, lo in _ring], True)
CHI = mp(-87.63, 41.88)
NINO = (mp(-170, 5), mp(-120, -5))                    # Nino-3.4: 5N-5S, 170W-120W

# camera keyframes: (lon centre, lat centre, px per degree), screen centre (540, 900)
CAM_NA = (262.0, 40.0, 15.5)
CAM_PAC = (228.0, 20.0, 6.6)
CAM_STRIP = (213.0, 2.0, 12.5)


def cam_at(t):
    c = CAM_NA
    if t >= S6:
        u = smooth((t - S6 - 0.1) / 1.2)
        c = tuple(lerp(CAM_NA[i], CAM_PAC[i], u) for i in range(3))
    if t >= A["wider"] - 0.5:
        u = smooth((t - A["wider"] + 0.5) / 1.1)
        c = tuple(lerp(c[i], CAM_STRIP[i], u) for i in range(3))
    if t >= S7:
        u = smooth((t - S7) / 1.4)
        c = tuple(lerp(c[i], CAM_PAC[i], u) for i in range(3))
    return c


def to_screen(c, pt):
    lon, lat, k = c
    cx, cy = mp(lon, lat)
    # zoom in log space would be nicer; linear is fine for these short moves
    return (540 + (pt[0] - cx) * k, 900 + (pt[1] - cy) * k)


def jet_pts(u):
    """jet stream (lon, lat): normal track across the northern US -> El Nino track across the southern US."""
    north = [(-132, 51), (-118, 49), (-104, 46), (-92, 46.5), (-80, 47.5), (-66, 49)]
    south = [(-132, 36), (-118, 33.5), (-104, 31.5), (-92, 31), (-80, 32.5), (-66, 36)]
    return [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(north, south)]


def us_true_scale(k):
    """The lower 48 drawn to true scale at the equator (sinusoidal: x shrinks by cos(lat)), in screen px at k px/deg."""
    rings = [r for r in GEO["United States of America"] if min(p[0] for p in r) > 230 and max(p[1] for p in r) < 50]
    lon0, lat0 = 262.0, 38.5
    out = skia.Path()
    for ring in rings:
        pts = [((lo - lon0) * math.cos(math.radians(la)) * k, -(la - lat0) * k) for lo, la in ring]
        out.addPoly([skia.Point(*q) for q in pts], True)
    return out


def front(cv, pts, a, rgb=BLUE, size=20, side=1):
    """a cold front: a line with triangles on one side."""
    path = smooth_path(pts)
    cv.drawPath(path, paint(rgb, a, stroke=7))
    meas = skia.PathMeasure(path, False)
    L = meas.getLength()
    d = 30.0
    while d < L - 20:
        pos, tan = meas.getPosTan(d)
        px, py = pos.x(), pos.y()
        tx, ty = tan.x(), tan.y()
        nx, ny = -ty * side, tx * side
        tri = poly([(px - tx * size * 0.6, py - ty * size * 0.6), (px + tx * size * 0.6, py + ty * size * 0.6), (px + nx * size, py + ny * size)])
        cv.drawPath(tri, paint(rgb, a))
        d += size * 2.6


def map_layer(cv, t, a):
    c = cam_at(t)
    lon, lat, k = c
    cx, cy = mp(lon, lat)
    cv.drawPaint(paint(SEA, a))
    halftone(cv, poly([(0, 0), (1080, 0), (1080, 1920), (0, 1920)]), DOTS_BLUE, 0.12 * a)
    cv.save()
    cv.translate(540, 900)
    cv.scale(k, k)
    cv.translate(-cx, -cy)
    for name, p in CP.items():
        fill = LAND
        if name == "Canada":
            fill = (226, 232, 236)
        elif name == "United States of America":
            fill = (241, 226, 182)
        cv.drawPath(p, paint(fill, a))
    for name, p in CP.items():
        cv.drawPath(p, paint(INK, a * 0.85, stroke=2.4 / k))
    cv.drawPath(LAKE_P, paint(SEA, a))
    cv.drawPath(LAKE_P, paint(INK, a * 0.7, stroke=1.6 / k))
    # equator
    pe = paint(INK2, a * 0.6, stroke=2.0 / k)
    pe.setPathEffect(skia.DashPathEffect.Make([10 / k, 8 / k], 0))
    cv.drawLine(100, 0, 330, 0, pe)
    cv.restore()
    return c


def map_scenes(cv, t, a):
    if a <= 0:
        return
    c = map_layer(cv, t, a)
    k = c[2]
    S = lambda lo, la: to_screen(c, mp(lo, la))
    in6 = smooth((t - S6 - 0.1) / 1.2)
    # ---- scene 5: jet stream, cold air, Chicago
    a5 = a * (1 - prog(t, A["strip"] - 0.6, 0.5))
    al5 = a5 * (1 - prog(t, S6, 0.35))
    if a5 > 0:
        kc = prog(t, A["cold"] - 0.15, 0.4)
        if kc > 0:   # the cold air mass held in Canada
            blob = [S(lo, la) for lo, la in [(-128, 62), (-110, 64), (-90, 63), (-72, 61), (-64, 55), (-74, 51.5), (-90, 51), (-106, 52.5), (-122, 54.5)]]
            bp = smooth_path(blob, close=True)
            cv.drawPath(bp, paint(LBLUE, a5 * kc * 0.85))
            halftone(cv, bp, DOTS_BLUE, 0.35 * a5 * kc)
            for i, (lo, la) in enumerate([(-108, 57.5), (-92, 60.0), (-80, 60.5), (-70, 58.0)]):
                sx, sy = S(lo, la)
                snowflake(cv, sx, sy, 18 + 3 * (i % 2), BLUE, a5 * kc, w=4, rot=0.2 * i + 0.3 * math.sin(t))
            sx, sy = S(-94, 56.4)
            T_(cv, "COLD AIR", sx, sy, 48, BLUE, al5 * kc, role=KICK, align="c")
            fr = [S(lo, la) for lo, la in [(-124, 50.5), (-110, 50), (-96, 49.6), (-84, 49.2), (-72, 49.0)]]
            front(cv, fr, a5 * kc, BLUE, 18, side=1)
            ks = prog(t, A["canada"] - 0.1, 0.35)
            if ks > 0:
                sx, sy = S(-94, 54.2)
                T_(cv, "STAYS IN CANADA", sx, sy, 38, INK, al5 * ks, role=KICK, align="c")
        # jet stream ribbon: north (normal) -> bent south on "bent"/"south"
        u = smooth((t - A["bent"] + 0.05) / (A["south"] - A["bent"] + 0.55))
        kj = prog(t, S5 + 0.1, 0.35)
        if kj > 0:
            if u > 0.02:
                ghost = smooth_path([S(*q) for q in jet_pts(0.0)])
                pg = paint(INK2, a5 * kj * 0.55, stroke=5)
                pg.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
                cv.drawPath(ghost, pg)
                gx, gy = S(-73, 50.5)
                T_(cv, "NORMAL", gx, gy, 28, INK2, al5 * kj * 0.8 * clamp01(u * 3), role=KICK2, align="c")
            jp = smooth_path([S(*q) for q in jet_pts(u)])
            cv.drawPath(jp, paint(INK, a5 * kj, stroke=30))
            cv.drawPath(jp, paint(WHITE, a5 * kj, stroke=20))
            pf = paint(BLUE, a5 * kj, stroke=8)
            ph = (t / per(0.6)) % 1.0
            pf.setPathEffect(skia.DashPathEffect.Make([28, 26], -54 * ph))
            cv.drawPath(jp, pf)
            lx, ly = S(-112, lerp(49, 33.5, u) + 4.0)
            T_(cv, "JET STREAM", lx, ly - 18, 42, INK, al5 * kj, role=KICK, align="c")
            # storms ride the southern track
            kst = prog(t, A["south"] + 0.1, 0.4)
            if kst > 0:
                for lo, la in ((-101, 31.0), (-85, 31.6)):
                    sx, sy = S(lo, la + 2.2)
                    T_(cv, "L", sx, sy, 64, RED, al5 * kst, align="c")
                sx, sy = S(-93, 25.5)
                T_(cv, "STORMS GO SOUTH", sx, sy, 34, RED, al5 * kst, role=KICK, align="c")
        # Chicago: rain, not snow
        kch = prog(t, S5 + 0.2, 0.3)
        if kch > 0:
            sx, sy = to_screen(c, CHI)
            cv.drawCircle(sx, sy, 11, paint(RED, a5 * kch))
            cv.drawCircle(sx, sy, 11, paint(INK, a5 * kch, stroke=3))
            T_(cv, "CHICAGO", sx + 18, sy + 40, 34, INK, a5 * kch * (1 - in6), role=KICK)
            rain_cloud(cv, sx + 4, sy - 70, 70 * (k / 15.5) ** 0.5, t, a5 * kch * (1 - in6))
    # ---- scene 6: the strip of warm ocean, the US to scale, +4 F
    if t >= S6:
        kchi = prog(t, A["chicago"] - 0.1, 0.3)
        sx, sy = to_screen(c, CHI)
        if kchi > 0:
            cv.drawCircle(sx, sy, 12, paint(RED, a * kchi))
            cv.drawCircle(sx, sy, 12 + 18 * pop(t, A["chicago"], 0.4), paint(RED, a * kchi * (1 - prog(t, A["chicago"] + 0.3, 0.4)), stroke=4))
            T_(cv, "CHICAGO", sx - 18, sy - 18, 34, INK, a * kchi * in6 * (1 - prog(t, A["wider"] - 0.6, 0.4)), role=KICK, align="r")
        ksp = prog(t, A["strip"] - 0.1, 0.45)
        (nx0, ny0), (nx1, ny1) = to_screen(c, NINO[0]), to_screen(c, NINO[1])
        if ksp > 0:
            r = skia.Rect(nx0, ny0, lerp(nx0, nx1, smooth(ksp)), ny1)
            rp = poly([(r.left(), r.top()), (r.right(), r.top()), (r.right(), r.bottom()), (r.left(), r.bottom())])
            cv.drawPath(rp, paint(WARM, a))
            halftone(cv, rp, DOTS_RED, 0.35 * a)
            cv.drawPath(rp, paint(INK, a, stroke=4))
            # a dashed tie from Chicago to the strip
            kt = prog(t, A["strip"] + 0.1, 0.5) * (1 - prog(t, A["wider"] - 0.5, 0.4))
            if kt > 0:
                pl = paint(INK, a * kt, stroke=4)
                pl.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
                mx, my = (nx0 + nx1) / 2, ny0
                pth = smooth_path([(sx, sy), (lerp(sx, mx, 0.5) + 40, lerp(sy, my, 0.5) - 60), (mx, my - 6)])
                cv.drawPath(pth, pl)
            kl = prog(t, A["strip"] + 0.2, 0.3)
            ly = ny1 + 70 + (190 - 70) * prog(t, A["wider"] - 0.1, 0.9)
            k7 = 1 - prog(t, S7 - 0.1, 0.4)
            T_(cv, "THIS STRIP OF OCEAN", (nx0 + nx1) / 2, ly, 44 if k < 10 else 50, INK, a * kl * k7, role=KICK, align="c")
        # the US to scale, laid on the strip
        ku = prog(t, A["wider"] - 0.1, 0.9)
        kfade = 1 - prog(t, A["four"] - 0.3, 0.4)
        if ku > 0 and kfade > 0:
            usp = us_true_scale(k)
            mx, my = (nx0 + nx1) / 2, (ny0 + ny1) / 2
            ux, uy = to_screen(c, mp(-98.5, 38.5))
            px, py = lerp(ux, mx, smooth(ku)), lerp(uy, my - 0, smooth(ku))
            cv.save()
            cv.translate(px, py)
            cv.drawPath(usp, paint(LBLUE, a * 0.6 * kfade))
            cv.drawPath(usp, paint(INK, a * kfade, stroke=3.5))
            cv.restore()
            kw = prog(t, A["states"] - 0.1, 0.3)
            T_(cv, "THE WHOLE US, TO SCALE", mx, ny0 - 210, 44, BLUE, a * kw * kfade, role=KICK, align="c")
        kw2 = prog(t, A["states"] - 0.1, 0.3)
        if kw2 > 0:
            T_(cv, "ABOUT 3,500 MILES WIDE", (nx0 + nx1) / 2, ny1 + 240, 36, INK2, a * kw2 * (1 - prog(t, S7 - 0.1, 0.4)), role=KICK2, align="c")
        # the answer: +4 F warmer than normal
        k4 = pop(t, A["four"] - 0.05, 0.4)
        if k4 > 0 and t < S7 + 0.6:
            a4 = a * clamp01(k4 * 2) * (1 - prog(t, S7, 0.4))
            cv.save()
            cv.translate(540, 740)
            cv.scale(0.7 + 0.3 * k4, 0.7 + 0.3 * k4)
            w = tw("+4°F", 230)
            r = skia.Rect(-w / 2 - 40, -230, w / 2 + 40, 92)
            cv.drawRect(r, paint(WHITE, a4))
            cv.drawRect(r, paint(INK, a4, stroke=5))
            T_(cv, "+4°F", 0, 0, 230, RED, a4, align="c")
            T_(cv, "WARMER THAN NORMAL", 0, 62, 40, INK, a4, role=KICK, align="c")
            cv.restore()
    # ---- scene 7: the headline
    if t >= S7:
        kh = pop(t, S7 + 0.05, 0.4) * (1 - prog(t, A["snowplows"] - 0.25, 0.3))
        if kh > 0:
            ah = a * clamp01(kh * 2)
            cv.save()
            cv.translate(540, 740)
            cv.scale(0.75 + 0.25 * kh, 0.75 + 0.25 * kh)
            r = skia.Rect(-450, -240, 450, 150)
            cv.drawRect(skia.Rect(-440, -230, 460, 160), paint(INK, ah * 0.85))
            cv.drawRect(r, paint(WHITE, ah))
            cv.drawRect(r, paint(INK, ah, stroke=6))
            cv.drawRect(skia.Rect(-450, -240, 450, -190), paint(INK, ah))
            T_(cv, "WEATHER EXTRA", 0, -203, 32, WHITE, ah, role=KICK, align="c", tracking=0.08)
            T_(cv, "EL NIÑO", 0, 2, 150, RED, ah, align="c")
            T_(cv, "ONE OF THE STRONGEST", 0, 66, 36, INK, ah * prog(t, A["strongest"] - 0.1, 0.3), role=KICK, align="c")
            T_(cv, "EVER MEASURED (SINCE 1950)", 0, 114, 36, INK, ah * prog(t, A["measured"] - 0.1, 0.3), role=KICK, align="c")
            cv.restore()


# ---------------------------------------------------------------- word-by-word captions (A8)
CAP_Y = 1395
CAP_MAX_W = 820
CAP_SIZE = 82
CAP_ROLE = "Inter-Black"
CAP_END = END - 0.5                       # nothing at the loop seam

SHOW = {"FOUR": "4", "NINOS": "NIÑOS", "NINO'S": "NIÑOS", "NIÑO'S": "NIÑOS"}


def _clean(w):
    w = w.strip().upper().replace("’", "'")
    w = w.strip(",.;:!?\"")
    return SHOW.get(w, w)


def _chunks():
    out = []
    for key, ws in words_abs():
        if key == "hook":                 # the hook words are on screen already (frame 0 must match the loop end)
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
                cv.drawRect(skia.Rect(x - 6, CAP_Y + 10, x + ww + 6, CAP_Y + 20), paint(BLUE, k))
            cv.drawString(wd, x, CAP_Y, f, paint(BLUE if on else INK, k))
            x += ww + sp


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    paper(cv)
    # scene 1 at the start and again at the end (the loop)
    a1 = win(t, -1, S2, 0, 0.0)
    a1b = prog(t, A["snowplows"] - 0.15, 0.35)
    if a1 > 0 or a1b > 0:
        scene1(cv, t, 1.0)
    else:
        if t < S3 + 0.3:
            scene2(cv, t, 1.0)
        if S3 <= t < S5 + 0.4:
            cv.saveLayerAlpha(None, int(255 * prog(t, S3, 0.3)))
            scene34(cv, t, 1.0)
            cv.restore()
        if t >= S5:
            cv.saveLayerAlpha(None, int(255 * prog(t, S5, 0.4)))
            map_scenes(cv, t, 1.0)
            cv.restore()
    if S2 <= t < A["snowplows"] + 0.2 and a1b > 0:
        cv.saveLayerAlpha(None, int(255 * a1b))
        scene1(cv, t, 1.0)
        cv.restore()
    grain(cv)
    hk = 1.0 if t < A["stakes"] - 0.02 else prog(t, T_BACK, 0.6)
    hook_block(cv, t, hk)
    counter_box(cv, t)
    record_stamp(cv, t)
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.7, A["stakes"] + 0.25, A["records"] + 0.3, A["never"] + 0.4,
                                                    A["late"] + 0.5, A["bathtub"] + 0.3, A["far"] + 0.2, A["pacific"] + 0.3,
                                                    A["weakened"] + 0.5, A["america"] + 0.3, A["bent"] + 0.2, A["south"] + 0.8,
                                                    A["canada"] + 0.4, A["chicago"] + 0.4, A["strip"] + 0.8, A["wider"] + 0.9,
                                                    A["four"] + 0.5, A["strongest"] + 0.3, A["measured"] + 0.6,
                                                    A["snowplows"] + 0.6, END - 1 / FPS]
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
                        os.path.join(HERE, "v075.silent.mp4")], check=True)
        print("v075.silent.mp4", NF, "frames")
