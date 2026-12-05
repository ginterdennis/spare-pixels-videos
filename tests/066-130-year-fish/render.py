"""066 "How old is this fish?" (NEWS, daily current-affairs explainer, made 5 Dec 2026 for Sun 6 Dec).

Blue suckers in Montana's Upper Missouri River live up to about 130 years (University of Minnesota Duluth, Montana
Fish, Wildlife & Parks, University of Hawai'i; Communications Biology, Nov 2026; in the news Dec 2-4). The old estimate
was about 40 years. Ages come from ear stones (otoliths), counted like tree rings and checked with the carbon-14 spike
from the 1950s-60s nuclear tests. More than 60 % of the fish studied were older than 90.
Frame 0 = a big neon fish swimming against the current, filling the frame; hook "HOW OLD IS THIS FISH?".
Everyday example: a tree adds one ring a year; the fish's ear stone does too. Running number: AGE IN YEARS
(0 > races past the old guess of 40 at the stakes beat > 130 on the answer). Answer in the last ~5 s.
SCIENCE tag, Neon Eclipse (kit/brand.py), word-by-word captions (A8), stakes beat <= 1.5 s (A9).

    python3 render.py stills | big t... | part k n | concat n
"""
import sys, os, math, random, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
from scipy.interpolate import PchipInterpolator
import brand as B
from brand import paint, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END, S2, S3, S4, S5, T_BACK, words_abs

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


def zoom_about(cv, fx, fy, z):
    cv.save()
    cv.translate(fx, fy)
    cv.scale(z, z)
    cv.translate(-fx, -fy)


def per(n_approx):
    """A period that tiles the loop: END / round(END / n_approx)."""
    return END / max(1, round(END / n_approx))


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- the running number: AGE IN YEARS
_KT = [0.0, A["stakes"], S2, S3, S4, A["rings"] + 0.2, A["n130"]]
_KV = [0.0, 40.0, 50.0, 60.0, 68.0, 118.0, 130.0]
_AGE = PchipInterpolator(_KT, _KV)
T_REW = END - 0.12


def age(t):
    if t <= 0:
        return 0.0
    if t < A["stakes"]:
        return 40.0 * (t / A["stakes"]) ** 1.25
    if t < A["n130"]:
        return float(_AGE(t))
    if t < T_BACK:
        return 130.0
    return 130.0 * (1 - smooth((t - T_BACK) / (T_REW - T_BACK)))


def counter(cv, t, a=1.0):
    n = int(round(age(t)))
    pulse = max(pop(t, A["stakes"] - 0.04, 0.25) * (1 - prog(t, A["stakes"] + 0.35, 0.35)),
                pop(t, A["n130"] - 0.04, 0.25) * (1 - prog(t, A["n130"] + 0.45, 0.4)))
    label(cv, "AGE IN YEARS", 90, 372, B.HAZE, 26, a)
    scaled(cv, 90, 446, 1 + 0.14 * pulse)
    text(cv, f"{n}", 0, 0, "mono", 62, B.STAR, a)
    cv.restore()


# ---------------------------------------------------------------- the fish (blue sucker, side view, facing left)
_S = [0.0, 0.012, 0.03, 0.06, 0.12, 0.20, 0.28, 0.40, 0.55, 0.70, 0.80, 0.85]
_TOP = [-0.002, -0.014, -0.024, -0.036, -0.054, -0.076, -0.088, -0.086, -0.070, -0.046, -0.032, -0.030]
_BOT = [0.002, 0.012, 0.020, 0.030, 0.042, 0.054, 0.062, 0.064, 0.056, 0.040, 0.029, 0.027]
_top = PchipInterpolator(_S, _TOP)
_bot = PchipInterpolator(_S, _BOT)
SS = np.concatenate([np.linspace(0, 0.06, 18), np.linspace(0.06, 0.85, 70)[1:]])
TOPS, BOTS = _top(SS), _bot(SS)


def _bez(p0, p1, p2, n=14):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in np.linspace(0, 1, n)]


TAIL = (_bez((0.85, -0.030), (0.93, -0.045), (1.0, -0.124))[1:] + _bez((1.0, -0.124), (0.955, -0.05), (0.938, 0.0))[1:]
        + _bez((0.938, 0.0), (0.955, 0.05), (1.0, 0.124))[1:] + _bez((1.0, 0.124), (0.93, 0.045), (0.85, 0.027))[1:])
