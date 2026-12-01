"""055 "10,000 lights. Guess the bill." (TREND slot #3, made 1 Dec 2026 for Thu 3 Dec 12:55).

Trend: December's "It's time" reveal (newengen TikTok trends, Dec 2026: a plain wintry opening that cuts to the festive
reveal, "It's December... you know what that means"), turned into US-first energy maths: a house with 10,000
old-style mini lights, 6 hours a night for all of December. One string of 100 = 40 W (EnergySage; Christmas Lights
Etc), so 10,000 = 4,000 W = 40 old 100-watt bulbs; x 6 h x 31 nights = 744 kWh; x the US average 18.17 cents (EIA,
Sep 2026) = $135. Twist: LED strings (5-10 W per 100, EnergySage; we use 7.5 W) = $25.
Variables tested: STYLE = bold flat colour (flat vector shapes, no outlines, no glow), HOOK = "guess the number"
(viewer task with a money answer at the end), voiced (A+).
Seamless loop: the house goes dark in the last 0.8 s and the lights come on in the same wave as on frame 0.

    python3 render.py stills | part 0 2 | part 1 2 | concat 2
"""
import sys, os, math, subprocess, random
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from timing import T, A, END

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
W, H = 1080, 1920
T_BACK = END - 0.8

SKY = (24, 34, 74)
SKY2 = (34, 48, 98)
SNOW = (236, 242, 250)
SNOW2 = (214, 224, 240)
WALL = (244, 176, 62)
WALL2 = (222, 150, 44)
ROOF = (214, 62, 72)
ROOF2 = (176, 44, 56)
DOOR = (92, 58, 120)
WIN = (255, 222, 128)
TREE = (36, 150, 98)
TREE2 = (26, 118, 78)
WHITE = (250, 250, 252)
INK = (22, 24, 40)
RED = (235, 64, 70)
GREEN = (40, 200, 120)
YELLOW = (255, 210, 60)
CARD = (252, 251, 246)
BULBS = [(255, 82, 82), (60, 220, 120), (70, 160, 255), (255, 206, 60), (255, 140, 50)]
F_BLACK = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/Inter-Black.ttf")
F_BOLD = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/Inter-Bold.ttf")
F_MONO = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/JBMono-Bold.ttf")


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def prog(t, t0, d):
    return smooth((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)


def pop(t, t0, d=0.3):
    u = clamp01((t - t0) / d)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2 if u > 0 else 0.0


def win(t, t0, t1, fi=0.2, fo=0.2):
    if t < t0 or t >= t1:
        return 0.0
    return clamp01(min((t - t0) / fi if fi else 1, (t1 - t) / fo if fo else 1))


def P(rgb, a=1.0, stroke=None):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(c) for c in rgb], int(255 * clamp01(a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def text(cv, s, x, y, size, rgb=WHITE, a=1.0, face=None, align="c"):
    if a <= 0:
        return 0
    f = skia.Font(face or F_BLACK, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    cv.drawString(s, x0, y, f, P(rgb, a))
    return w


def poly(cv, pts, rgb, a=1.0):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    cv.drawPath(p, P(rgb, a))


def rrect(cv, x0, y0, x1, y1, r, rgb, a=1.0):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r), P(rgb, a))


def lerp(a, b, k):
    return a + (b - a) * k


def mixc(c1, c2, k):
    return tuple(c1[j] + (c2[j] - c1[j]) * clamp01(k) for j in range(3))


def twinkle(t, seed):
    """Periodic over END (seamless loop)."""
    r = random.Random(seed)
    k = r.choice([2, 3, 4, 5])
    ph = r.uniform(0, 2 * math.pi)
    return 0.78 + 0.22 * math.sin(2 * math.pi * k * t / END + ph)


def bulb(cv, x, y, r, rgb, on=1.0, a=1.0, led=0.0):
    off = (70, 72, 90)
    col = mixc(off, mixc(rgb, WHITE, 0.25 * led), on)
    if on > 0.05:
        cv.drawCircle(x, y, r * (2.1 - 0.4 * led), P(mixc(rgb, WHITE, 0.2), 0.22 * on * a))
    cv.drawCircle(x, y, r, P(col, a))
    if on > 0.5:
        cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.32, P(WHITE, 0.55 * on * a))


