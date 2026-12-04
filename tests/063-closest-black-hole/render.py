"""063 "Spot the black hole." (NEWS, daily current-affairs explainer, made 4 Dec 2026 for Sat 5 Dec).

ESA's Gaia Data Release 4 (Wed Dec 2, 2026): 23 new dormant black holes, found because their companion stars wobble;
the closest known black hole, Gaia BH21, is about 650 light-years away (about 10 Suns; event horizon ~37 miles wide).
Frame 0 = a big telescope lens full of drifting stars, one of which circles an empty spot (the viewer's task).
Everyday example: a glow stick spun on a string in the dark (you can't see the hand, but the light circles it).
Running number: stars tracked by Gaia (climbs toward 2 billion). Answer in the last ~3 s: the star circling nothing.
SCIENCE tag, Neon Eclipse (kit/brand.py), word-by-word captions (4 Dec action A8), stakes beat <= 1.5 s (A9).

    python3 render.py stills | big t... | part k n | concat n
"""
import sys, os, math, random, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END, S1, S2, S3, S4, S5, T_BACK, words_abs

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))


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


def scaled(cv, x, y, s):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)


def per(n_approx):
    """A period that tiles the loop: END / round(END / n_approx)."""
    return END / max(1, round(END / n_approx))


def star(cv, x, y, r, rgb=B.STAR, a=1.0, halo=1.0):
    if a <= 0:
        return
    if halo > 0:
        cv.drawCircle(x, y, r * 3.2, paint(rgb, 0.22 * a * halo, blur=r * 1.6))
    cv.drawCircle(x, y, r * 1.5, paint(rgb, 0.55 * a, blur=r * 0.5))
    cv.drawCircle(x, y, r, paint(B.FLARE, a))


# ---------------------------------------------------------------- the lens: frame 0 and the answer
LC = (540.0, 1160.0)
LR = 380.0
P_BH = per(2.1)                          # the black hole's star: one circle every ~2.1 s
BH_REL = (150.0, -122.0)                 # orbit centre inside the lens (the invisible black hole)
BH_ORB = 19.0


def _field():
    rnd = random.Random(63)
    tints = [B.STAR] * 7 + [B.CYAN, B.CYAN, B.ULTRAVIOLET, B.HAZE, B.HAZE]
    out = []
    while len(out) < 230:
        rr = LR * 1.25 * math.sqrt(rnd.random())
        th = rnd.uniform(0, 2 * math.pi)
        x, y = rr * math.cos(th), rr * math.sin(th)
        if math.hypot(x - BH_REL[0], y - BH_REL[1]) < 55:
            continue
        u = rnd.random()
        r = 1.3 + 2.0 * rnd.random() if u < 0.74 else 3.4 + 2.6 * rnd.random() if u < 0.94 else 6.5 + 4.5 * rnd.random()
        out.append((x, y, r, rnd.choice(tints), rnd.uniform(0.45, 1.0), rnd.uniform(0, 2 * math.pi), rnd.choice((1, 2))))
    return out


FIELD = _field()


def bh_star_rel(t):
    th = 2 * math.pi * t / P_BH + 0.6
    return BH_REL[0] + BH_ORB * math.cos(th), BH_REL[1] + BH_ORB * 0.8 * math.sin(th)


def drift(t):
    return 9 * math.sin(2 * math.pi * t / END), 6 * math.sin(4 * math.pi * t / END + 0.7)