DORSAL = (_bez((0.235, -0.080), (0.25, -0.17), (0.300, -0.218))[1:] + _bez((0.300, -0.218), (0.33, -0.12), (0.56, -0.074))[1:])
PECT = _bez((0.150, 0.030), (0.21, 0.085), (0.255, 0.098)) + _bez((0.255, 0.098), (0.21, 0.06), (0.175, 0.040))[1:]
PELV = _bez((0.440, 0.058), (0.49, 0.10), (0.535, 0.108)) + _bez((0.535, 0.108), (0.50, 0.075), (0.475, 0.060))[1:]
ANAL = _bez((0.680, 0.040), (0.72, 0.085), (0.770, 0.094)) + _bez((0.770, 0.094), (0.745, 0.06), (0.725, 0.036))[1:]
EYE = (0.066, -0.014, 0.0105)
STONE = (0.104, -0.004)
P_SWIM = per(0.95)


def _scales():
    out = []
    row = 0
    for y in np.arange(-0.066, 0.052, 0.0175):
        off = 0.014 if row % 2 else 0.0
        for s in np.arange(0.17 + off, 0.82, 0.028):
            if _top(s) + 0.008 < y < _bot(s) - 0.008:
                out.append((s, y))
        row += 1
    return out


SCALES = _scales()


class Fish:
    """Local units: s along the body (0 head .. 1 tail tip), y in body lengths (down +)."""

    def __init__(self, hx, hy, L, ang_deg, t, phase=0.0, amp=0.034):
        self.hx, self.hy, self.L = hx, hy, L
        self.c, self.s_ = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        self.t, self.ph, self.amp = t, phase, amp
        self.bob = 0.004 * math.sin(2 * math.pi * t / per(3.5) + phase)

    def d(self, s):
        return self.amp * s * s * math.sin(2 * math.pi * self.t / P_SWIM + self.ph - 2 * math.pi * 1.15 * s) + self.bob

    def pt(self, s, y):
        x, yy = s * self.L, (y + self.d(s)) * self.L
        return self.hx + x * self.c - yy * self.s_, self.hy + x * self.s_ + yy * self.c

    def path(self, pts, close=False):
        p = skia.Path()
        q = [self.pt(s, y) for s, y in pts]
        p.moveTo(*q[0])
        for r in q[1:]:
            p.lineTo(*r)
        if close:
            p.close()
        return p

    def body(self):
        pts = list(zip(SS, TOPS)) + TAIL + list(zip(SS[::-1], BOTS[::-1]))
        return self.path(pts, close=True)


