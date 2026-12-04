"""064 TREND #6 "Which one falls?" (made 4 Dec 2026 for Sun 6 Dec 12:55 Berlin).

The "Kung Fu Fighting bottle stack" trend (newengen, Dec 2026: take turns stacking until it stands or topples) as a
language-free prediction on a BLUEPRINT: a plan of 12 numbered bricks leaning out over a table edge, real bricks drop
into the plan one by one, a plumb line from the stack's center of mass creeps toward the table edge (readout = how
far it still has to go), brick 9 nearly tips it (0.250"), brick 10 tips it: the stack rolls off the corner in the
last second and falls out of frame; brick 1 drops in again = frame 0. Physics and timeline: plan.py.

    python3 plan.py && python3 render.py stills [t ...] | part k n | concat n
"""
import sys, os, math, json, subprocess, random
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
from scipy import ndimage
import brand as B

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/t064"
os.makedirs(SCR, exist_ok=True)
PL = json.load(open(os.path.join(HERE, "plan.json")))
W, H, FPS = 1080, 1920, PL["FPS"]
END, BEAT, NF = PL["END"], PL["BEAT"], PL["NF"]
WB, HB, D = PL["WB"], PL["HB"], PL["D"]
NMAX, NFALL = PL["NMAX"], PL["NFALL"]
MARG = PL["margins"]
FALLP = {int(k): v for k, v in PL["fall"].items()}


def bt(b):
    return b * BEAT


T_LAND = [bt(b) for b in PL["LAND_B"]]          # brick k (1-based) lands at T_LAND[k-1]
T_HOVER = bt(PL["HOVER_B"])
T_DROP10 = bt(PL["DROP10_B"])
T_DETAIL = bt(PL["DETAIL_B"])
T10 = T_LAND[-1]
T_ANSWER = T10 + 0.52                            # "10" stamps into the box (tilt ~4 deg and climbing)
FALL_T = 0.6                                     # s a brick takes to drop into place
FALL1 = 0.27                                     # brick 1's drop at the loop point

# ---------------------------------------------------------------- layout (36 px per inch)
S = 36.0
XE, TY = 480.0, 1470.0                           # table edge x, table top y
BWp, BHp = WB * S, HB * S                        # 288 x 81


def px(xi, yi):
    return XE + xi * S, TY - yi * S


def brick_c(k):
    return px(-WB / 2 + D * k, (k - 0.5) * HB)


# ---------------------------------------------------------------- palette (blueprint / cyanotype + red pencil)
PAPER = (13, 54, 112)
PAPER_DK = (10, 44, 92)
BRICK = (58, 126, 200)
INK = (236, 244, 255)
INK_SOFT = (176, 204, 240)
RED = (255, 84, 84)
HALO = (8, 34, 74)