# ---------------------------------------------------------------- the house
def seg_pts(x0, y0, x1, y1, n):
    return [(lerp(x0, x1, i / (n - 1)), lerp(y0, y1, i / (n - 1))) for i in range(n)]


def house_lights():
    pts = []
    pts += seg_pts(196, 912, 540, 690, 17)
    pts += seg_pts(540, 690, 884, 912, 17)[1:]
    pts += seg_pts(214, 940, 866, 940, 26)
    for x0 in (300, 650):
        pts += seg_pts(x0 - 6, 966, x0 + 136, 966, 7) + seg_pts(x0 + 136, 966, x0 + 136, 1086, 5)[1:]
        pts += seg_pts(x0 + 136, 1086, x0 - 6, 1086, 7)[1:] + seg_pts(x0 - 6, 1086, x0 - 6, 966, 5)[1:-1]
    pts += seg_pts(482, 1250, 482, 1080, 7) + seg_pts(482, 1080, 598, 1080, 5)[1:] + seg_pts(598, 1080, 598, 1250, 7)[1:]
    # tree (left) as a spiral of bulbs
    for i in range(34):
        u = i / 33
        y = 1000 + 240 * u
        half = 18 + 86 * u
        x = 150 + half * math.sin(u * 5.5 * math.pi)
        pts.append((x, y))
    # bushes
    for cx in (330, 750):
        for i in range(9):
            a = math.pi * (0.1 + 0.8 * i / 8)
            pts.append((cx - 80 * math.cos(a), 1248 - 50 * math.sin(a)))
    return pts


LIGHTS = house_lights()


def lights_on(tt):
    """Wave from left to right. tt is on the frame-0 clock (negative in the last 0.8 s)."""
    return clamp01((tt + 0.8) / 1.5)


FLAKES = [(random.Random(900 + i).uniform(0, W), random.Random(1900 + i).uniform(0, H),
           random.Random(2900 + i).uniform(3, 8), random.Random(3900 + i).choice([1, 2, 2, 3]),
           random.Random(4900 + i).uniform(0, 6.283)) for i in range(140)]


def snow(cv, t, a=1.0):
    """Falling flat snowflakes, periodic over END (each flake falls a whole number of screen heights)."""
    for x0, y0, r, k, ph in FLAKES:
        y = (y0 + k * (H + 40) * t / END) % (H + 40) - 20
        x = x0 + 18 * math.sin(2 * math.pi * 2 * t / END + ph)
        cv.drawCircle(x, y, r, P(WHITE, a * 0.85))


def push(tt):
    """Slow push-in on the house over the first seconds (frame-0 clock; continues from the loop window)."""
    return 1.0 + 0.07 * smooth((tt + 0.8) / 3.4)


def house(cv, t, tt, a=1.0, led=0.0, dark=0.0):
    cv.save()
    z = push(tt)
    cv.translate(540, 1080)
    cv.scale(z, z)
    cv.translate(-540, -1080)
    house_body(cv, t, tt, a, led, dark)
    cv.restore()
    snow(cv, t, a)