def draw_fish(cv, f, a=1.0, xr=0.0, ghost=False, glow=1.0):
    if a <= 0:
        return
    L = f.L
    w = max(2.5, L * 0.0045)
    if ghost:
        glow_stroke(cv, f.body(), B.HAZE, w * 0.8, a=0.5 * a, glow=0.35, core=False)
        glow_stroke(cv, f.path(DORSAL + [(0.235, -0.080)]), B.HAZE, w * 0.7, a=0.4 * a, glow=0.3, core=False)
        return
    body = f.body()
    # dorsal fin (behind the body): fill, rays, outline
    dors = f.path([(0.235, -0.078)] + DORSAL + [(0.56, -0.066), (0.40, -0.080)], close=True)
    cv.drawPath(dors, paint(B.NIGHT, 0.85 * a))
    for j in range(11):
        u = j / 10
        s0 = 0.24 + 0.31 * u
        tip = DORSAL[min(len(DORSAL) - 1, int(u * (len(DORSAL) - 1)))]
        cv.drawPath(f.path([(s0, float(_top(s0)) + 0.004), tip]), paint(B.ULTRAVIOLET, 0.55 * a, stroke=w * 0.45))
    glow_stroke(cv, f.path(DORSAL), B.ULTRAVIOLET, w * 0.85, a=a, glow=0.8 * glow)
    # body: fill, inner shade, scales, outline
    cv.drawPath(body, paint(B.NIGHT, (0.96 - 0.4 * xr) * a))
    bb = body.getBounds()
    sh = skia.GradientShader.MakeLinear([skia.Point(bb.centerX(), bb.top()), skia.Point(bb.centerX(), bb.bottom())],
                                        [B.col(B.ULTRAVIOLET, 0.22), B.col(B.ULTRAVIOLET, 0.0), B.col(B.CYAN, 0.10)],
                                        [0.0, 0.55, 1.0])
    cv.drawPath(body, paint(B.ULTRAVIOLET, a, shader=sh))
    cv.save()
    cv.clipPath(body, doAntiAlias=True)
    ka = a * (1 - 0.8 * xr)
    if ka > 0:
        ps = paint(B.HAZE, 0.22 * ka, stroke=max(1.2, L * 0.0016))
        r = 0.0125 * L
        for s, y in SCALES:
            x, yy = f.pt(s, y)
            cv.drawArc(skia.Rect.MakeLTRB(x - r, yy - r, x + r, yy + r), 120, 120, False, ps)
    # lateral line
    pl = paint(B.CYAN, 0.55 * a, stroke=max(1.4, L * 0.002))
    pl.setPathEffect(skia.DashPathEffect.Make([L * 0.012, L * 0.008], 0))
    cv.drawPath(f.path([(s, -0.012 + 0.012 * (s - 0.15) / 0.7) for s in np.linspace(0.15, 0.85, 40)]), pl)
    cv.restore()
    glow_stroke(cv, body, B.CYAN, w, a=a, glow=glow)
    # fins on the side
    for fin in (PECT, PELV, ANAL):
        p = f.path(fin, close=True)
        cv.drawPath(p, paint(B.NIGHT, 0.6 * a))
        glow_stroke(cv, p, B.ULTRAVIOLET, w * 0.7, a=a, glow=0.6 * glow)
    # gill cover, mouth, eye
    glow_stroke(cv, f.path(_bez((0.124, -0.050), (0.150, -0.005), (0.132, 0.040))), B.CYAN, w * 0.6, a=0.8 * a, glow=0.4, core=False)
    cv.drawPath(f.path(_bez((0.026, 0.016), (0.045, 0.042), (0.066, 0.028))), paint(B.HAZE, 0.9 * a, stroke=w * 0.7))
    ex, ey = f.pt(EYE[0], EYE[1])
    er = EYE[2] * L
    cv.drawCircle(ex, ey, er, paint(B.VOID, a))
    cv.drawCircle(ex, ey, er, paint(B.STAR, a, stroke=max(1.6, w * 0.55)))
    cv.drawCircle(ex - er * 0.15, ey - er * 0.1, er * 0.45, paint(B.FLARE, a))
    # x-ray: skull, spine, the ear stone
    if xr > 0:
        sk = f.path([(0.02 + 0.115 * (0.5 + 0.5 * math.cos(th)), -0.004 + 0.034 * math.sin(th)) for th in np.linspace(0, 2 * math.pi, 50)], close=True)
        pk = paint(B.HAZE, 0.55 * a * xr, stroke=max(1.5, w * 0.4))
        pk.setPathEffect(skia.DashPathEffect.Make([L * 0.006, L * 0.004], 0))
        cv.drawPath(sk, pk)
        for s in np.arange(0.15, 0.84, 0.022):
            x0, y0 = f.pt(s, -0.004)
            cv.drawCircle(x0, y0, L * 0.0042, paint(B.HAZE, 0.45 * a * xr, stroke=max(1.2, w * 0.3)))


def stone_xy(f):
    return f.pt(*STONE)


def ear_stone(cv, x, y, r, a=1.0, flare=0.0):
    if a <= 0:
        return
    cv.drawCircle(x, y, r * (3.2 + 1.5 * flare), paint(B.CYAN, (0.25 + 0.25 * flare) * a, blur=r * 1.4))
    cv.drawOval(skia.Rect.MakeLTRB(x - r * 1.4, y - r, x + r * 1.4, y + r), paint(B.STAR, a))
    cv.drawOval(skia.Rect.MakeLTRB(x - r * 1.4, y - r, x + r * 1.4, y + r), paint(B.CYAN, a, stroke=max(1.5, r * 0.22)))


# ---------------------------------------------------------------- the river (periodic over the loop)
WR = 1400.0