F_MONO = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/JBMono-Bold.ttf")
F_MONO_R = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/JBMono-SemiBold.ttf")
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def back_out(u, c=1.7):
    u = clamp01(u)
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def P(rgb, a=1.0, stroke=None, dash=None, cap="round", blur=0.0):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, clamp01(a)))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == "round" else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash:
        p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0.0))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def text(cv, s, x, y, size, rgb=INK, a=1.0, face=None, align="l", halo=0):
    f = skia.Font(face or F_MONO, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    if halo:
        hp = P(HALO, a * 0.9, stroke=halo)
        cv.drawString(s, x0, y, f, hp)
    cv.drawString(s, x0, y, f, P(rgb, a))
    return w


def line(cv, x0, y0, x1, y1, rgb=INK, a=1.0, w=3.0, dash=None, cap="round"):
    cv.drawLine(x0, y0, x1, y1, P(rgb, a, stroke=w, dash=dash, cap=cap))


def snapshot(surf):
    return surf.makeImageSnapshot()


# ---------------------------------------------------------------- sprites
def brick_sprite(k, ghost=False):
    pad = 8
    w, h = int(BWp + 2 * pad), int(BHp + 2 * pad)
    surf = skia.Surface(w, h)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    r = skia.Rect.MakeXYWH(pad, pad, BWp, BHp)
    cx, cy = w / 2, h / 2
    if ghost:
        cv.drawRect(r, P(INK, 0.52, stroke=2.6, dash=(13, 9), cap="butt"))
        cv.drawCircle(cx, cy, 21, P(INK, 0.34, stroke=2.0, dash=(6, 5), cap="butt"))
        text(cv, str(k), cx, cy + 9.5, 26, INK, 0.42, align="c")
    else:
        cv.drawRect(r, P(BRICK, 1.0))
        cv.save()
        cv.clipRect(r)
        for x in range(-int(BHp) - 20, int(BWp) + 40, 14):             # 45-degree section hatch
            cv.drawLine(pad + x, pad + BHp, pad + x + BHp, pad, P(INK, 0.22, stroke=1.6))
        cv.restore()
        cv.drawRect(r, P(INK, 1.0, stroke=3.6))
        cv.drawCircle(cx, cy, 25, P(BRICK, 1.0))
        cv.drawCircle(cx, cy, 25, P(INK, 1.0, stroke=3.0))
        text(cv, str(k), cx, cy + 11, 31 if k < 10 else 27, INK, 1.0, align="c")
    return snapshot(surf), pad


BRICKS = {k: brick_sprite(k) for k in range(1, NMAX + 1)}
GHOSTS = {k: brick_sprite(k, ghost=True) for k in range(1, NMAX + 1)}


def draw_sprite(cv, spr, cx, cy, deg=0.0, a=1.0):
    img, pad = spr
    cv.save()
    cv.translate(cx, cy)
    if deg:
        cv.rotate(deg)
    p = None
    if a < 1:
        p = skia.Paint(Alphaf=clamp01(a))
    cv.drawImage(img, -img.width() / 2, -img.height() / 2, SAMP, p)
    cv.restore()


# ---------------------------------------------------------------- static layers
def paper_image():
    rng = np.random.default_rng(64)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(PAPER, np.float32)
    g = 1.0 + 0.22 * np.exp(-(((yy - 1000) / 820) ** 2 + ((xx - 520) / 640) ** 2))      # soft light in the middle
    vig = 1.0 - 0.40 * np.clip(np.hypot((xx - 540) / 600, (yy - 960) / 1050) - 0.5, 0, 1) ** 1.3
    fib = ndimage.gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.2) * 5.5
    blot = ndimage.gaussian_filter(rng.standard_normal((H // 8, W // 8)).astype(np.float32), 6) * 40
    blot = np.kron(blot, np.ones((8, 8), np.float32))[:H, :W]
    img = base[None, None, :] * (g * vig)[..., None] + (fib + blot)[..., None] * np.array([0.5, 0.8, 1.0])
    img = np.clip(img, 0, 255).astype(np.uint8)
    rgba = np.concatenate([img, np.full((H, W, 1), 255, np.uint8)], -1)
    return skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)


def draw_grid(cv, lw=1.0, x0=-40, x1=W + 40, y0=-40, y1=H + 40):
    step = S
    i0 = int(math.floor((x0 - XE) / step)); i1 = int(math.ceil((x1 - XE) / step))
    for i in range(i0, i1 + 1):
        x = XE + i * step
        major = i % 4 == 0
        cv.drawLine(x, y0, x, y1, P(INK, 0.13 if major else 0.06, stroke=(1.6 if major else 1.0) * lw, cap="butt"))
    j0 = int(math.floor((TY - y1) / step)); j1 = int(math.ceil((TY - y0) / step))
    for j in range(j0, j1 + 1):
        y = TY - j * step
        major = j % 4 == 0
        cv.drawLine(x0, y, x1, y, P(INK, 0.13 if major else 0.06, stroke=(1.6 if major else 1.0) * lw, cap="butt"))


def draw_table(cv, lw=1.0):
    slab = skia.Rect.MakeLTRB(-60, TY, XE, TY + 66)
    leg = skia.Rect.MakeLTRB(XE - 132, TY + 66, XE - 78, H + 60)
    for r in (slab, leg):
        cv.drawRect(r, P(PAPER_DK, 1.0))
    # wood grain: long wavy lines along the slab, up the leg
    for j in range(5):
        pth = skia.Path()
        y = TY + 11 + j * 11
        pth.moveTo(-60, y)
        for x in range(-60, int(XE) + 1, 24):
            pth.lineTo(x, y + 2.2 * math.sin(x / 47.0 + j * 1.7) + 1.2 * math.sin(x / 13.0 + j))
        cv.drawPath(pth, P(INK, 0.20, stroke=1.4 * lw))
    for j in range(3):
        pth = skia.Path()
        x = XE - 120 + j * 15
        pth.moveTo(x, TY + 66)
        for y in range(int(TY + 66), H + 60, 24):
            pth.lineTo(x + 2.0 * math.sin(y / 41.0 + j * 2.1), y)
        cv.drawPath(pth, P(INK, 0.20, stroke=1.4 * lw))
    cv.drawRect(slab, P(INK, 1.0, stroke=3.6 * lw))
    cv.drawRect(leg, P(INK, 1.0, stroke=3.6 * lw))


def draw_dim_h(cv, x0, x1, y, label, a=1.0, size=30, above=True, rgb=INK):
    """horizontal dimension: line, architect's tick slashes at both ends, extension stubs, label."""
    line(cv, x0, y, x1, y, rgb, a * 0.85, 2.0, cap="butt")
    for x in (x0, x1):
        line(cv, x - 7, y + 7, x + 7, y - 7, rgb, a, 2.6)
        line(cv, x, y - 12, x, y + 12, rgb, a * 0.85, 1.6, cap="butt")
    if label:
        text(cv, label, (x0 + x1) / 2, y - 12 if above else y + size + 6, size, rgb, a, align="c", halo=6)


def back_layer():
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.drawImage(paper_image(), 0, 0)
    draw_grid(cv)
    # the sheet lies on a dark desk: dark margin outside the sheet edge, then the border (double line)
    desk = skia.Path()
    desk.setFillType(skia.PathFillType.kEvenOdd)
    desk.addRect(skia.Rect.MakeLTRB(-10, -10, W + 10, H + 10))
    desk.addRect(skia.Rect.MakeLTRB(22, 22, W - 22, H - 22))
    cv.drawPath(desk, P((6, 16, 36), 1.0))
    cv.drawRect(skia.Rect.MakeLTRB(22, 22, W - 22, H - 22), P((0, 0, 0), 0.5, stroke=10, blur=6))
    cv.drawRect(skia.Rect.MakeLTRB(34, 34, W - 34, H - 34), P(INK, 0.55, stroke=3.0))
    cv.drawRect(skia.Rect.MakeLTRB(46, 46, W - 46, H - 46), P(INK, 0.30, stroke=1.4))
    draw_table(cv)
    for k in range(1, NMAX + 1):                  # the plan: 12 dashed bricks
        cx, cy = brick_c(k)
        draw_sprite(cv, GHOSTS[k], cx, cy)
    # dimensions on the plan: brick length 8", step .75" (between the right edges of bricks 11 and 12)
    c12 = brick_c(12)
    draw_dim_h(cv, c12[0] - BWp / 2, c12[0] + BWp / 2, c12[1] - BHp / 2 - 22, "8″", a=0.85, size=30)
    c11 = brick_c(11)
    xr11, xr12 = c11[0] + BWp / 2, c12[0] + BWp / 2
    yd = c11[1] + 4
    line(cv, xr11, c11[1] - BHp / 2 + 6, xr11, yd + 14, INK, 0.6, 1.6, cap="butt")
    line(cv, xr12, c12[1] + BHp / 2, xr12, yd + 14, INK, 0.6, 1.6, cap="butt")
    line(cv, xr11 - 20, yd, xr12 + 24, yd, INK, 0.8, 2.0, cap="butt")
    for x in (xr11, xr12):
        line(cv, x - 6, yd + 6, x + 6, yd - 6, INK, 0.9, 2.4)
    text(cv, ".75″", xr12 + 14, yd + 34, 26, INK, 0.85, halo=5)
    return snapshot(surf)


HOOK1, HOOK2 = "WHICH ONE", "FALLS?"
HOOK_SIZE = 112
BOX = skia.Rect.MakeLTRB(706, 252, 842, 360)             # the answer box, right of line 1
RBOX = skia.Rect.MakeLTRB(88, 606, 362, 790)             # the margin readout


def front_layer():
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    text(cv, HOOK1, 84, 344, HOOK_SIZE, INK, 1.0, halo=10)
    text(cv, HOOK2, 84, 462, HOOK_SIZE, INK, 1.0, halo=10)
    # readout box: a title-block cell with a pictogram (center-of-mass mark, plumb line, table edge)
    cv.drawRect(RBOX, P(PAPER_DK, 0.82))
    cv.drawRect(RBOX, P(INK, 0.95, stroke=3.0))
    cv.drawLine(RBOX.left(), RBOX.top() + 70, RBOX.right(), RBOX.top() + 70, P(INK, 0.7, stroke=2.0))
    pc = (RBOX.left() + 70, RBOX.top() + 30)
    com_mark(cv, pc[0], pc[1], 14)
    line(cv, pc[0], pc[1] + 14, pc[0], RBOX.top() + 60, INK, 0.9, 2.2, dash=(5, 4), cap="butt")
    ex = RBOX.left() + 150
    cv.drawRect(skia.Rect.MakeLTRB(ex - 44, RBOX.top() + 46, ex, RBOX.top() + 58), P(INK, 0.9, stroke=2.0))
    line(cv, ex, RBOX.top() + 12, ex, RBOX.top() + 46, INK, 0.9, 2.0, dash=(5, 4), cap="butt")
    draw_dim_h(cv, pc[0], ex, RBOX.top() + 22, "", a=0.9)
    B.watermark(cv)
    return snapshot(surf)


def com_mark(cv, x, y, r, a=1.0, rgb=INK, lw=1.0):
    """center-of-mass symbol: a circle in quarters, two opposite quarters filled."""
    cv.drawCircle(x, y, r + 3 * lw, P(HALO, 0.8 * a))
    rect = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
    for st in (0, 180):
        pth = skia.Path()
        pth.moveTo(x, y)
        pth.arcTo(rect, st, 90, False)
        pth.close()
        cv.drawPath(pth, P(rgb, a))
    cv.drawCircle(x, y, r, P(rgb, a, stroke=2.6 * lw))


BACK = back_layer()
FRONT = front_layer()


# ---------------------------------------------------------------- state
def margin_display(t):
    """the readout value and colour at time t."""
    if t >= T10:
        return MARG[NFALL], True
    n = sum(1 for k in range(1, NFALL) if T_LAND[k - 1] <= t)
    if n == 0:
        return MARG[1], False
    if n == 1:
        return MARG[1], False
    u = ease((t - T_LAND[n - 1]) / 0.32)
    return MARG[n - 1] + (MARG[n] - MARG[n - 1]) * u, False


ROCK_A = [0.0, 0.35, 0.4, 0.45, 0.5, 0.6, 1.1, 0.8, 0.95, 1.22]       # degrees, after brick k lands (k=1..9)
ROCK_T = [0.0, 0.22, 0.24, 0.26, 0.28, 0.32, 0.42, 0.40, 0.48, 0.86]


def rock(k, s):
    """clockwise rock (degrees) of the stack about the table corner, s seconds after brick k landed."""
    if k < 1 or s < 0:
        return 0.0
    A, T = ROCK_A[k], ROCK_T[k]
    if s < T:
        v = math.sin(math.pi * s / T)
        return A * (v ** (0.55 if k == 9 else 1.0))
    s2 = s - T
    T2 = T * 0.45
    if s2 < T2:
        return A * 0.16 * math.sin(math.pi * s2 / T2)
    return 0.0


def stack_state(t):
    """returns (bricks, rock_deg, n_on_stack) where bricks = list of (k, cx, cy, deg) in px."""
    out = []
    if t >= T10:                                  # brick 10 landed: the plan's rigid-body tip, then free flight
        f = int(round(t * FPS))
        f = min(max(FALLP), max(min(FALLP), f))
        for k, (bx, by, a) in enumerate(FALLP[f], start=1):
            x, y = px(bx, by)
            out.append((k, x, y, math.degrees(a)))
        return out, 0.0, NFALL
    n = sum(1 for k in range(1, NFALL) if T_LAND[k - 1] <= t)
    deg = rock(n, t - T_LAND[n - 1]) if n >= 1 else 0.0
    for k in range(1, n + 1):
        cx, cy = brick_c(k)
        if deg:
            cx, cy = rot_about(cx, cy, deg)
        out.append((k, cx, cy, deg))
    return out, deg, n


def rot_about(x, y, deg, ox=XE, oy=TY):
    a = math.radians(deg)
    dx, dy = x - ox, y - oy
    return ox + dx * math.cos(a) - dy * math.sin(a), oy + dx * math.sin(a) + dy * math.cos(a)


def drop_offset(k, t):
    """(visible, y offset px, alpha) for brick k while it drops in; None if not dropping."""
    tl = T_LAND[k - 1]
    if k == NFALL:
        if T_HOVER <= t < T_DROP10:
            steps = sum(1 for b in (25, 26, 27, 28) if bt(b) <= t)
            # creeps down a notch on each beat (careful hands), with a small settle after each notch
            last = max([bt(b) for b in (25, 26, 27, 28) if bt(b) <= t], default=T_HOVER)
            settle = 4 * math.exp(-(t - last) / 0.06) * math.sin((t - last) * 40) if steps else 0
            return 150 - 26 * steps + settle, clamp01((t - T_HOVER) / 0.12)
        if T_DROP10 <= t < tl:
            u = (t - T_DROP10) / (tl - T_DROP10)
            return 46 * (1 - u * u), 1.0
        return None
    t0 = tl - FALL_T
    h0 = None
    if k == 1 and t >= END - FALL1:                 # brick 1 of the next loop: a short drop once the stack is gone
        t0, tl, h0 = END - FALL1, END, 150.0
    if k == 2:                                      # brick 2 already hangs above the stack on frame 0, then drops
        t0 = 0.0
        if t >= END - 0.16:
            return min(300.0, brick_c(2)[1] - BHp / 2 - 520), clamp01((t - (END - 0.16)) / 0.12)
    if t0 <= t < tl:
        u = (t - t0) / (tl - t0)
        cy = brick_c(k)[1]
        if h0 is None:
            h0 = min(300.0, cy - BHp / 2 - 520)
        return h0 * (1 - u * u), 1.0 if k == 2 else clamp01(u / 0.12)
    return None


def dust(cv, t):
    """little drafting-style impact marks at the bottom corners of each landing brick."""
    for k in range(1, NFALL + 1):
        s = t - T_LAND[k - 1]
        if k == 1 and t > END - 0.05:
            continue
        if not (0 <= s < 0.42):
            continue
        cx, cy = brick_c(k)
        if k == NFALL:
            continue
        yb = cy + BHp / 2
        u = s / 0.42
        a = (1 - u) ** 1.5
        for side in (-1, 1):
            x0 = cx + side * BWp / 2
            for j, ang in enumerate((-35, -15, 5)):
                r0 = 10 + 34 * ease(u)
                r1 = r0 + 18 * (1 - u)
                rad = math.radians(ang)
                dx = side * math.cos(rad)
                dy = math.sin(rad)
                line(cv, x0 + dx * r0, yb + dy * r0, x0 + dx * r1, yb + dy * r1, INK, a * 0.9, 2.6)


def draw_world(cv, t, lw=1.0, plumb=True):
    bricks, deg, n = stack_state(t)
    # the edge line (table edge, dashed construction line)
    crossed = t >= T10
    ea = 0.75
    line(cv, XE, TY + 66, XE, 520, INK, 0.95 if crossed else ea, 2.6 * lw,
         dash=(16 * lw, 10 * lw), cap="butt")
    for (k, x, y, d) in bricks:
        if y - BWp > H + 40:
            continue
        draw_sprite(cv, BRICKS[k], x, y, d)
    for k in range(1, NFALL + 1):
        r = drop_offset(k, t)
        if r is None:
            continue
        off, a = r
        cx, cy = brick_c(k)
        draw_sprite(cv, BRICKS[k], cx, cy - off, 0.0, a)
    if not plumb:
        return
    # center of mass of the bricks on the stack + the plumb line down to the table top
    pa = 1.0
    if t >= T10:
        pa = 1 - clamp01((t - T10 - 0.62) / 0.16)
    if n >= 1 and pa > 0:
        xs = [b[1] for b in bricks[:n]]
        ys = [b[2] for b in bricks[:n]]
        mx, my = sum(xs) / n, sum(ys) / n
        col = RED if t >= T10 else INK
        foot = TY + 40
        line(cv, mx, my + 16, mx, foot - 22, HALO, 0.7 * pa, 7.0 * lw, cap="butt")
        line(cv, mx, my + 16, mx, foot - 22, col, pa, 2.6 * lw, dash=(9 * lw, 6 * lw), cap="butt")
        bob = skia.Path()
        bob.moveTo(mx, foot)
        bob.lineTo(mx - 9 * lw, foot - 16 * lw)
        bob.lineTo(mx, foot - 24 * lw)
        bob.lineTo(mx + 9 * lw, foot - 16 * lw)
        bob.close()
        cv.drawPath(bob, P(HALO, 0.8 * pa, stroke=5 * lw))
        cv.drawPath(bob, P(col, pa))
        com_mark(cv, mx, my, 16, pa, col, lw)


def draw_readout(cv, t):
    v, neg = margin_display(t)
    s = f"{v:.3f}″" if v >= 0 else f"-{abs(v):.3f}″"
    col = RED if neg else INK
    pulse = 0.0
    for k in range(2, NFALL + 1):
        ds = t - T_LAND[k - 1]
        if 0 <= ds < 0.3:
            pulse = (1 - ds / 0.3) * (0.10 if k < NFALL else 0.2)
    cx, cy = (RBOX.left() + RBOX.right()) / 2, RBOX.top() + 140
    cv.save()
    cv.translate(cx, cy - 18)
    cv.scale(1 + pulse, 1 + pulse)
    size = 54 if len(s) <= 6 else 48
    text(cv, s, 0, 18, size, col, 1.0, align="c")
    cv.restore()


def draw_box(cv, t):
    """the answer box right of the hook: '?' pulsing on the beat; '10' in red pencil at the answer."""
    cx, cy = (BOX.left() + BOX.right()) / 2, (BOX.top() + BOX.bottom()) / 2
    if t < T_ANSWER:
        ph = (t / BEAT) % 1.0
        pul = 0.07 * math.exp(-ph * 5)
        cv.save()
        cv.translate(cx, cy)
        cv.scale(1 + pul, 1 + pul)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-66, -54, 66, 54), 14, 14)
        cv.drawRRect(r, P(PAPER_DK, 0.9))
        cv.drawRRect(r, P(INK, 1.0, stroke=4.0))
        text(cv, "?", 0, 31, 88, INK, 1.0, align="c")
        cv.restore()
        return
    u = clamp01((t - T_ANSWER) / 0.22)
    sc = 1.35 - 0.35 * back_out(u)
    cv.save()
    cv.translate(cx, cy)
    cv.scale(sc, sc)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-66, -54, 66, 54), 14, 14)
    cv.drawRRect(r, P(PAPER_DK, 0.9))
    cv.drawRRect(r, P(RED, 1.0, stroke=5.0))
    text(cv, "10", 0, 31, 88, RED, 1.0, align="c")
    cv.restore()
    pencil_circle(cv, cx, cy, 80, 68, clamp01((t - T_ANSWER - 0.05) / 0.3), seed=3)