def lens(cv, t, a=1.0, z=1.0, focus=None, reveal=0.0, ring_flash=0.0):
    """The telescope view: a disc of stars (periodic over the loop), zoom z about `focus` (screen point)."""
    if a <= 0:
        return
    cx, cy = LC
    fx, fy = focus or LC
    cv.save()
    cv.clipPath(circle_path(cx, cy, LR), doAntiAlias=True)
    cv.drawCircle(cx, cy, LR, paint(B.VOID, a))
    cv.drawCircle(cx, cy, LR, paint(B.NIGHT, 0.9 * a, shader=skia.GradientShader.MakeRadial(
        skia.Point(cx, cy), LR, [B.col(B.NIGHT, 1.0), B.col(B.VOID, 1.0)], [0.0, 1.0])))
    cv.save()
    cv.translate(fx, fy)
    cv.scale(z, z)
    cv.translate(-fx, -fy)
    dx, dy = drift(t)
    ox, oy = cx + dx, cy + dy
    # a faint Milky Way band across the lens
    band = B.path_of([(ox - 520, oy + 330), (ox + 520, oy - 260)])
    cv.drawPath(band, paint(B.ULTRAVIOLET, 0.22 * a, stroke=300, blur=80))
    cv.drawPath(band, paint(B.MAGENTA, 0.10 * a, stroke=130, blur=45))
    cv.drawPath(band, paint(B.CYAN, 0.05 * a, stroke=40, blur=25))
    for x, y, r, rgb, base, ph, k in FIELD:
        tw = 0.78 + 0.22 * math.sin(2 * math.pi * k * t / END + ph)
        star(cv, ox + x, oy + y, r, rgb, a * base * tw, halo=1.0 if r > 3.5 else 0.0)
    bx, by = bh_star_rel(t)
    star(cv, ox + bx, oy + by, 4.6, B.STAR, a * 0.95, halo=0.8)
    if reveal > 0:                                   # the answer: the black hole at the centre of the circle
        hx, hy = ox + BH_REL[0], oy + BH_REL[1]
        pth = paint(B.HAZE, 0.8 * a * reveal, stroke=1.6 / z)
        pth.setPathEffect(skia.DashPathEffect.Make([5 / z, 4 / z], 0))
        cv.drawOval(skia.Rect.MakeLTRB(hx - BH_ORB, hy - BH_ORB * 0.8, hx + BH_ORB, hy + BH_ORB * 0.8), pth)
        cv.drawCircle(hx, hy, 7.5, paint(B.ULTRAVIOLET, 0.55 * a * reveal, blur=4))
        cv.drawCircle(hx, hy, 5.5, paint(B.VOID, a * reveal))
        cv.drawCircle(hx, hy, 6.2, paint(B.CYAN, 0.9 * a * reveal, stroke=1.2))
    cv.restore()
    # the scan: a soft sweep turning around the lens (periodic)
    ang = 360.0 * t / per(3.2)
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(ang)
    sh = skia.GradientShader.MakeSweep(0, 0, [B.col(B.CYAN, 0.0), B.col(B.CYAN, 0.0), B.col(B.CYAN, 0.20)],
                                       [0.0, 0.82, 1.0])
    cv.drawCircle(0, 0, LR, paint(B.CYAN, a, shader=sh))
    cv.drawLine(0, 0, LR, 0, paint(B.CYAN, 0.35 * a, stroke=2))
    cv.restore()
    cv.restore()
    # the lens ring with ticks (turning slowly, periodic)
    glow_stroke(cv, circle_path(cx, cy, LR), B.CYAN, 4 + 3 * ring_flash, a=a, glow=0.8 + ring_flash)
    rot = 2 * math.pi * t / END
    for j in range(72):
        th = rot + 2 * math.pi * j / 72
        l = 16 if j % 6 == 0 else 7
        c, s = math.cos(th), math.sin(th)
        cv.drawLine(cx + (LR + 10) * c, cy + (LR + 10) * s, cx + (LR + 10 + l) * c, cy + (LR + 10 + l) * s,
                    paint(B.HAZE, 0.7 * a, stroke=2))
    for j in range(4):                                  # crosshair stubs
        th = math.pi / 2 * j
        c, s = math.cos(th), math.sin(th)
        cv.drawLine(cx + (LR - 30) * c, cy + (LR - 30) * s, cx + (LR - 6) * c, cy + (LR - 6) * s, paint(B.CYAN, 0.8 * a, stroke=3))


def bh_screen(t, z, focus):
    """Screen position of the black hole's star and of the (invisible) black hole for a lens zoom."""
    dx, dy = drift(t)
    fx, fy = focus
    bx, by = bh_star_rel(t)
    sx, sy = LC[0] + dx + bx, LC[1] + dy + by
    hx, hy = LC[0] + dx + BH_REL[0], LC[1] + dy + BH_REL[1]
    return (fx + z * (sx - fx), fy + z * (sy - fy)), (fx + z * (hx - fx), fy + z * (hy - fy))


# ---------------------------------------------------------------- top block: counter + hook
V0, V1 = 61_000_000, 1_950_000_000


def stars_tracked(t):
    tb = A["billion"]
    if t <= tb:
        u = clamp01(t / tb) ** 0.8
        return V0 * (V1 / V0) ** u
    return 2e9 - (2e9 - V1) * math.exp(-(t - tb) / 5.0)   # nearly 2 billion, still ticking


def counter(cv, t, a=1.0, pulse=0.0):
    n = int(stars_tracked(max(0.0, t)))
    label(cv, "STARS TRACKED BY GAIA", 90, 372, B.HAZE, 26, a)
    scaled(cv, 90, 446, 1 + 0.08 * pulse)
    text(cv, f"{n:,}", 0, 0, "mono", 62, B.STAR, a)
    cv.restore()


def hook_block(cv, t, a=1.0, dy=0.0):
    if a <= 0:
        return
    s = 1.0 + 0.014 * math.sin(2 * math.pi * t / per(2.4))
    scaled(cv, 90, 592 + dy, s)
    text(cv, "SPOT THE", 0, 0, "display", 118, B.STAR, a)
    gradient_text(cv, "BLACK HOLE.", 0, 152, "display_black", B.fit(["BLACK HOLE."], "display_black", 140, 845), a)
    cv.restore()