def house_body(cv, t, tt, a=1.0, led=0.0, dark=0.0):
    # sky + stars (flat), snow ground
    cv.drawRect(skia.Rect(-200, -200, W + 200, H + 200), P(SKY, a))
    cv.drawRect(skia.Rect(0, 640, W, 1260), P(SKY2, a * 0.6))
    r = random.Random(5)
    for k in range(40):
        x, y = r.uniform(30, 1050), r.uniform(200, 900)
        cv.drawCircle(x, y, r.uniform(1.5, 3.2), P(WHITE, a * 0.5 * twinkle(t, 300 + k)))
    cv.drawCircle(905, 735, 40, P((250, 244, 220), a))          # moon
    cv.drawCircle(924, 724, 35, P(SKY2, a))
    g = skia.Path()
    g.moveTo(0, 1250)
    g.cubicTo(300, 1225, 760, 1275, 1080, 1240)
    g.lineTo(1080, H)
    g.lineTo(0, H)
    g.close()
    cv.drawPath(g, P(SNOW, a))
    cv.drawRect(skia.Rect(0, 1420, W, H), P(SNOW2, a))
    # house
    cv.drawRect(skia.Rect(250, 900, 830, 1252), P(WALL, a))
    cv.drawRect(skia.Rect(250, 1200, 830, 1252), P(WALL2, a))
    cv.drawRect(skia.Rect(700, 700, 770, 820), P(ROOF2, a))     # chimney
    poly(cv, [(180, 920), (540, 680), (900, 920)], ROOF, a)
    poly(cv, [(180, 920), (900, 920), (880, 950), (200, 950)], ROOF2, a)
    for x0 in (300, 650):
        wl = mixc((60, 70, 110), WIN, 1 - dark)
        cv.drawRect(skia.Rect(x0, 972, x0 + 130, 1080), P(wl, a))
        cv.drawRect(skia.Rect(x0 + 61, 972, x0 + 69, 1080), P(WALL2, a))
        cv.drawRect(skia.Rect(x0, 1022, x0 + 130, 1030), P(WALL2, a))
    cv.drawRect(skia.Rect(488, 1086, 592, 1252), P(DOOR, a))
    cv.drawCircle(574, 1170, 6, P(YELLOW, a))
    # tree + bushes
    poly(cv, [(150, 960), (52, 1250), (248, 1250)], TREE, a)
    poly(cv, [(150, 960), (150, 1250), (248, 1250)], TREE2, a)
    for cx in (330, 750):
        cv.drawCircle(cx, 1262, 84, P(TREE2, a))
        cv.drawCircle(cx - 40, 1252, 58, P(TREE, a))
    # lights: wave on from the left
    w = lights_on(tt) * (1 - dark)
    for i, (x, y) in enumerate(LIGHTS):
        u = (x - 40) / 900
        on = clamp01((w * 1.35 - u) / 0.12)
        bulb(cv, x, y, 9, BULBS[i % len(BULBS)], on * twinkle(t, i), a, led)


# ---------------------------------------------------------------- HUD (bill + nights)
def bill_at(t):
    if t < A["stakes"]:
        return 0.0
    if t < A["swap"]:
        return 135.0 * smooth((t - A["stakes"]) / max(0.5, A["d135"] - A["stakes"]))
    return lerp(135.0, 25.0, smooth((t - A["d25"] + 0.25) / 0.6))


def nights_at(t):
    """A few nights pass while the watts are explained, the rest fill the calendar scene."""
    if t < A["stakes"]:
        return 0
    f = 0.25 * smooth((t - A["stakes"]) / max(0.5, T["kwh"] - A["stakes"]))
    f += 0.75 * smooth((t - T["kwh"] - 0.1) / max(0.5, A["k744"] - T["kwh"] - 0.1))
    return int(round(31 * f))


def hud(cv, t, reset=False):
    b = 0.0 if reset else bill_at(t)
    n = 0 if reset else nights_at(t)
    ledmode = (not reset) and t >= A["d25"] - 0.25
    text(cv, "DECEMBER BILL", 90, 262, 30, (190, 200, 235), 1.0, F_BOLD, "l")
    col = GREEN if ledmode else (YELLOW if b < 1 else (255, 120, 110))
    text(cv, f"${b:,.2f}", 90, 360, 96, col, 1.0, F_MONO, "l")
    text(cv, "NIGHTS", 600, 262, 30, (190, 200, 235), 1.0, F_BOLD, "l")
    text(cv, f"{n}/31", 600, 360, 72, WHITE, 1.0, F_MONO, "l")