def _streaks():
    rnd = random.Random(66)
    out = []
    for _ in range(44):
        out.append((rnd.uniform(0, WR), rnd.uniform(560, 1520), rnd.uniform(40, 150), rnd.choice((1, 2, 2, 3)),
                    rnd.uniform(0.18, 0.42), rnd.uniform(1.6, 3.2)))
    return out


def _motes():
    rnd = random.Random(67)
    return [(rnd.uniform(0, WR), rnd.uniform(560, 1520), rnd.uniform(1.2, 3.2), rnd.choice((1, 2, 3)),
             rnd.uniform(0.25, 0.7), rnd.uniform(0, 6.3)) for _ in range(70)]


STREAKS, MOTES = _streaks(), _motes()


def river(cv, t, a=1.0):
    if a <= 0:
        return
    for x0, y, ln, k, al, w in STREAKS:
        x = (x0 + k * WR * t / END) % WR - 160
        sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x + ln, y)],
                                            [B.col(B.HAZE, 0.0), B.col(B.HAZE, al * a)], [0.0, 1.0])
        cv.drawLine(x, y, x + ln, y, paint(B.HAZE, a, stroke=w, shader=sh))
    for x0, y, r, k, al, ph in MOTES:
        x = (x0 + k * WR * t / END) % WR - 160
        yy = y + 6 * math.sin(2 * math.pi * k * t / END + ph)
        cv.drawCircle(x, yy, r, paint(B.STAR, al * a * (0.7 + 0.3 * math.sin(2 * math.pi * 2 * t / END + ph))))


# ---------------------------------------------------------------- frame-0 fish + hook
F0 = (70.0, 975.0, 1000.0, 12.0)           # head x, head y, length, angle (deg)
FOCUS1 = (260.0, 900.0)                  # the punch-in on the stakes beat: the head


def hook_block(cv, t, a=1.0, dy=0.0):
    if a <= 0:
        return
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per(2.4))
    scaled(cv, 90, 592 + dy, s)
    text(cv, "HOW OLD IS", 0, 0, "display", B.fit(["HOW OLD IS"], "display", 118, 830), B.STAR, a)
    gradient_text(cv, "THIS FISH?", 0, 152, "display_black", B.fit(["THIS FISH?"], "display_black", 140, 840), a)
    cv.restore()


def z1(t):
    return 1.0 + 0.30 * pop(t, A["stakes"] - 0.04, 0.32)


def scene1(cv, t, a):
    if a <= 0:
        return
    B.horizon(cv, rise=1.0, top=1548, sun_r=210, sun_dy=70, a=a)
    z = z1(t)
    zoom_about(cv, *FOCUS1, z)
    river(cv, t, a)
    draw_fish(cv, Fish(F0[0], F0[1], F0[2], F0[3], t), a)
    cv.restore()
    ks = pop(t, A["stakes"] - 0.02, 0.28)
    if ks > 0:
        sz = B.fit(["40 YEARS?"], "display_black", 132, 840)
        scaled(cv, 90, 650, 0.75 + 0.25 * ks)
        gradient_text(cv, "40 YEARS?", 0, 0, "display_black", sz, a * clamp01(ks * 2))
        cv.restore()
        kx = prog(t, A["not"] - 0.05, 0.3)
        if kx > 0:
            wtxt = B.measure("40 YEARS?", "display_black", sz)
            glow_stroke(cv, B.path_of([(76, 608), (76 + (wtxt + 30) * kx, 590)]), B.STAR, 9, a=a, glow=0.7)
        kc = prog(t, A["close"] - 0.15, 0.3)
        if kc > 0:
            text(cv, "NOT EVEN CLOSE.", 90, 735, "display", B.fit(["NOT EVEN CLOSE."], "display", 60, 840), B.STAR, a * kc)


# ---------------------------------------------------------------- scene 2: a tree's rings
TC = (540.0, 1080.0)
TR = 330.0
NTREE = 26


def _lobe(th, i, seed=0.0):
    return 1 + 0.035 * math.sin(2 * th + 0.07 * i + seed) + 0.022 * math.cos(3 * th + 1.3 + seed) + 0.012 * math.sin(7 * th + i * 0.3)