# ---------------------------------------------------------------- scene 1: frame 0, the stakes beat
def z1(t):
    return 1.0 + 0.32 * pop(t, A["stakes"] - 0.04, 0.32)


def scene1(cv, t, a):
    if a <= 0:
        return
    B.horizon(cv, rise=1.0, top=1548, sun_r=210, sun_dy=70, a=a)
    ks = pop(t, A["stakes"] - 0.02, 0.28)
    lens(cv, t, a, z=z1(t), focus=LC, ring_flash=0.8 * ks * (1 - prog(t, A["stakes"] + 0.3, 0.5)))
    if ks > 0:
        scaled(cv, 90, 700, 0.75 + 0.25 * ks)
        gradient_text(cv, "INVISIBLE.", 0, 0, "display_black", B.fit(["INVISIBLE."], "display_black", 124, 840), a * clamp01(ks * 2))
        cv.restore()
    kn = prog(t, A["nolight"] - 0.1, 0.3)
    if kn > 0:
        label(cv, "IT GIVES OFF NO LIGHT", 90, 770, B.STAR, 32, a * kn)


# ---------------------------------------------------------------- scene 2: the galaxy, 23 new black holes
GC = (540.0, 1030.0)
GR = 450.0
GY = 0.48                                 # tilt: the disc seen at an angle


def _arms():
    rnd = random.Random(7)
    pts = []
    for arm in range(4):
        base = arm * math.pi / 2
        major = arm % 2 == 0
        for i in range(260 if major else 150):
            u = rnd.random()
            rr = GR * (0.12 + 0.88 * u)
            th = base + 2.6 * math.log(rr / (GR * 0.12) + 1) + rnd.gauss(0, 0.16 if major else 0.2)
            rr += rnd.gauss(0, 12)
            rgb = rnd.choice([B.STAR, B.HAZE, B.ULTRAVIOLET, B.CYAN, B.HAZE])
            pts.append((rr, th, rnd.uniform(1.2, 3.4), rgb, rnd.uniform(0.35, 0.95)))
    for i in range(160):                   # the bulge
        rr = abs(rnd.gauss(0, GR * 0.1))
        pts.append((rr, rnd.uniform(0, 2 * math.pi), rnd.uniform(1.2, 2.8), rnd.choice([B.STAR, B.HAZE]), rnd.uniform(0.4, 1.0)))
    return pts


ARMS = _arms()
SUN_G = (0.0, 0.58)                       # the Sun: 58 % out from the centre, facing us


def _bhs():
    rnd = random.Random(23)
    out = []
    for i in range(26):
        rr = GR * (0.04 + 0.21 * math.sqrt(rnd.random()))
        th = rnd.uniform(0, 2 * math.pi)
        out.append((rr * math.cos(th), rr * math.sin(th), i < 3))
    out.sort(key=lambda p: math.hypot(p[0], p[1]))
    return out


BHS = _bhs()


def g_xy(rr, th, rot):
    return GC[0] + rr * math.cos(th + rot), GC[1] + GY * rr * math.sin(th + rot)


def gaia_craft(cv, x, y, s, a=1.0, t=0.0):
    """ESA's Gaia, schematic: the wide round sunshield seen at an angle, the cylinder on top, a scan beam."""
    if a <= 0:
        return
    cv.drawOval(skia.Rect.MakeXYWH(x - 80 * s, y - 16 * s, 160 * s, 32 * s), paint(B.NIGHT, a))
    glow_stroke(cv, skia.Path().addOval(skia.Rect.MakeXYWH(x - 80 * s, y - 16 * s, 160 * s, 32 * s)), B.CYAN, 3 * s, a=a, glow=0.7)
    body = skia.Rect.MakeXYWH(x - 26 * s, y - 62 * s, 52 * s, 50 * s)
    cv.drawRect(body, paint(B.NIGHT, a))
    cv.drawRect(body, paint(B.STAR, a, stroke=2.5 * s))
    cv.drawOval(skia.Rect.MakeXYWH(x - 26 * s, y - 70 * s, 52 * s, 16 * s), paint(B.STAR, a, stroke=2.5 * s))