def pencil_circle(cv, cx, cy, rx, ry, p, seed=0, w=4.2):
    """a hand-drawn red pencil loop (a bit more than one turn), drawn on with p in 0..1."""
    if p <= 0:
        return
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    pth = skia.Path()
    n = 90
    turns = 1.18
    for i in range(int(n * p) + 1):
        a = ph + 2 * math.pi * turns * i / n
        k = 1 + 0.05 * math.sin(a * 2 + seed) + 0.03 * i / n
        x, y = cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)
        (pth.moveTo if i == 0 else pth.lineTo)(x, y)
    cv.drawPath(pth, P(RED, 0.95, stroke=w))


BUB_C, BUB_R = (206, 1072), 118
FOCUS = (XE - 4, TY + 2)
ZOOM = 5.0


def draw_detail(cv, t):
    """DETAIL bubble: the table corner at 5x, plumb line vs table edge, with the gap dimensioned."""
    t_close = T10 + 0.66
    if t < T_DETAIL or t > t_close + 0.2:
        return
    a_open = back_out((t - T_DETAIL) / 0.28)
    a_close = 1 - ease((t - t_close) / 0.2)
    sc = max(0.0, min(a_open, 1.0) * a_close if t > t_close else a_open)
    if sc <= 0.01:
        return
    cx, cy = BUB_C
    r = BUB_R * sc
    # leader to the corner
    la = clamp01((t - T_DETAIL) / 0.3) * (a_close if t > t_close else 1)
    ang = math.atan2(FOCUS[1] - cy, FOCUS[0] - cx)
    line(cv, cx + r * math.cos(ang), cy + r * math.sin(ang), FOCUS[0], FOCUS[1], INK, 0.8 * la, 2.2)
    cv.drawCircle(FOCUS[0], FOCUS[1], 18, P(INK, 0.8 * la, stroke=2.2))
    cv.save()
    clip = skia.Path()
    clip.addCircle(cx, cy, r)
    cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    cv.drawCircle(cx, cy, r, P(PAPER, 1.0))
    cv.save()
    cv.translate(cx, cy)
    cv.scale(ZOOM * sc, ZOOM * sc)
    cv.translate(-FOCUS[0], -FOCUS[1])
    lw = 1.0 / ZOOM * 1.7
    draw_grid(cv, lw, FOCUS[0] - 60, FOCUS[0] + 60, FOCUS[1] - 60, FOCUS[1] + 60)
    draw_table(cv, lw)
    draw_world(cv, t, lw=lw)
    cv.restore()
    # the gap, dimensioned in bubble space
    bricks, deg, n = stack_state(t)
    if n >= 1 and t < T10 + 0.62:
        mx = sum(b[1] for b in bricks[:n]) / n
        gx = cx + (mx - FOCUS[0]) * ZOOM * sc
        ex = cx + (XE - FOCUS[0]) * ZOOM * sc
        yy = cy + 42 * sc
        v, neg = margin_display(t)
        col = RED if neg else INK
        if abs(ex - gx) > 4:
            draw_dim_h(cv, min(gx, ex), max(gx, ex), yy, "", a=1.0, rgb=col)
        s = f"{v:.3f}″" if v >= 0 else f"-{abs(v):.3f}″"
        text(cv, s, cx, cy + 90 * sc, 32 * sc, col, 1.0, align="c", halo=6)
    cv.restore()
    cv.drawCircle(cx, cy, r, P(HALO, 0.6, stroke=7))
    cv.drawCircle(cx, cy, r, P(INK, 1.0, stroke=3.4))