def panel(cv, a):
    """Flat night backdrop for the close-up scenes."""
    cv.drawRect(skia.Rect(0, 0, W, H), P(SKY, a))
    cv.drawRect(skia.Rect(0, 1420, W, H), P(SKY2, a))


def headline(cv, l1, l2, a, y=560, c2=YELLOW, s1=84, s2=104):
    text(cv, l1, 540, y, s1, WHITE, a)
    text(cv, l2, 540, y + s2 + 6, s2, c2, a)


# ---------------------------------------------------------------- scenes
def scene_hook(cv, t, tt, a):
    """House, hook question; frame 0."""
    house(cv, t, tt, a)
    headline(cv, "10,000 LIGHTS.", "GUESS THE BILL.", a * 1.0, y=470)


def scene_stakes(cv, t, a):
    house(cv, t, 5.0, a)
    k = pop(t, A["stakes"], 0.28)
    cv.save()
    cv.translate(540, 520)
    cv.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    cv.rotate(-4)
    rrect(cv, -400, -110, 400, 110, 26, RED, a * clamp01(k * 3))
    text(cv, "6 HOURS A NIGHT", 0, -12, 74, WHITE, a * clamp01(k * 3))
    text(cv, "ALL DECEMBER", 0, 78, 74, YELLOW, a * clamp01(k * 3))
    cv.restore()


def scene_string(cv, t, a):
    panel(cv, a)
    t0 = A["cut_str"]
    # three swags of one string, 100 bulbs, with a plug on the left
    pts = []
    for i in range(100):
        u = i / 99
        x = 120 + 840 * u
        sw = (u * 3) % 1.0
        y = 980 + 120 * math.sin(math.pi * sw)
        pts.append((x, y))
    path = skia.Path()
    path.moveTo(70, 980)
    for x, y in pts:
        path.lineTo(x, y)
    cv.drawPath(path, P((40, 110, 70), a, stroke=6))
    rrect(cv, 30, 950, 90, 1010, 10, (210, 214, 226), a)
    cv.drawRect(skia.Rect(40, 935, 50, 952), P((210, 214, 226), a))
    cv.drawRect(skia.Rect(70, 935, 80, 952), P((210, 214, 226), a))
    shown = clamp01((t - t0) / 0.7)
    for i, (x, y) in enumerate(pts):
        on = clamp01(shown * 100 - i)
        bulb(cv, x, y + 16, 12, BULBS[i % 5], on * twinkle(t, i + 50), a)
    k = pop(t, t0 + 0.05)
    text(cv, "100 BULBS", 540, 640, 120, WHITE, a * clamp01(k * 2))
    k2 = pop(t, A["w40"] - 0.05)
    cv.save()
    cv.translate(540, 1300)
    cv.scale(0.7 + 0.3 * k2, 0.7 + 0.3 * k2)
    rrect(cv, -250, -90, 250, 60, 30, YELLOW, a * clamp01(k2 * 3))
    text(cv, "40 WATTS", 0, 10, 86, INK, a * clamp01(k2 * 3))
    cv.restore()


def string_icon(cv, x, y, s, on, a, seed):
    path = skia.Path()
    path.moveTo(x - 30 * s, y)
    path.quadTo(x, y + 26 * s, x + 30 * s, y)
    cv.drawPath(path, P((40, 110, 70), a, stroke=3 * s))
    for j in range(5):
        u = j / 4
        bx = x - 30 * s + 60 * s * u
        by = y + 26 * s * 2 * u * (1 - u) + 6 * s
        bulb(cv, bx, by, 4.2 * s, BULBS[(seed + j) % 5], on, a)


def old_bulb(cv, x, y, s, on, a):
    cv.drawCircle(x, y, 26 * s * (1.9 if on > 0.5 else 0), P((255, 214, 120), 0.18 * on * a))
    cv.drawCircle(x, y, 24 * s, P(mixc((90, 92, 110), (255, 226, 140), on), a))
    rrect(cv, x - 11 * s, y + 18 * s, x + 11 * s, y + 40 * s, 4 * s, (180, 184, 196), a)