def scene2(cv, t, a):
    if a <= 0:
        return
    rot = 0.06 * (t - S1)
    s_in = 0.92 + 0.08 * prog(t, S1, 0.6)
    cv.save()
    cv.translate(GC[0], GC[1])
    cv.scale(s_in, s_in)
    cv.translate(-GC[0], -GC[1])
    cv.drawOval(skia.Rect.MakeLTRB(GC[0] - GR * 0.3, GC[1] - GR * 0.3 * GY, GC[0] + GR * 0.3, GC[1] + GR * 0.3 * GY),
                paint(B.HAZE, 0.35 * a, blur=40))
    cv.drawOval(skia.Rect.MakeLTRB(GC[0] - GR * 0.95, GC[1] - GR * 0.95 * GY, GC[0] + GR * 0.95, GC[1] + GR * 0.95 * GY),
                paint(B.ULTRAVIOLET, 0.08 * a, blur=60))
    for rr, th, r, rgb, al in ARMS:
        x, y = g_xy(rr, th, rot)
        cv.drawCircle(x, y, r, paint(rgb, al * a))
    cv.drawCircle(GC[0], GC[1], 26, paint(B.STAR, 0.5 * a, blur=16))
    # the Sun and the black holes around it (positions schematic)
    sx, sy = g_xy(GR * SUN_G[1], math.pi / 2, 0)
    k23 = clamp01((t - A["n23"] + 0.05) / 0.9)
    for i, (bx, by, old) in enumerate(BHS):
        x, y = sx + bx, sy + GY * by
        if old:
            ka = prog(t, A["gaia"], 0.3)
            if ka > 0:
                cv.drawCircle(x, y, 5, paint(B.HAZE, a * ka))
        else:
            kd = clamp01((k23 * 23 - (i - 3)) * 1.5) if k23 > 0 else 0.0
            if kd > 0:
                cv.drawCircle(x, y, 12 * kd, paint(B.CYAN, 0.35 * a * kd, blur=5))
                cv.drawCircle(x, y, 5, paint(B.FLARE, a * kd))
    cv.drawCircle(sx, sy, 10, paint(B.SUN_PINK, a))
    cv.drawCircle(sx, sy, 22, paint(B.SUN_PINK, 0.35 * a, blur=8))
    cv.restore()
    sx2, sy2 = GC[0] + (sx - GC[0]) * s_in, GC[1] + (sy - GC[1]) * s_in
    label(cv, "US", sx2 + 26, sy2 + 60, B.STAR, 26, a)
    # Gaia scanning from above right
    kg = prog(t, A["gaia"] - 0.15, 0.35)
    if kg > 0:
        gx, gy = 850, 560
        for j in (-1, 1):
            u = 0.5 + 0.5 * math.sin(2 * math.pi * (t - S1) / 1.6 + j)
            ex, ey = 300 + 420 * u, 1010 + 60 * j
            p = skia.Path()
            p.moveTo(gx, gy + 6); p.lineTo(ex - 40, ey); p.lineTo(ex + 40, ey); p.close()
            cv.drawPath(p, paint(B.CYAN, 0.10 * a * kg, blur=6))
        gaia_craft(cv, gx, gy, 0.9, a * kg, t)
        label(cv, "GAIA", gx, gy + 56, B.STAR, 26, a * kg, align="c")
    kw = prog(t, A["week"] - 0.1, 0.3)
    if kw > 0:
        B.pill(cv, "THIS WEEK: DEC 2", 90, 510, B.TOPIC["SCIENCE"], 30, a * kw)
    kn = pop(t, A["n23"] - 0.08, 0.4)
    if kn > 0:
        scaled(cv, 90, 720, 0.7 + 0.3 * kn)
        gradient_text(cv, "23 NEW", 0, 0, "display_black", 132, a * clamp01(kn * 2))
        cv.restore()
        label(cv, "SLEEPING BLACK HOLES", 90, 780, B.STAR, 30, a * prog(t, A["n23"] + 0.25, 0.3))


# ---------------------------------------------------------------- scene 3: the glow stick in the dark
HC = (540.0, 975.0)
HRAD = 232.0
W_SPIN = 2 * math.pi / 0.95


def stick_angle(t):
    return W_SPIN * (t - S2) - 1.2


def hand(cv, a):
    if a <= 0:
        return
    x0, y0 = HC
    arm = skia.Path()                                    # the forearm, coming up from the bottom right
    arm.moveTo(x0 + 18, y0 + 40); arm.lineTo(x0 + 70, y0 + 8); arm.lineTo(x0 + 330, y0 + 600); arm.lineTo(x0 + 190, y0 + 600)
    arm.close()
    cv.drawPath(arm, paint(B.NIGHT, a))
    for p0, p1 in (((x0 + 18, y0 + 40), (x0 + 190, y0 + 600)), ((x0 + 70, y0 + 8), (x0 + 330, y0 + 600))):
        glow_stroke(cv, B.path_of([p0, p1]), B.HAZE, 3, a=a, glow=0.3, core=False)
    fist = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 40, y0 - 52, 112, 104), 38, 38)
    cv.drawRRect(fist, paint(B.NIGHT, a))
    cv.drawRRect(fist, paint(B.HAZE, a, stroke=3.5))
    for j in range(4):                                   # four curled fingers on the front of the fist
        fr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 58, y0 - 48 + j * 24, 52, 24), 12, 12)
        cv.drawRRect(fr, paint(B.NIGHT, a))
        cv.drawRRect(fr, paint(B.HAZE, a, stroke=3))
    th = skia.Path()                                     # the thumb over the fingers
    th.moveTo(x0 + 30, y0 - 50); th.cubicTo(x0 + 5, y0 - 70, x0 - 50, y0 - 66, x0 - 52, y0 - 40)
    glow_stroke(cv, th, B.HAZE, 3.5, a=a, glow=0.3, core=False)