def ring_path(cx, cy, rx, ry, i, n=72, seed=0.0, wob=1.0):
    p = skia.Path()
    for j in range(n + 1):
        th = 2 * math.pi * j / n
        k = 1 + (_lobe(th, i, seed) - 1) * wob
        x, y = cx + rx * k * math.cos(th), cy + ry * k * math.sin(th)
        p.moveTo(x, y) if j == 0 else p.lineTo(x, y)
    p.close()
    return p


def scene2(cv, t, a):
    if a <= 0:
        return
    k_in = pop(t, A["tree"] - 0.1, 0.45)
    s_all = 0.86 + 0.14 * k_in
    zoom_about(cv, TC[0], TC[1], s_all)
    al = a * clamp01(k_in * 1.5)
    # bark + wood
    bark = ring_path(*TC, TR + 26, TR + 26, 99, n=120, seed=2.0, wob=1.4)
    cv.drawPath(bark, paint(B.NIGHT, al))
    glow_stroke(cv, bark, B.ULTRAVIOLET, 7, a=al, glow=0.8)
    wood = ring_path(*TC, TR, TR, 98, n=120, seed=2.0, wob=1.2)
    cv.drawPath(wood, paint(B.DUSK, 0.55 * al))
    # rings grow outward, one a beat, from "grows"
    n_show = 2 + (NTREE - 2) * prog(t, A["grows"] - 0.1, (S3 - A["grows"]) * 0.95, ease=lambda u: u)
    for i in range(NTREE):
        ki = clamp01(n_show - i)
        if ki <= 0:
            break
        r = TR * (0.06 + 0.94 * (1 - math.exp(-2.1 * (i + 1) / NTREE)) / (1 - math.exp(-2.1)))
        rr = r * (0.9 + 0.1 * ki)
        p = ring_path(*TC, rr, rr, i)
        front = clamp01(n_show - i) < 1 or i == int(n_show)
        if front:
            glow_stroke(cv, p, B.CYAN, 3.5, a=al * ki, glow=0.9)
        else:
            cv.drawPath(p, paint(B.HAZE, 0.75 * al, stroke=2.4))
    cv.drawCircle(TC[0], TC[1], 7, paint(B.STAR, al))
    # two radial cracks (it reads as a cut log)
    for th, ln in ((0.7, 0.55), (3.6, 0.4)):
        cv.drawLine(TC[0] + TR * (1.0 - ln) * math.cos(th), TC[1] + TR * (1.0 - ln) * math.sin(th),
                    TC[0] + TR * 0.98 * math.cos(th), TC[1] + TR * 0.98 * math.sin(th), paint(B.VOID, 0.9 * al, stroke=4))
    cv.restore()
    kt = prog(t, A["tree"] - 0.15, 0.3)
    if kt > 0:
        text(cv, "THINK OF A TREE.", 90, 620, "display", B.fit(["THINK OF A TREE."], "display", 82, 840), B.STAR, a * kt)
    kr = prog(t, A["ring"] - 0.12, 0.3)
    if kr > 0:
        B.pill(cv, "1 RING EVERY YEAR", 90, 668, B.CYAN, 30, a * kr)


# ---------------------------------------------------------------- scene 3: the head, x-ray, the ear stone
F3 = (150.0, 1105.0, 2250.0, 3.0)


def fish3(t):
    k = prog(t, S3, 0.6)
    hx = F3[0] + 60 * (1 - k)
    return Fish(hx, F3[1], F3[2], F3[3], t, amp=0.012)


def scene3(cv, t, a):
    if a <= 0:
        return
    river(cv, t, 0.6 * a)
    f = fish3(t)
    xr = prog(t, A["too"] - 0.05, 0.5)
    draw_fish(cv, f, a, xr=xr)
    sx, sy = stone_xy(f)
    ks = pop(t, A["stone"] - 0.08, 0.35)
    ear_stone(cv, sx, sy, 13 * (1 + 0.35 * ks), a * max(xr, 0.0), flare=ks * (1 - prog(t, A["stone"] + 0.4, 0.5)))
    if ks > 0:
        B.eclipse_ring(cv, sx, sy, 58 + 10 * (1 - clamp01(ks)), a=a * clamp01(ks), w=4, dot=False)
        cv.drawLine(sx, sy - 70, sx, 905, paint(B.STAR, 0.8 * a * clamp01(ks), stroke=2.5))
        label(cv, "EAR STONE", sx - 40, 890, B.STAR, 30, a * clamp01(ks))
    kt = prog(t, S3 + 0.05, 0.3)
    if kt > 0:
        text(cv, "THIS FISH DOES TOO.", 90, 620, "display", B.fit(["THIS FISH DOES TOO."], "display", 82, 840), B.STAR, a * kt)
    kp = prog(t, A["stone"] - 0.12, 0.3)
    if kp > 0:
        B.pill(cv, "A TINY STONE IN ITS EAR", 90, 668, B.CYAN, 30, a * kp)


