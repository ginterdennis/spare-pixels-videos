"""Episode 1 "Why would I need squares?" (series "What would I need that for?", YouTube test, made 6 Dec 2026).

The kid's question on a homework page; the answer is braking distance: 45 feet at 30 mph, about 180 feet at 60 mph
(4x, not 2x, because braking distance grows with the square of speed; twice the speed = 4x the energy the brakes turn
into heat); road engineers use the same square (AASHTO: braking distance = 1.075 V^2 / a) to decide how far ahead you
must be able to see. Verdict stamp: YOU'LL USE IT: EVERY TIME YOU DRIVE. Style: the series' homework-notebook look
(notebook.py). Seamless loop: the last frame is frame 0 (the doodle car in the margin keeps driving through the cut).

    python3 render.py stills [t ...] | part K N | concat N
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import skia
import notebook as N
from notebook import (P, prog, pop, win, clamp01, hand, hand_w, seg, line, box, circ, ring, underline, highlight,
                      stamp, arrow, INK, PENCIL, RED, HILITE, GREEN, DARK, PAPER)
from timing import T, A, END

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
W, H = 1080, 1920
T_BACK = END - 0.8
EP = 1

# ---------------------------------------------------------------- the road (feet -> pixels)
ROAD_X0, ROAD_X1 = 300, 560
ROAD_CX = (ROAD_X0 + ROAD_X1) / 2
Y_BRAKE = 1300            # front bumper where braking starts
PX_FT = 900 / 180         # 180 ft = 900 px
Y45 = Y_BRAKE - 45 * PX_FT
Y90 = Y_BRAKE - 90 * PX_FT
Y180 = Y_BRAKE - 180 * PX_FT
Y_CROSS = Y180 - 62       # crosswalk with the ball, just past where the 60 mph car stops
ROAD_TOP = 300


def ease_brake(u):
    """Distance share covered under constant braking after a share u of the braking time."""
    u = clamp01(u)
    return 1 - (1 - u) ** 2


# ---------------------------------------------------------------- doodles
def car_side(cv, x, y, s=1.0, a=1.0, seed=0, lines_k=1.0):
    """Side-view doodle car (frame 0, in the margin), front to the right; (x, y) = bottom left."""
    if a <= 0:
        return
    body = [(x, y - 26 * s), (x + 8 * s, y - 52 * s), (x + 58 * s, y - 56 * s), (x + 84 * s, y - 92 * s),
            (x + 160 * s, y - 92 * s), (x + 196 * s, y - 56 * s), (x + 236 * s, y - 50 * s), (x + 240 * s, y - 24 * s),
            (x + 236 * s, y - 14 * s), (x + 4 * s, y - 14 * s)]
    p = skia.Path()
    pts = N.wob(body, 1.4, seed)
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    cv.drawPath(p, P(HILITE, 0.85 * a))
    cv.drawPath(p, P(INK, a, stroke=6))
    line(cv, [(x + 92 * s, y - 84 * s), (x + 118 * s, y - 84 * s), (x + 118 * s, y - 58 * s), (x + 74 * s, y - 58 * s)],
         INK, 4, a, seed + 1, close=True)
    line(cv, [(x + 128 * s, y - 84 * s), (x + 156 * s, y - 84 * s), (x + 180 * s, y - 58 * s), (x + 128 * s, y - 58 * s)],
         INK, 4, a, seed + 2, close=True)
    for wx in (x + 52 * s, x + 188 * s):
        circ(cv, wx, y - 12 * s, 22 * s, DARK, 6, a, seed + 3, fill=PAPER)
        cv.drawCircle(wx, y - 12 * s, 6 * s, P(DARK, a))
    for k in range(3):        # speed lines behind it
        yy = y - (30 + 18 * k) * s
        seg(cv, x - (30 + 26 * k) * s, yy, x - (8 + 10 * k) * s, yy, PENCIL, 4, a * lines_k, seed + 10 + k, n=2)


def car_top(cv, cx, front_y, s=1.0, a=1.0, seed=0, ghost=False, braking=False):
    """Top-down doodle car pointing up the page; front_y = front bumper."""
    if a <= 0:
        return
    w, h = 112 * s, 176 * s
    x, y = cx - w / 2, front_y
    col = PENCIL if ghost else INK
    for wx in (x - 8 * s, x + w - 6 * s):
        for wy in (y + 26 * s, y + h - 56 * s):
            cv.drawRect(skia.Rect.MakeXYWH(wx, wy, 14 * s, 34 * s), P(col if ghost else DARK, a * (0.5 if ghost else 1)))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 26 * s, 26 * s)
    if not ghost:
        cv.drawRRect(rr, P(HILITE, 0.85 * a))
    pts = [(x + 26 * s, y), (x + w - 26 * s, y), (x + w, y + 30 * s), (x + w, y + h - 24 * s), (x + w - 20 * s, y + h),
           (x + 20 * s, y + h), (x, y + h - 24 * s), (x, y + 30 * s)]
    line(cv, pts, col, 6 if not ghost else 4, a, seed, close=True, dash=[14, 10] if ghost else None)
    line(cv, [(x + 18 * s, y + 46 * s), (x + w - 18 * s, y + 46 * s), (x + w - 26 * s, y + 74 * s),
              (x + 26 * s, y + 74 * s)], col, 4, a, seed + 1, close=True)
    line(cv, [(x + 24 * s, y + h - 46 * s), (x + w - 24 * s, y + h - 46 * s)], col, 4, a, seed + 2)
    if braking and not ghost:
        for bx in (x + 22 * s, x + w - 22 * s):
            cv.drawCircle(bx, y + h - 8 * s, 9 * s, P(RED, a))


def road(cv, a=1.0, scroll=0.0, crosswalk=True):
    """The road up the page: two edge lines and a dashed center line that scrolls (scroll in px)."""
    if a <= 0:
        return
    cv.drawRect(skia.Rect.MakeXYWH(ROAD_X0, ROAD_TOP, ROAD_X1 - ROAD_X0, 1560 - ROAD_TOP), P((236, 233, 224), a))
    seg(cv, ROAD_X0, 1560, ROAD_X0, ROAD_TOP, DARK, 7, a, 201, n=10)
    seg(cv, ROAD_X1, 1560, ROAD_X1, ROAD_TOP, DARK, 7, a, 202, n=10)
    d = 120
    off = scroll % d
    y = 1560 + off - d
    while y > ROAD_TOP + 60:
        seg(cv, ROAD_CX + 70, y, ROAD_CX + 70, y - 54, (200, 196, 186), 6, a, 203 + int(y) % 7, n=2)
        y -= d
    if crosswalk:
        for k in range(5):
            x = ROAD_X0 + 14 + k * 50
            cv.drawRect(skia.Rect.MakeXYWH(x, Y_CROSS - 36, 30, 72), P((255, 255, 255), a))
            line(cv, [(x, Y_CROSS - 36), (x + 30, Y_CROSS - 36), (x + 30, Y_CROSS + 36), (x, Y_CROSS + 36)],
                 PENCIL, 3, a, 210 + k, close=True)


def ball(cv, x, y, a=1.0, rot=0.0):
    if a <= 0:
        return
    circ(cv, x, y, 30, RED, 6, a, 220, fill=(255, 236, 236))
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    seg(cv, -28, 0, 28, 0, RED, 4, a, 221, n=3)
    seg(cv, 0, -28, 0, 28, RED, 4, a, 222, n=3)
    cv.restore()


def ruler(cv, a=1.0, upto=180):
    """Feet marks on the left of the road: 0 at the brake line, a label every 45 ft."""
    if a <= 0:
        return
    x = ROAD_X0 - 36
    seg(cv, x, Y_BRAKE, x, Y_BRAKE - upto * PX_FT, INK, 5, a, 230, n=8)
    ft = 0
    while ft <= upto + 0.1:
        y = Y_BRAKE - ft * PX_FT
        big = ft % 45 == 0
        seg(cv, x - (22 if big else 12), y, x, y, INK, 5 if big else 3, a, 231 + ft, n=2)
        if big:
            hand(cv, f"{ft}", x - 30, y + 14, 40, INK, a, align="r")
        ft += 15
    hand(cv, "FEET", x - 30, Y_BRAKE + 62, 30, PENCIL, a, align="r")


def counter(cv, mph, ft, a=1.0, bump=0.0, show_ft=True):
    if a <= 0:
        return
    x = 640
    hand(cv, "SPEED", x, 400, 34, PENCIL, a)
    hand(cv, f"{mph} MPH", x, 468, 70, INK, a)
    if show_ft:
        hand(cv, "BRAKING DISTANCE", x, 540, 34, PENCIL, a)
        sz = 92 * (1 + 0.08 * bump)
        hand(cv, f"{int(round(ft))} FT", x, 540 + sz + 4, sz, RED, a)


# ---------------------------------------------------------------- scene A: the homework page (frame 0)
HOOK_Y1, HOOK_Y2 = 1010, 1150


def homework(cv, a=1.0):
    hand(cv, "Math homework: squares", 160, 420, 50, INK, a)
    underline(cv, 160, 640, 432, INK, 4, a, 301)
    probs = ["1)   3² = 9", "2)   7² = 49", "3)   12² = 144", "4)   11² = ?"]
    for i, s in enumerate(probs):
        y = 556 + 64 * i
        hand(cv, s, 170, y - 8, 48, INK, a, bold=False)
        if i < 3:   # red check marks (drawn: the font has no check glyph)
            cx = 470
            line(cv, [(cx, y - 30), (cx + 14, y - 14), (cx + 42, y - 52)], RED, 6, a, 310 + i)


def hook_text(cv, t, a=1.0):
    if a <= 0:
        return
    hand(cv, "WHY WOULD I", 540, HOOK_Y1, 124, INK, a, align="c")
    w = hand_w("NEED SQUARES?", 124)
    ws = hand_w("SQUARES?", 124)
    x_sq = 540 + w / 2 - ws
    highlight(cv, x_sq - 8, HOOK_Y2 - 92, ws + 16, 108, a)
    hand(cv, "NEED SQUARES?", 540, HOOK_Y2, 124, INK, a, align="c")
    ring(cv, x_sq + ws / 2, HOOK_Y2 - 40, ws / 2 + 34, 82, RED, 8, a, 320)


def scene_a(cv, t, a=1.0, show_hook=True, hook_a=1.0):
    """t is the local time: 0 at frame 0, negative in the last 0.8 s before the loop point."""
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    homework(cv)
    if show_hook:
        hook_text(cv, t, hook_a)
    cx = 236 + 170 * t          # the doodle car drives along the bottom of the page through the loop point
    car_side(cv, cx, 1440, 1.0, 1.0, 330)
    seg(cv, 140, 1442, 1000, 1444, PENCIL, 4, 1.0, 340, n=8)
    cv.restore()


# ---------------------------------------------------------------- scene B: the road (stakes, 30 mph, 60 mph, why)
def scene_road(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    cv.save()
    cruising = t < T["thirty"]
    scroll = (t - T["stakes"]) * 520 if cruising else 0.0
    road(cv, 1.0, scroll)
    # the ball rolls onto the crosswalk during the stakes beat
    bk = prog(t, T["stakes"] + 0.2, 0.9)
    ball(cv, ROAD_X1 + 60 - 190 * bk, Y_CROSS, 1.0, -bk * 4)
    rk = prog(t, T["thirty"], 0.5)
    ruler(cv, rk)

    # 30 mph: brakes at "braking", stops at "45"
    b30 = A["brake30"] - 0.15
    d30 = 45 * ease_brake((t - b30) / max(0.6, A["45"] + 0.25 - b30))
    # 60 mph: brakes at "60", passes the 90 ft guess at "but", stops at "180"
    b60 = A["60"]
    d60 = 180 * ease_brake((t - b60) / max(1.0, A["180"] + 0.3 - b60))
    sixty = t >= A["double"] - 0.15
    if cruising:
        car_top(cv, ROAD_CX - 60, Y_BRAKE - 20 + 8 * math.sin(t * 7), 1.0, 1.0, 400)
    elif not sixty:
        car_top(cv, ROAD_CX - 60, Y_BRAKE - d30 * PX_FT, 1.0, 1.0, 400, braking=t >= b30)
        if t >= b30:
            seg(cv, ROAD_CX - 100, Y_BRAKE + 176, ROAD_CX - 100, Y_BRAKE + 176 - d30 * PX_FT, PENCIL, 5, 0.8, 410, n=4)
            seg(cv, ROAD_CX - 20, Y_BRAKE + 176, ROAD_CX - 20, Y_BRAKE + 176 - d30 * PX_FT, PENCIL, 5, 0.8, 411, n=4)
    else:
        car_top(cv, ROAD_CX - 60, Y45, 1.0, 0.8, 420, ghost=True)          # where the 30 mph car stopped
        hand(cv, "30", ROAD_CX - 60, Y45 + 110, 40, PENCIL, 0.9, align="c")
        enter = prog(t, A["double"] - 0.15, 0.35)
        car_top(cv, ROAD_CX - 60, Y_BRAKE - d60 * PX_FT + (1 - enter) * 300, 1.0, enter, 401, braking=t >= b60)
        if t >= b60:
            for xx in (ROAD_CX - 100, ROAD_CX - 20):
                seg(cv, xx, Y_BRAKE + 176, xx, Y_BRAKE + 176 - d60 * PX_FT, PENCIL, 5, 0.8, 412 + int(xx) % 3, n=6)
        # the guess: a dashed pencil line at 90 ft, crossed out when the car runs past it
        gk = prog(t, A["90"] - 0.25, 0.3) * (1 - prog(t, A["four"] - 0.4, 0.3))
        if gk > 0:
            seg(cv, ROAD_X0 - 10, Y90, ROAD_X1 + 30, Y90, PENCIL, 5, gk, 430, n=8, dash=[18, 12])
            hand(cv, "YOUR GUESS:", ROAD_X1 + 46, Y90 - 14, 38, PENCIL, gk)
            hand(cv, "90 FT", ROAD_X1 + 46, Y90 + 32, 46, PENCIL, gk)
        xk = prog(t, max(A["but"], b60 + 0.5), 0.3)
        xa = 1 - prog(t, A["four"] - 0.4, 0.3)
        if xk > 0 and xa > 0:
            cx, cy = ROAD_X1 + 120, Y90 + 4
            seg(cv, cx - 90, cy - 40, cx - 90 + 200 * xk, cy - 40 + 80 * xk, RED, 7, xa, 431, n=3)
            seg(cv, cx - 90, cy + 40, cx - 90 + 200 * xk, cy + 40 - 80 * xk, RED, 7, xa, 432, n=3)
    cv.restore()

    # why: four 45 ft bands on the road + the squares on the right
    wk = prog(t, A["four"] - 0.2, 0.4)
    if wk > 0:
        for i in range(4):
            ki = prog(t, A["four"] - 0.2 + 0.18 * i, 0.25)
            y1 = Y_BRAKE - 45 * (i + 1) * PX_FT
            highlight(cv, ROAD_X0 + 4, y1 + 4, ROAD_X1 - ROAD_X0 - 8, 45 * PX_FT - 8, ki * (1.0 if i % 2 == 0 else 0.6))
            hand(cv, f"{i + 1}", ROAD_X1 - 34, y1 + 45 * PX_FT / 2 + 22, 64, RED, ki, align="c")
        sk = prog(t, A["square"] - 0.3, 0.4)
        x0 = 650
        hand(cv, "30 MPH", x0, 760, 44, INK, sk)
        box(cv, x0 + 190, 712, 64, 64, INK, 5, sk, 450, fill=HILITE, fill_a=0.6)
        hand(cv, "1² = 1", x0, 850, 52, INK, sk)
        k2 = prog(t, A["square"] + 0.1, 0.4)
        hand(cv, "60 MPH", x0, 952, 44, INK, k2)
        for i in range(2):
            for j in range(2):
                box(cv, x0 + 190 + 64 * j, 904 + 64 * i, 64, 64, INK, 5, k2, 451 + 2 * i + j, fill=HILITE, fill_a=0.6)
        hand(cv, "2² = 4", x0, 1100, 52, RED, k2)
        k3 = prog(t, A["speed"] - 0.1, 0.4)
        hand(cv, "SPEED x2", x0, 1230, 54, INK, k3)
        hand(cv, "BRAKING", x0, 1300, 54, RED, k3)
        hand(cv, "DISTANCE x4", x0, 1366, 54, RED, k3)

    # counter (speed + braking distance)
    if t < A["double"] - 0.15:
        mph, ft = 30, (d30 if t >= T["thirty"] else 0)
    else:
        mph, ft = 60, d60
    bumps = [A["45"], A["180"]]
    bump = max([0.0] + [max(0.0, 1 - abs(t - b) / 0.2) for b in bumps])
    ca = 1.0 - prog(t, A["four"] - 0.3, 0.3) * 0.0
    counter(cv, mph, ft, ca, bump, show_ft=t >= T["thirty"] - 0.1)
    cv.restore()


def stakes_stamp(cv, t, a=1.0):
    k = pop(t, A["stamp"], 0.3)
    stamp(cv, ["STOP IN TIME?"], 540, 760, k, size=96, a=a)


# ---------------------------------------------------------------- scene C: energy (the brakes burn it off)
def scene_energy(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k1 = prog(t, T["energy"], 0.3)
    hand(cv, "SPEED x2", 170, 480, 64, INK, k1)
    k2 = prog(t, A["fourE"] - 0.1, 0.3)
    hand(cv, "ENERGY x4", 600, 480, 64, RED, k2)
    for i in range(2):
        for j in range(2):
            kk = prog(t, A["fourE"] + 0.12 * (2 * i + j), 0.2)
            box(cv, 640 + 70 * j, 520 + 70 * i, 70, 70, RED, 5, kk, 500 + 2 * i + j, fill=(255, 214, 200), fill_a=0.8)
    # the wheel: spinning, slowing down while the brakes squeeze
    cx, cy, r = 540, 1020, 250
    spin_rate = 9.0 * (1 - prog(t, A["burn"] - 0.4, 1.4)) + 0.4
    ang = (t - T["energy"]) * spin_rate
    circ(cv, cx, cy, r, DARK, 30, 1, 510, fill=(222, 218, 208))
    circ(cv, cx, cy, r * 0.64, INK, 6, 1, 511, fill=PAPER)
    for k in range(5):
        aa = ang + 2 * math.pi * k / 5
        seg(cv, cx + 30 * math.cos(aa), cy + 30 * math.sin(aa), cx + r * 0.62 * math.cos(aa), cy + r * 0.62 * math.sin(aa),
            INK, 6, 1, 512 + k, n=3)
    circ(cv, cx, cy, 30, INK, 6, 1, 518, fill=HILITE)
    # caliper on top of the disc
    sq = prog(t, A["burn"] - 0.5, 0.3)
    box(cv, cx - 70, cy - r * 0.64 - 36 + 10 * sq, 140, 70, RED, 6, 1, 520, fill=(255, 214, 200))
    hand(cv, "BRAKE", cx, cy - r * 0.64 + 12 + 10 * sq, 40, RED, 1, align="c")
    # heat squiggles rise off the brake
    hk = prog(t, A["burn"] - 0.3, 0.5)
    if hk > 0:
        for k in range(4):
            x = cx - 105 + 70 * k
            ph = (t * 3 + k * 0.4) % 1.0
            pts = [(x + 14 * math.sin(6 * u + k + t * 8), cy - r - 50 - 160 * u - 40 * ph) for u in [i / 10 for i in range(11)]]
            line(cv, pts, RED, 6, hk * (1 - 0.5 * ph), 530 + k)
        hand(cv, "ALL OF IT TURNS INTO HEAT", 540, 1420, 52, PENCIL, hk, align="c")
    cv.restore()


# ---------------------------------------------------------------- scene D: roads (sight distance + the formula)
def bez(p0, p1, p2, p3, u):
    v = 1 - u
    return (v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
            v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1])


CURVE = ((260, 1330), (300, 860), (560, 640), (960, 640))


def scene_roads(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k = prog(t, T["roads"], 0.4)
    # the road: a bend to the right around a wooded hill
    for off, w, col in ((0, 120, (236, 233, 224)),):
        pts = [bez(*CURVE, u / 30) for u in range(31)]
        p = skia.Path()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        cv.drawPath(p, P(col, k, stroke=w))
    for side in (-60, 60):
        pts = []
        for u in [i / 30 for i in range(31)]:
            x, y = bez(*CURVE, u)
            x2, y2 = bez(*CURVE, min(1, u + 0.01))
            dx, dy = x2 - x, y2 - y
            if u >= 1:
                x1_, y1_ = bez(*CURVE, 0.99)
                dx, dy = x - x1_, y - y1_
            l = math.hypot(dx, dy) or 1
            pts.append((x - dy / l * side, y + dx / l * side))
        line(cv, pts, DARK, 6, k, 600 + side)
    # trees on the inside of the bend (scribbled circles)
    for i, (tx, ty, tr) in enumerate(((560, 870, 70), (650, 800, 56), (500, 960, 52), (640, 930, 60), (720, 870, 44))):
        circ(cv, tx, ty, tr, GREEN, 6, k, 610 + i, fill=(206, 232, 208))
    # the car below the bend, a stalled car past it
    car_top(cv, 260, 1230, 0.55, k, 620)
    sk = prog(t, A["see"] - 0.4, 0.4)
    cv.save()
    cv.translate(840, 640)
    cv.rotate(90)
    car_top(cv, 0, -50, 0.55, sk, 630, ghost=True)
    cv.restore()
    hand(cv, "STALLED CAR", 840, 760, 36, PENCIL, sk, align="c")
    # sight line: from the driver to the stalled car, blocked by the trees
    if sk > 0:
        seg(cv, 260, 1250, 260 + (820 - 260) * sk, 1250 + (650 - 1250) * sk, RED, 5, 1, 640, n=6, dash=[16, 12])
        hand(cv, "HOW FAR AHEAD", 470, 1330, 50, RED, sk)
        hand(cv, "YOU NEED TO SEE", 470, 1392, 50, RED, sk)
    # the engineers' formula (AASHTO Green Book), the square highlighted and circled
    fk = prog(t, A["engineers"] - 0.1, 0.4)
    hand(cv, "ROAD DESIGN RULE", 160, 360, 40, PENCIL, fk, bold=False)
    s = "braking distance = 1.075 x V² / a"
    hand(cv, s, 160, 430, 52, INK, fk)
    xv = 160 + hand_w("braking distance = 1.075 x ", 52)
    wv = hand_w("V²", 52)
    hk = prog(t, A["sq2"] - 0.2, 0.3)
    highlight(cv, xv - 6, 388, wv + 12, 56, hk)
    ring(cv, xv + wv / 2, 414, wv / 2 + 26, 44, RED, 6, 1, 650, k=hk)
    cv.restore()


# ---------------------------------------------------------------- verdict (on the homework page) + loop
def verdict_stamp(cv, t, a=1.0):
    k = pop(t, A["use"] - 0.15, 0.3)
    stamp(cv, ["YOU'LL USE IT:", "EVERY TIME YOU DRIVE"], 540, 1080, k, size=84, a=a)


# ---------------------------------------------------------------- frame
def frame(t):
    N.set_boil(t)
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*PAPER))
    back = prog(t, T_BACK + 0.3, 0.45)
    tl = t if t < T_BACK else t - END
    # homework page: frame 0 until the stakes beat, again for the verdict, and it IS the last frame
    a_a = max(win(t, -1, T["stakes"] + 0.1, 0, 0.2), win(t, T["verdict"], END + 1, 0.3, 0))
    hook_a = max(win(t, -1, A["stamp"] + 0.4, 0, 0.2), back)
    scene_a(cv, tl, a_a, show_hook=True, hook_a=hook_a)
    scene_road(cv, t, win(t, T["stakes"], T["energy"] + 0.1, 0.12, 0.25))
    scene_energy(cv, t, win(t, T["energy"], T["roads"] + 0.1))
    scene_roads(cv, t, win(t, T["roads"], T["verdict"] + 0.3, 0.25, 0.3))
    stakes_stamp(cv, t, win(t, A["stamp"], T["thirty"] + 0.1, 0, 0.25))
    verdict_stamp(cv, t, win(t, A["use"] - 0.2, T_BACK + 0.32, 0, 0.3))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


def render_range(path, f0, f1):
    import kit
    w = kit.Writer(path, crf=16)
    for f in range(f0, f1):
        w.write(N.B.to_rgb(frame(f / FPS)))
    w.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2:]] or [0, A["stamp"] + 0.4, A["brake30"] + 0.2, A["45"] + 0.3,
                                                    A["90"] + 0.2, A["180"] + 0.4, A["square"] + 0.6, A["speed"] + 0.6,
                                                    A["burn"] + 0.3, A["sq2"] + 0.4, A["see"] + 0.4, A["use"] + 0.5,
                                                    T_BACK + 0.4, END - 1 / FPS]
        ims = [N.B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 7, 480 * ((len(ims) + 6) // 7)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 7) * 270, (i // 7) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "full":
        t = float(sys.argv[2])
        N.B.to_pil(frame(t)).save(os.path.join(HERE, f"full_{t:.2f}.png"))
        print("full", t)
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
                        os.path.join(HERE, "v068.silent.mp4")], check=True)
        print("v068.silent.mp4", NF, "frames")