def scene3(cv, t, a):
    if a <= 0:
        return
    kd = prog(t, A["dark"] - 0.1, 0.45)                 # lights off
    kh = prog(t, A["hand"] - 0.1, 0.4)
    th = stick_angle(t)
    sx, sy = HC[0] + HRAD * math.cos(th), HC[1] + HRAD * math.sin(th)
    # the room light (before "dark"): a soft wash and the hand
    if kd < 1:
        cv.drawCircle(HC[0], HC[1], 560, paint(B.DUSK, 0.55 * a * (1 - kd), blur=120))
    hand(cv, a * (1 - 0.94 * kd))
    cv.drawLine(HC[0], HC[1], sx, sy, paint(B.HAZE, a * (1 - 0.95 * kd), stroke=2.5))
    # the light trail: longer after the lights go off (long exposure)
    span = 120 + 240 * kd
    n = 60
    for j in range(n):
        u = j / n
        a0 = th - math.radians(span) * (1 - u)
        a1 = th - math.radians(span) * (1 - (j + 1) / n)
        p = skia.Path()
        p.addArc(skia.Rect.MakeLTRB(HC[0] - HRAD, HC[1] - HRAD, HC[0] + HRAD, HC[1] + HRAD), math.degrees(a0), math.degrees(a1 - a0) + 0.5)
        al = a * (0.15 + 0.85 * u) * (0.85 + 0.15 * kd)
        cv.drawPath(p, paint(B.CYAN, 0.35 * al, stroke=26, blur=10, cap="butt"))
        cv.drawPath(p, paint(B.CYAN, al, stroke=7, cap="butt"))
    # the glow stick: a capsule along the circle
    cv.save()
    cv.translate(sx, sy)
    cv.rotate(math.degrees(th) + 90)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-46, -11, 92, 22), 11, 11)
    cv.drawRRect(rr, paint(B.CYAN, 0.6 * a, blur=14))
    cv.drawRRect(rr, paint(B.CYAN, a))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-38, -4, 76, 8), 4, 4), paint(B.FLARE, 0.9 * a))
    cv.restore()
    # the invisible hand, marked
    if kh > 0:
        pd = paint(B.STAR, 0.85 * a * kh, stroke=3)
        pd.setPathEffect(skia.DashPathEffect.Make([12, 10], t * 30 % 22))
        cv.drawCircle(HC[0], HC[1], 70, pd)
        text(cv, "?", HC[0], HC[1] + 26, "display", 72, B.STAR, a * kh, align="c")
        label(cv, "YOUR HAND", HC[0], HC[1] + 118, B.STAR, 28, a * kh, align="c")
    kc = pop(t, A["circling"] - 0.05, 0.35) * (1 - prog(t, A["circling"] + 0.4, 0.5))
    if kc > 0:
        glow_stroke(cv, circle_path(HC[0], HC[1], HRAD), B.CYAN, 4, a=a * kc, glow=1.2)
    # words on screen
    kt = prog(t, A["trick"] - 0.12, 0.3) * (1 - prog(t, A["dark"] - 0.2, 0.25))
    if kt > 0:
        text(cv, "HERE'S THE TRICK.", 90, 620, "display", B.fit(["HERE'S THE TRICK."], "display", 82, 840), B.STAR, a * kt)
    kg = prog(t, A["glow"] - 0.1, 0.3) * (1 - prog(t, A["dark"] - 0.2, 0.25))
    if kg > 0:
        B.pill(cv, "GLOW STICK ON A STRING", 90, 668, B.CYAN, 28, a * kg)
    kdk = prog(t, A["dark"] - 0.1, 0.3) * (1 - prog(t, A["hand"] - 0.15, 0.25))
    if kdk > 0:
        text(cv, "LIGHTS OFF.", 90, 620, "display", 82, B.STAR, a * kdk)
    if kh > 0:
        text(cv, "CAN'T SEE THE HAND.", 90, 620, "display", B.fit(["CAN'T SEE THE HAND."], "display", 82, 840), B.STAR, a * kh)
        kc2 = prog(t, A["circling"] - 0.1, 0.3)
        if kc2 > 0:
            gradient_text(cv, "THE LIGHT CIRCLES IT.", 90, 712, "display_black", B.fit(["THE LIGHT CIRCLES IT."], "display_black", 70, 840), a * kc2)