def scene_grid(cv, t, a):
    panel(cv, a)
    t0 = T["pull"]
    k_old = prog(t, A["old40"] - 0.15, 0.35)
    # 10 x 10 strings = 10,000 bulbs
    ga = a * (1 - k_old)
    if ga > 0:
        lit = clamp01((t - t0 - 0.1) / max(0.4, A["w4000"] - t0 - 0.1))
        for r in range(10):
            for c in range(10):
                i = r * 10 + c
                on = clamp01(lit * 100 - i)
                string_icon(cv, 135 + 90 * c, 760 + 56 * r, 1.25, on * twinkle(t, i + 200), ga, i)
        text(cv, "10,000 BULBS", 540, 640, 100, WHITE, ga)
        k = pop(t, A["w4000"] - 0.05)
        cv.save()
        cv.translate(540, 1430)
        cv.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
        rrect(cv, -300, -92, 300, 58, 30, YELLOW, ga * clamp01(k * 3))
        text(cv, "4,000 WATTS", 0, 8, 84, INK, ga * clamp01(k * 3))
        cv.restore()
    if k_old > 0:
        for r in range(5):
            for c in range(8):
                i = r * 8 + c
                on = clamp01((t - A["old40"]) * 40 - i * 0.5)
                old_bulb(cv, 175 + 104 * c, 800 + 118 * r, 1.3, on, a * k_old)
        text(cv, "= 40 OLD BULBS", 540, 650, 92, WHITE, a * k_old)
        text(cv, "(THE 100-WATT KIND)", 540, 1430, 46, (190, 200, 235), a * k_old, F_BOLD)


def scene_calendar(cv, t, a):
    panel(cv, a)
    text(cv, "DECEMBER", 540, 640, 100, WHITE, a)
    x0, y0, cw, ch = 120, 720, 120, 104
    for j, d in enumerate("SMTWTFS"):
        text(cv, d, x0 + cw * j + cw / 2, y0 + 30, 34, (190, 200, 235), a, F_BOLD)
    n = nights_at(t)
    for day in range(1, 32):
        idx = day + 1                    # Dec 1, 2026 is a Tuesday
        r, c = idx // 7, idx % 7
        x, y = x0 + cw * c, y0 + 50 + ch * r
        done = day <= n
        rrect(cv, x + 6, y + 6, x + cw - 6, y + ch - 6, 14, RED if done else SKY2, a)
        text(cv, str(day), x + cw / 2, y + ch / 2 + 16, 40, WHITE, a, F_MONO)
    kwh = 744 * smooth((t - T["kwh"]) / max(0.5, A["k744"] - T["kwh"] + 0.3))
    k = pop(t, A["k744"] - 0.05)
    text(cv, "6 HOURS x 31 NIGHTS", 540, 1340, 50, (190, 200, 235), a, F_BOLD)
    cv.save()
    cv.translate(540, 1450)
    cv.scale(0.85 + 0.15 * k, 0.85 + 0.15 * k)
    text(cv, f"{kwh:,.0f} kWh", 0, 0, 96, YELLOW, a, F_MONO)
    cv.restore()