def draw_answer_ghost(cv, t):
    """after the stack is gone: ghost brick 10 circled in red pencil."""
    if t < T10 + 0.8:
        return
    cx, cy = brick_c(NFALL)
    pencil_circle(cv, cx, cy, 44, 40, clamp01((t - T10 - 0.8) / 0.25), seed=7, w=3.6)


def frame(t):
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.drawImage(BACK, 0, 0)
    draw_world(cv, t)
    dust(cv, t)
    draw_answer_ghost(cv, t)
    draw_detail(cv, t)
    cv.drawImage(FRONT, 0, 0)
    draw_readout(cv, t)
    draw_box(cv, t)
    return surf


def rgb_of(surf):
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


# ---------------------------------------------------------------- commands
def stills(ts, out):
    from PIL import Image
    ims = [Image.fromarray(rgb_of(frame(t))) for t in ts]
    tw, th = 360, 640
    cols = min(len(ims), 6)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 6), rows * (th + 30)), (255, 255, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * (tw + 6), (i // cols) * (th + 30)
        sheet.paste(im.resize((tw, th)), (x, y))
        d.text((x + 6, y + th + 8), f"{t:.2f}s", fill=(0, 0, 0))
    sheet.save(out, quality=90)
    return ims


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if cmd == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.5, 1.0, 2.6, 5.0, 9.4, 11.0, 13.8, 14.2, 14.5, 14.8, 14.967]
        stills(ts, os.path.join(SCR, "stills.jpg"))
        print(os.path.join(SCR, "stills.jpg"))
    elif cmd == "big":
        from PIL import Image
        for x in sys.argv[2:]:
            t = float(x)
            Image.fromarray(rgb_of(frame(t))).save(os.path.join(SCR, f"big_{t:.2f}.png"))
            print(os.path.join(SCR, f"big_{t:.2f}.png"))
    elif cmd == "part":
        k, n = int(sys.argv[2]), int(sys.argv[3])
        from kit import Writer
        f0, f1 = NF * k // n, NF * (k + 1) // n
        wr = Writer(os.path.join(SCR, f"part{k}.mp4"), crf=16)
        for f in range(f0, f1):
            wr.write(rgb_of(frame(f / FPS)))
        wr.close()
        print("part", k, f0, f1)
    elif cmd == "concat":
        n = int(sys.argv[2])
        lst = os.path.join(SCR, "parts.txt")
        open(lst, "w").write("".join(f"file '{os.path.join(SCR, f'part{k}.mp4')}'\n" for k in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(SCR, "v064.silent.mp4")], check=True)
        print(os.path.join(SCR, "v064.silent.mp4"))
    elif cmd == "seam":
        a, b = rgb_of(frame(0.0)).astype(float), rgb_of(frame((NF - 1) / FPS)).astype(float)
        c = rgb_of(frame(1 / FPS)).astype(float)
        print("last vs first", np.abs(a - b).mean(), " frame0 vs frame1", np.abs(a - c).mean())


if __name__ == "__main__":
    main()