# ---------------------------------------------------------------- scenes 4-5: a star circling nothing; the black hole
C3 = (540.0, 1050.0)
EA, EB, ETILT = 300.0, 125.0, math.radians(-16)
P3 = 2.4


def orbit_xy(ph):
    x, y = EA * math.cos(ph), EB * math.sin(ph)
    c, s = math.cos(ETILT), math.sin(ETILT)
    return C3[0] + x * c - y * s, C3[1] + x * s + y * c


def bg_stars(cv, t, a, seed=5, n=95):
    rnd = random.Random(seed)
    band = B.path_of([(-100, 1380), (1180, 760)])         # a faint Milky Way band behind the orbit
    cv.drawPath(band, paint(B.ULTRAVIOLET, 0.13 * a, stroke=320, blur=90))
    for _ in range(n):
        x, y = rnd.uniform(40, 1040), rnd.uniform(520, 1500)
        r = rnd.uniform(1.4, 4.0) if rnd.random() < 0.85 else rnd.uniform(4.5, 7.5)
        ph = rnd.uniform(0, 6.3)
        star(cv, x, y, r, rnd.choice([B.STAR, B.HAZE, B.CYAN]), a * rnd.uniform(0.3, 0.75) * (0.8 + 0.2 * math.sin(3 * t + ph)),
             halo=1.0 if r > 4.4 else 0)


def scene45(cv, t, a):
    if a <= 0:
        return
    bg_stars(cv, t, a)
    ph = 2 * math.pi * (t - S3) / P3 + 2.4
    # Gaia's measured positions: dots left along the path
    kdots = prog(t, A["tracked"] - 0.1, 0.3)
    if kdots > 0:
        for j in range(26):
            pj = ph - j * 0.24
            if pj < 2.4:
                break
            x, y = orbit_xy(pj)
            cv.drawCircle(x, y, 4.5, paint(B.CYAN, a * kdots * (1 - j / 26)))
    ko = prog(t, A["nothing"] - 0.4, 0.5)
    if ko > 0:
        po = paint(B.HAZE, 0.6 * a * ko, stroke=2.5)
        po.setPathEffect(skia.DashPathEffect.Make([10, 10], 0))
        pts = [orbit_xy(2 * math.pi * i / 120) for i in range(121)]
        cv.drawPath(B.path_of(pts), po)
    # the empty centre, then the black hole
    kn = prog(t, A["nothing"] - 0.1, 0.35)
    kb = prog(t, A["closest"] - 0.05, 0.5)
    if kn > 0 and kb < 1:
        aa = a * kn * (1 - kb)
        for j in range(4):
            th = math.pi / 2 * j + math.pi / 4
            c, s = math.cos(th), math.sin(th)
            cv.drawLine(C3[0] + 22 * c, C3[1] + 22 * s, C3[0] + 52 * c, C3[1] + 52 * s, paint(B.STAR, aa, stroke=3.5))
        label(cv, "NOTHING THERE?", C3[0], C3[1] - 72, B.STAR, 28, aa, align="c")
    ksq = prog(t, A["crushed"] - 0.1, 0.6)
    if kb > 0:
        rbh = 74 * (1 - 0.45 * ksq) * (0.6 + 0.4 * kb)
        cv.drawCircle(C3[0], C3[1], rbh * 2.1, paint(B.ULTRAVIOLET, 0.22 * a * kb, blur=rbh * 0.7))
        cv.drawCircle(C3[0], C3[1], rbh, paint(B.VOID, a * kb))
        glow_stroke(cv, circle_path(C3[0], C3[1], rbh + 3), B.CYAN, 3.5, a=a * kb,
                    shader=B.gradient(C3[0] - rbh, C3[0] + rbh), glow=0.9)
    # the star (drawn after the black hole: it passes in front)
    sx, sy = orbit_xy(ph)
    star(cv, sx, sy, 15, B.STAR, a, halo=1.2)
    # 10 Suns flying in and getting crushed
    ks = prog(t, A["suns"] - 0.15, 0.4)
    if ks > 0:
        for j in range(10):
            th = 2 * math.pi * j / 10 - math.pi / 2 + 0.3 * (t - A["suns"])
            rr = 345 * (1 - 0.86 * ksq)
            x, y = C3[0] + rr * math.cos(th), C3[1] + 25 + 0.55 * rr * math.sin(th)
            r = 34 * (1 - 0.85 * ksq) * (0.5 + 0.5 * ks)
            al = a * ks * (1 - prog(t, A["crushed"] + 0.25, 0.4))
            if al > 0:
                cv.drawCircle(x, y, r * 1.3, paint(B.MAGENTA, 0.25 * al, blur=r * 0.5))
                glow_stroke(cv, circle_path(x, y, r), B.SUN_PINK, 4, a=al, glow=0.7)
    # words on screen
    kt = pop(t, A["billion"] - 0.08, 0.4) * (1 - prog(t, A["nothing"] - 0.2, 0.25))
    if kt > 0:
        scaled(cv, 90, 700, 0.7 + 0.3 * kt)
        gradient_text(cv, "2 BILLION STARS", 0, 0, "display_black", B.fit(["2 BILLION STARS"], "display_black", 120, 840), a * clamp01(kt * 2))
        cv.restore()
    kc = prog(t, A["nothing"] - 0.15, 0.3) * (1 - prog(t, S4 + 0.05, 0.25))
    if kc > 0:
        text(cv, "A FEW CIRCLE", 90, 620, "display", 84, B.STAR, a * kc)
        gradient_text(cv, "NOTHING.", 0 + 90, 730, "display_black", 120, a * kc)
    k10 = pop(t, A["suns"] - 0.1, 0.4) * (1 - prog(t, A["m37"] - 0.25, 0.2))
    if k10 > 0:
        label(cv, "THE CLOSEST ONE WEIGHS", 90, 590, B.HAZE, 28, a * k10)
        scaled(cv, 90, 730, 0.7 + 0.3 * k10)
        gradient_text(cv, "10 SUNS", 0, 0, "display_black", 140, a * clamp01(k10 * 2))
        cv.restore()
        label(cv, "ONE SUN: 865,000 MILES WIDE", 90, 800, B.STAR, 28, a * prog(t, A["suns"] + 0.3, 0.3))
    k37 = pop(t, A["m37"] - 0.1, 0.4)
    if k37 > 0:
        label(cv, "ALL 10, CRUSHED INTO", 90, 590, B.HAZE, 28, a * clamp01(k37 * 2))
        scaled(cv, 90, 730, 0.7 + 0.3 * k37)
        gradient_text(cv, "37 MILES", 0, 0, "display_black", 140, a * clamp01(k37 * 2))
        cv.restore()
        label(cv, "WIDE (ITS EVENT HORIZON)", 90, 800, B.STAR, 28, a * prog(t, A["m37"] + 0.3, 0.3))