# ---------------------------------------------------------------- scene 4: the stone's slice + the carbon-14 chart
OC = (540.0, 1070.0)
ORX, ORY = 372.0, 188.0
NR = 130
HATCH = 1891
BAND = (1955 - HATCH, 1966 - HATCH)       # rings with the bomb-carbon rise and peak (counted from the core)


def ring_frac(i):
    return 0.07 + 0.93 * (1 - math.exp(-2.2 * i / NR)) / (1 - math.exp(-2.2))


def slice_paths():
    return [ring_path(0, 0, ORX * ring_frac(i), ORY * ring_frac(i), 0, n=90, seed=0.6, wob=1.6) for i in range(NR + 1)]


SLICE = slice_paths()
EDGE = ring_path(0, 0, ORX * 1.03, ORY * 1.03, 0, n=120, seed=0.6, wob=1.6)

# chart: years 1930..2010
CX0, CX1, CY0, CY1 = 150.0, 900.0, 818.0, 568.0     # x range, y of level 1.0 and of level 2.0
Y0, Y1 = 1930.0, 2010.0


def c14(y):
    if y < 1955:
        return 1.0
    if y < 1964:
        u = (y - 1955) / 9.0
        return 1.0 + 0.92 * (1 / (1 + math.exp(-9 * (u - 0.55))) - 1 / (1 + math.exp(4.95))) / 1.0
    return 1.0 + 0.92 * math.exp(-(y - 1964) / 15.5)


def cxy(y):
    return CX0 + (CX1 - CX0) * (y - Y0) / (Y1 - Y0), CY0 - (CY0 - CY1) * (c14(y) - 1.0)


def chart(cv, t, a):
    if a <= 0:
        return
    label(cv, "CARBON-14 IN THE AIR", CX0, 528, B.HAZE, 24, a)
    cv.drawLine(CX0, CY0 + 6, CX1, CY0 + 6, paint(B.DUSK, a, stroke=2))
    for yr in (1940, 1960, 1980, 2000):
        x = CX0 + (CX1 - CX0) * (yr - Y0) / (Y1 - Y0)
        cv.drawLine(x, CY0 + 6, x, CY0 + 16, paint(B.HAZE, 0.8 * a, stroke=2))
        label(cv, str(yr), x, CY0 + 50, B.HAZE, 22, a, align="c")
    # reveal: to 1953 at once, the rise on "nuclear" .. "1950s", the rest on "marked"
    if t < A["nuclear"]:
        yr_end = 1940 + 13 * prog(t, S4 + 0.1, A["nuclear"] - S4 - 0.1, ease=lambda u: u)
    elif t < A["marked"]:
        yr_end = 1953 + 11.5 * prog(t, A["nuclear"], A["fifties"] + 0.5 - A["nuclear"])
    else:
        yr_end = 1964.5 + 45.5 * prog(t, A["marked"] - 0.1, 1.2)
    pts = [cxy(y) for y in np.arange(Y0, yr_end + 0.01, 0.25)]
    if len(pts) > 1:
        glow_stroke(cv, B.path_of(pts), B.CYAN, 5, a=a, glow=0.9)
        hx, hy = pts[-1]
        cv.drawCircle(hx, hy, 15, paint(B.CYAN, 0.55 * a, blur=6))
        cv.drawCircle(hx, hy, 7, paint(B.FLARE, a))
    kn = prog(t, A["nuclear"] - 0.1, 0.3)
    if kn > 0:
        px, py = cxy(1964)
        label(cv, "NUCLEAR TESTS", px - 34, py + 34, B.STAR, 26, a * kn, align="r")
    kp = pop(t, A["fifties"] + 0.35, 0.35)
    if kp > 0:
        px, py = cxy(1964)
        cv.drawCircle(px, py, 13 * clamp01(kp), paint(B.SUN_PINK, a))
        cv.drawCircle(px, py, 26 * clamp01(kp), paint(B.SUN_PINK, 0.4 * a, blur=8))
        label(cv, "ALMOST 2X", px - 34, py + 74, B.SUN_PINK, 26, a * clamp01(kp), align="r")