def scene_receipt(cv, t, a):
    panel(cv, a)
    k_in = pop(t, T["bill"] - 0.05, 0.4)
    cv.save()
    cv.translate(540, 1030)
    cv.rotate(-2.5)
    cv.scale(0.8 + 0.2 * k_in, 0.8 + 0.2 * k_in)
    rrect(cv, -360, -400, 360, 400, 22, CARD, a)
    # zigzag bottom edge
    zz = skia.Path()
    zz.moveTo(-360, 395)
    for i in range(25):
        zz.lineTo(-360 + 30 * i + 15, 420)
        zz.lineTo(-360 + 30 * (i + 1), 395)
    zz.close()
    cv.drawPath(zz, P(CARD, a))
    text(cv, "ELECTRIC BILL", 0, -310, 54, INK, a)
    text(cv, "DECEMBER", 0, -250, 40, (120, 124, 140), a, F_MONO)
    cv.drawLine(-300, -205, 300, -205, P((200, 200, 210), a, stroke=3))
    text(cv, "744 kWh", -300, -110, 60, INK, a, F_MONO, "l")
    a2 = a * prog(t, A["avg"] - 0.1, 0.25)
    text(cv, "x $0.18", -300, -20, 60, INK, a2, F_MONO, "l")
    text(cv, "US AVERAGE PER kWh", -300, 30, 30, (120, 124, 140), a2, F_BOLD, "l")
    cv.drawLine(-300, 80, 300, 80, P((200, 200, 210), a2, stroke=3))
    k = pop(t, A["d135"] - 0.05, 0.35)
    text(cv, "TOTAL", -300, 150, 50, INK, a * clamp01(k * 3), F_BLACK, "l")
    cv.save()
    cv.translate(0, 345)
    cv.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    text(cv, "$135", 0, 0, 190, RED, a * clamp01(k * 3))
    cv.restore()
    cv.restore()


def scene_led(cv, t, a):
    house(cv, t, 5.0, a, led=prog(t, A["swap"], 0.6))
    k = pop(t, A["d25"] - 0.1, 0.35)
    cv.save()
    cv.translate(540, 520)
    cv.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
    rrect(cv, -330, -105, 330, 105, 30, GREEN, a * clamp01(k * 3))
    text(cv, "LED STRINGS", 0, -18, 64, WHITE, a * clamp01(k * 3))
    text(cv, "$25", 0, 80, 96, INK, a * clamp01(k * 3), F_MONO)
    cv.restore()
    ks = prog(t, A["swap"], 0.3) * (1 - clamp01(k * 3))
    text(cv, "SWAP TO LED", 540, 540, 90, GREEN, a * ks)


# ---------------------------------------------------------------- frame
def frame(t):
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*SKY))
    back = prog(t, T_BACK, 0.25)               # the house goes dark, then the wave starts again (frame 0)
    tt = t - END if t >= T_BACK else t
    s_stakes = A["stakes"]
    if t < s_stakes:
        scene_hook(cv, t, tt, 1.0)
    elif t < A["cut_str"]:
        scene_stakes(cv, t, 1.0)
    elif t < T["pull"]:
        scene_string(cv, t, 1.0)
    elif t < T["kwh"]:
        scene_grid(cv, t, 1.0)
    elif t < T["bill"]:
        scene_calendar(cv, t, 1.0)
    elif t < T["led"]:
        scene_receipt(cv, t, 1.0)
    elif t < T_BACK:
        scene_led(cv, t, 1.0)
    else:
        scene_hook(cv, t, tt, 1.0)
    # short white flash on each cut (except into the loop, which is a lights-off/on)
    for c in (s_stakes, A["cut_str"], T["pull"], T["kwh"], T["bill"], T["led"]):
        if 0 <= t - c < 0.12:
            cv.drawPaint(P(WHITE, 0.25 * (1 - (t - c) / 0.12)))
    hud(cv, t, reset=t >= T_BACK)
    B.watermark(cv)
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, A["stakes"] + 0.3, A["w40"] + 0.4, A["w4000"] + 0.4,
                                                    A["old40"] + 0.6, A["k744"] + 0.3, A["d135"] + 0.4,
                                                    A["swap"] + 0.3, A["d25"] + 0.5, T_BACK + 0.4, END - 1 / FPS]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "big":
        B.to_pil(frame(float(sys.argv[2]))).save(os.path.join(HERE, f"big_{sys.argv[2]}.png"))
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
                        os.path.join(HERE, "v055.silent.mp4")], check=True)
        print("v055.silent.mp4", NF, "frames")