# ---------------------------------------------------------------- scene 6: back to the lens, the answer, into frame 0
def z6(t):
    return 1.0 + 1.1 * (1 - prog(t, A["ly650"] + 0.9, END - A["ly650"] - 1.1))


def scene6(cv, t, a):
    if a <= 0:
        return
    focus = (LC[0] + BH_REL[0], LC[1] + BH_REL[1])
    z = z6(t)
    B.horizon(cv, rise=1.0, top=1548, sun_r=210, sun_dy=70, a=a)
    kr = prog(t, S5 + 0.1, 0.4) * (1 - prog(t, T_BACK - 0.2, 0.45))
    lens(cv, t, a, z=z, focus=focus, reveal=kr)
    (sx, sy), (hx, hy) = bh_screen(t, z, focus)
    if kr > 0:
        B.eclipse_ring(cv, hx, hy, (BH_ORB + 16) * z, a=a * kr, w=4, dot=False)
        lw = B.measure("THE STAR CIRCLING NOTHING", "mono", 26, 0.2)
        lx, ly = min(max(hx, 90 + lw / 2), 930 - lw / 2), hy + (BH_ORB + 16) * z + 52
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lx - lw / 2 - 18, ly - 34, lw + 36, 50), 14, 14),
                     paint(B.VOID, 0.75 * a * kr))
        label(cv, "THE STAR CIRCLING NOTHING", lx, ly, B.STAR, 26, a * kr, align="c")
    k6 = pop(t, A["ly650"] - 0.1, 0.4) * (1 - prog(t, T_BACK - 0.3, 0.3))
    if k6 > 0:
        label(cv, "CLOSEST BLACK HOLE EVER FOUND", 90, 560, B.HAZE, 28, a * clamp01(k6 * 2))
        scaled(cv, 90, 690, 0.7 + 0.3 * k6)
        gradient_text(cv, "650", 0, 0, "display_black", 140, a * clamp01(k6 * 2))
        cv.restore()
        text(cv, "LIGHT-YEARS", 90 + B.measure("650", "display_black", 140) + 28, 690, "display", 52, B.STAR, a * clamp01(k6 * 2))
        label(cv, "OLD RECORD: 1,560 LIGHT-YEARS", 90, 760, B.STAR, 28, a * prog(t, A["ly650"] + 0.5, 0.3))


# ---------------------------------------------------------------- word-by-word captions (A8)
CAP_Y = 1352
CAP_MAX_W = 860
CAP_SIZE = 90
CAP_ROLE = "Inter-Black"


SHOW = {"SONS": "SUNS", "TWO": "2"}         # Whisper's homophone / number words, shown as the script has them


def _clean(w):
    w = w.strip().upper().replace("’", "'")
    w = w.strip(",.;:!?\"")
    return SHOW.get(w, w)