def scene4(cv, t, a):
    if a <= 0:
        return
    # the slice grows out of the ear stone (where scene 3 left it)
    f3 = fish3(S4)
    sx, sy = stone_xy(f3)
    kg = prog(t, S4 - 0.05, 0.55)
    cx, cy = sx + (OC[0] - sx) * kg, sy + (OC[1] - sy) * kg
    sc = 0.04 + 0.96 * kg
    n_lit = age(t)
    cv.save()
    cv.translate(cx, cy)
    cv.scale(sc, sc)
    cv.drawPath(EDGE, paint(B.NIGHT, a))
    cv.drawPath(EDGE, paint(B.ULTRAVIOLET, 0.10 * a, blur=10))
    kb = prog(t, A["marked"] - 0.05, 0.4)
    kc = pop(t, A["rings"] - 0.05, 0.35)
    for i, p in enumerate(SLICE):
        if BAND[0] <= i <= BAND[1] and kb > 0:
            continue
        if i <= n_lit:
            cv.drawPath(p, paint(B.CYAN, (0.55 if i % 5 else 0.85) * a, stroke=1.3 if i > 40 else 1.8))
        else:
            cv.drawPath(p, paint(B.HAZE, 0.30 * a, stroke=1.1))
    if kb > 0:                                    # the marked rings: the bomb-carbon rise, right where the count says
        for i in range(BAND[0], BAND[1] + 1):
            cv.drawPath(SLICE[i], paint(B.SUN_PINK, a * kb, stroke=1.8))
        mid = SLICE[(BAND[0] + BAND[1]) // 2]
        cv.drawPath(mid, paint(B.SUN_PINK, 0.35 * a * kb, stroke=16, blur=9))
    glow_stroke(cv, EDGE, B.CYAN, 3.5, a=a, glow=0.7)
    # the count's front: a bright point on the right edge of the current ring
    if n_lit < NR and kg > 0.9:
        i = min(NR, int(n_lit))
        fx = ORX * ring_frac(i) * _lobe(0.0, 0, 0.6) ** 1.6
        cv.drawLine(ORX * ring_frac(0), 0, fx, 0, paint(B.STAR, 0.55 * a, stroke=2))
        cv.drawCircle(fx, 0, 9, paint(B.CYAN, 0.6 * a, blur=5))
        cv.drawCircle(fx, 0, 5, paint(B.FLARE, a))
    cv.drawCircle(0, 0, 6, paint(B.STAR, a))
    cv.restore()
    if kg < 0.6:
        return
    ka = a * prog(t, S4 + 0.3, 0.3)
    chart(cv, t, ka)
    if kb > 0:                                   # the link: spike in the air <-> marked rings in the stone
        px, py = cxy(1964)
        bx, by = OC[0], OC[1] - ORY * ring_frac((BAND[0] + BAND[1]) // 2) * 1.02
        pd = paint(B.SUN_PINK, 0.85 * a * kb, stroke=3)
        pd.setPathEffect(skia.DashPathEffect.Make([12, 9], -t * 40 % 21))
        cv.drawLine(px, py + 16, bx + (px - bx) * (1 - kb), by - 4, pd)
    if kc > 0:
        pw = B.pill(cv, "COUNT CONFIRMED", 930, 380, B.CYAN, 28, a * clamp01(kc), align="r")
        x0, y0 = 930 - pw - 70, 412
        ck = skia.Path()
        ck.moveTo(x0, y0); ck.lineTo(x0 + 16, y0 + 16); ck.lineTo(x0 + 46, y0 - 20)
        glow_stroke(cv, ck, B.CYAN, 6, a=a * clamp01(kc), glow=0.9)


# ---------------------------------------------------------------- scene 5: back to the fish, the answer, into frame 0
GHOSTS = [(-60.0, 830.0, 520.0, 8.0, 1.3), (540.0, 1240.0, 460.0, 4.0, 2.6), (600.0, 880.0, 420.0, 10.0, 4.0)]
F5C = (540.0, 1090.0)


def z5(t):
    return 1.0 + 0.12 * (1 - smooth((t - S5) / (END - 0.05 - S5)))


def scene5(cv, t, a):
    if a <= 0:
        return
    B.horizon(cv, rise=1.0, top=1548, sun_r=210, sun_dy=70, a=a)
    zoom_about(cv, *F5C, z5(t))
    river(cv, t, a)
    kgh = prog(t, A["most"] - 0.1, 0.4) * (1 - prog(t, T_BACK - 0.35, 0.4))
    for gx, gy, gl, ga, ph in GHOSTS:
        if kgh > 0:
            draw_fish(cv, Fish(gx, gy, gl, ga, t, phase=ph), a * kgh, ghost=True)
    draw_fish(cv, Fish(F0[0], F0[1], F0[2], F0[3], t), a)
    cv.restore()
    out1 = 1 - prog(t, A["most"] - 0.25, 0.2)
    k1 = pop(t, A["n130"] - 0.08, 0.4)
    if k1 > 0 and out1 > 0:
        aa = a * out1
        label(cv, "THIS FISH IS", 90, 520, B.HAZE, 28, aa * clamp01(k1 * 2))
        scaled(cv, 90, 664, 0.7 + 0.3 * k1)
        w = gradient_text(cv, "130", 0, 0, "display_black", 150, aa * clamp01(k1 * 2))
        text(cv, "YEARS OLD", w + 26, 0, "display", 54, B.STAR, aa * clamp01(k1 * 2))
        cv.restore()
        kh = prog(t, A["hatched"] - 0.1, 0.3)
        if kh > 0:
            label(cv, "HATCHED ABOUT 1891", 90, 728, B.STAR, 30, aa * kh)
        kt = prog(t, A["titanic"] - 0.1, 0.3)
        if kt > 0:
            label(cv, "TITANIC SANK IN 1912", 90, 770, B.HAZE, 30, aa * kt)
    k2 = pop(t, A["most"] - 0.08, 0.4) * (1 - prog(t, T_BACK - 0.35, 0.3))
    if k2 > 0:
        label(cv, "MOST FISH THEY STUDIED:", 90, 520, B.HAZE, 28, a * clamp01(k2 * 2))
        scaled(cv, 90, 664, 0.7 + 0.3 * k2)
        gradient_text(cv, "OVER 90", 0, 0, "display_black", 150, a * clamp01(k2 * 2))
        cv.restore()


# ---------------------------------------------------------------- word-by-word captions (A8)
CAP_Y = 1352
CAP_MAX_W = 860
CAP_SIZE = 90
CAP_ROLE = "Inter-Black"
CAP_END = END - 0.45                      # nothing at the loop seam

SHOW = {"FORTY": "40", "NINETY": "90", "1950S": "1950s", "1950'S": "1950s"}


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
    scene1(cv, t, win(t, -1, S2 + 0.1, 0, 0.3))
    scene2(cv, t, win(t, S2, S3 + 0.1, 0.3, 0.3))
    scene3(cv, t, win(t, S3, S4 + 0.1, 0.3, 0.25))
    scene4(cv, t, win(t, S4 - 0.05, S5 + 0.1, 0.15, 0.3))
    scene5(cv, t, win(t, S5, END + 1, 0.3, 0))
    out = prog(t, A["stakes"] - 0.16, 0.14)              # the hook is gone before "40 YEARS?" lands
    back = prog(t, T_BACK, 0.75)
    hook_block(cv, t, max(1 - out, back) if t < S2 else back, dy=-70 * out if t < S2 else 0.0)
    B.topic_tag(cv, "SCIENCE")
    B.watermark(cv)
    counter(cv, t)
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.7, A["stakes"] + 0.3, A["close"] + 0.3, A["tree"] + 0.3,
                                                    A["year"] + 0.2, A["too"] + 0.4, A["stone"] + 0.4, S4 + 0.6,
                                                    A["fifties"] + 0.6, A["marked"] + 0.6, A["rings"] + 0.5,
                                                    A["n130"] + 0.5, A["titanic"] + 0.4, A["n90"] + 0.3, END - 1 / FPS]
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
                        os.path.join(HERE, "v066.silent.mp4")], check=True)
        print("v066.silent.mp4", NF, "frames")