def _chunks():
    out = []
    for key, ws in words_abs():
        if key == "hook":                 # the hook words are on screen already (frame 0 must match the loop end)
            continue
        m = []                            # "light" + "years" -> one caption word "LIGHT-YEARS"
        for w in ws:
            if m and _clean(w[0]) == "YEARS" and _clean(m[-1][0]) == "LIGHT":
                m[-1] = ("light-years" + w[0].strip()[5:], m[-1][1], w[2])
            else:
                m.append(w)
        ws = m
        cur = []
        for i, (w, s, e) in enumerate(ws):
            cur.append((_clean(w), s, e))
            brk = w.strip()[-1:] in ",.?!" or len(cur) == 3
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
        res.append((t0, t1, ch))
    return res


CHUNKS = _chunks()


def captions(cv, t):
    for t0, t1, ch in CHUNKS:
        if not (t0 <= t < t1):
            continue
        ws = [w for w, _, _ in ch]
        s = " ".join(ws)
        gaps = 0.16 * (len(ws) - 1)                        # extra word gap (em), so the scaled active word never touches
        size = min(CAP_SIZE, CAP_SIZE * CAP_MAX_W / max(1.0, B.measure(s, CAP_ROLE, CAP_SIZE) + gaps * CAP_SIZE))
        w = B.measure(s, CAP_ROLE, size) + gaps * size
        k = clamp01((t - t0) / 0.08) * clamp01((t1 - t) / 0.06)
        x0 = 540 - w / 2
        padx, h = 34, size * 1.38
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - padx, CAP_Y - size * 0.98, w + 2 * padx, h), 26, 26)
        cv.drawRRect(rr, paint(B.VOID, 0.78 * k))
        cv.drawRRect(rr, paint(B.DUSK, 0.9 * k, stroke=2))
        sp = B.measure(" ", CAP_ROLE, size) + 0.16 * size
        x = x0
        f = B.font(CAP_ROLE, round(size, 1))
        for (wd, ws_, we) in ch:
            ww = B.measure(wd, CAP_ROLE, size)
            on = ws_ - 0.03 <= t < max(we, ws_ + 0.12)
            sc = 1.06 if on else 1.0
            cv.save()
            cv.translate(x + ww / 2, CAP_Y - size * 0.35)
            cv.scale(sc, sc)
            cv.translate(-(x + ww / 2), -(CAP_Y - size * 0.35))
            cv.drawString(wd, x + 3, CAP_Y + 5, f, paint(B.VOID, 0.9 * k, blur=5))
            cv.drawString(wd, x, CAP_Y, f, paint(B.CYAN if on else B.STAR, k))
            cv.restore()
            x += ww + sp


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    pulse = pop(t, A["billion"] - 0.05, 0.3) * (1 - prog(t, A["billion"] + 0.5, 0.4))
    a1 = win(t, -1, S1 + 0.1, 0, 0.3)
    scene1(cv, t, a1)
    scene2(cv, t, win(t, S1, S2 + 0.1, 0.3, 0.3))
    scene3(cv, t, win(t, S2, S3 + 0.1, 0.3, 0.3))
    scene45(cv, t, win(t, S3, S5 + 0.1, 0.3, 0.3))
    scene6(cv, t, win(t, S5, END + 1, 0.3, 0))
    out = prog(t, A["stakes"] - 0.16, 0.14)              # the hook is gone before "INVISIBLE." lands (no overlap)
    back = prog(t, T_BACK, 0.75)
    hook_block(cv, t, max(1 - out, back) if t < S1 else back, dy=-70 * out if t < S1 else 0.0)
    B.topic_tag(cv, "SCIENCE")
    B.watermark(cv)
    counter(cv, t, pulse=pulse)
    captions(cv, t)
    return surf


def render_range(path, f0, f1):
    import kit
    w = kit.Writer(path, crf=16)
    for f in range(f0, f1):
        w.write(B.to_rgb(frame(f / FPS)))
    w.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.8, A["stakes"] + 0.3, A["nolight"] + 0.3, A["gaia"] + 0.3,
                                                    A["n23"] + 0.7, A["glow"] + 0.3, A["dark"] + 0.5, A["hand"] + 0.5,
                                                    A["circling"] + 0.3, A["billion"] + 0.4, A["nothing"] + 0.4,
                                                    A["suns"] + 0.5, A["m37"] + 0.5, A["ly650"] + 0.6, END - 1 / FPS]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 8, 480 * ((len(ims) + 7) // 8)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 8) * 270, (i // 8) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "big":
        for x in sys.argv[2:]:
            B.to_pil(frame(float(x))).save(os.path.join("/tmp/claude-0/n063", f"big_{x}.png"))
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
                        os.path.join(HERE, "v063.silent.mp4")], check=True)
        print("v063.silent.mp4", NF, "frames")
