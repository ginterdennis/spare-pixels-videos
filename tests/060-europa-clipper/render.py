"""060 "To reach Jupiter, it came back." (NEWS, daily current-affairs explainer, made 3 Dec 2026 for Fri 4 Dec).

NASA's Europa Clipper flew past Earth on Thu Dec 3, 2026 (about 2,000 miles up, closer than GPS satellites at
12,550 miles) for a gravity assist toward Jupiter. Why come back? The truck example (a ball thrown at a truck driving
toward you bounces back way faster: 30 mph in, 130 mph out), Earth is the truck (about 67,000 mph around the Sun),
the fuel (almost half its launch weight) is saved for braking at Jupiter, so it swung past Earth to steal some of
that speed for free. SCIENCE tag, Neon Eclipse (kit/brand.py). Frame 0 = the spacecraft slinging around Earth.
Running number: miles Earth travels around the Sun while you watch (18.6 a second). Seamless loop.

    python3 render.py stills | big t... | part k n | concat n
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END, S1, S2, S3, S4, T_BACK

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
MPS = 67000 / 3600                       # Earth around the Sun: miles a second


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


def earth(cv, cx, cy, r, a=1.0, spin=0.0, rim=True):
    """The planet: dark disc, faint meridians, an eclipse-gradient rim."""
    if a <= 0:
        return
    cv.drawCircle(cx, cy, r, paint(B.PLANET, a))
    cv.save()
    cv.clipPath(circle_path(cx, cy, r), doAntiAlias=True)
    for k in range(6):
        ph = (k / 6 + spin) % 1.0
        x = cx + r * math.cos(math.pi * ph)
        rr = skia.Rect.MakeLTRB(cx - abs(x - cx), cy - r, cx + abs(x - cx), cy + r)
        cv.drawOval(rr, paint(B.DUSK, 0.8 * a, stroke=max(1.2, r / 90)))
    for k in (-2, -1, 0, 1, 2):
        yy = cy + k * r * 0.38
        hw = math.sqrt(max(0.0, r * r - (yy - cy) ** 2))
        cv.drawLine(cx - hw, yy, cx + hw, yy, paint(B.DUSK, 0.8 * a, stroke=max(1.2, r / 90)))
    cv.restore()
    if rim:
        glow_stroke(cv, circle_path(cx, cy, r), B.CYAN, max(2.0, r / 50), a=a, shader=B.gradient(cx - r, cx + r), glow=0.9)


def craft(cv, x, y, s, a=1.0, glow=1.0):
    """Europa Clipper, schematic: a body, the high-gain dish, two long solar wings, a cyan glow."""
    if a <= 0:
        return
    cv.drawCircle(x, y, 34 * s, paint(B.CYAN, 0.45 * a * glow, blur=16 * s))
    for d in (-1, 1):
        rr = skia.Rect.MakeXYWH(x + d * 12 * s - (46 * s if d < 0 else 0), y - 6 * s, 46 * s, 12 * s)
        cv.drawRect(rr, paint(B.CYAN, 0.3 * a))
        cv.drawRect(rr, paint(B.STAR, a, stroke=1.8 * s))
    cv.drawRect(skia.Rect.MakeXYWH(x - 9 * s, y - 10 * s, 18 * s, 20 * s), paint(B.STAR, a))
    cv.drawCircle(x, y - 15 * s, 8 * s, paint(B.STAR, a, stroke=2 * s))


# ---------------------------------------------------------------- the flyby: a hyperbola around Earth (scenes 1 and 5)
EC = (540.0, 1120.0)
ER = 172.0
ECC = 1.25                                # bend ~106 deg (schematic; the altitude is to scale)
RP = 1.5 * ER                             # periapsis: 3,959 + ~2,000 miles = 1.5 Earth radii (to scale)
HA = RP / (ECC - 1)
HB = HA * math.sqrt(ECC ** 2 - 1)
F0 = 0.40                                 # frame 0: just past periapsis, flying out
FMAX = 1.0


def M_of(F):
    return ECC * math.sinh(F) - F


def F_of(M):
    F = math.asinh(M / ECC) if abs(M) < 1 else math.copysign(math.log(2 * abs(M) / ECC + 1.8), M)
    for _ in range(30):
        F -= (ECC * math.sinh(F) - F - M) / (ECC * math.cosh(F) - 1)
    return F


def fly_xy(F):
    xp = HA * (ECC - math.cosh(F))          # toward periapsis (down on screen)
    yp = HB * math.sinh(F)                  # along the pass (left to right)
    return EC[0] + yp, EC[1] + xp


M0 = M_of(F0)
KM = M0 / 2.0                             # mean-anomaly rate: periapsis 2 s before the loop (on "speed, for free")
M_START = M_of(-FMAX)


def fly_F(t):
    """Scene 1 continues from frame 0; scene 5 arrives at frame 0 exactly at END (same rate: smooth seam)."""
    if t >= S4 - 0.4:
        return F_of(M0 - KM * (END - t))
    return F_of(M0 + KM * t)


def flyby(cv, t, a=1.0, peri_mark=0.0, glow_after=0.0):
    F = fly_F(t)
    f_lo = -FMAX - 0.6
    n = 90
    pts = [fly_xy(f_lo + (F - f_lo) * i / n) for i in range(n + 1)]
    path = B.path_of(pts)
    x0, x1 = pts[0][0], pts[-1][0]
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
                                        [B.col(B.CYAN, 0.0), B.col(B.CYAN, 1.0)], [0.0, 1.0])
    w = 5.0
    cv.drawPath(path, paint(B.CYAN, 0.5 * a * (1 + glow_after), stroke=w * 3.2, blur=w * 1.3, shader=sh))
    cv.drawPath(path, paint(B.CYAN, a, stroke=w, shader=sh))
    sh2 = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
                                         [B.col(B.FLARE, 0.0), B.col(B.FLARE, 0.8)], [0.0, 1.0])
    cv.drawPath(path, paint(B.FLARE, a, stroke=1.6, shader=sh2))
    if peri_mark > 0:
        px, py = fly_xy(0.0)
        pd = paint(B.HAZE, a * peri_mark, stroke=2.5)
        pd.setPathEffect(skia.DashPathEffect.Make([10, 8], 0))
        cv.drawLine(px, EC[1] + ER + 4, px, py - 12, pd)
        cv.drawCircle(px, py, 11, paint(B.SUN_PINK, a * peri_mark))
        cv.drawCircle(px, py, 24, paint(B.SUN_PINK, 0.35 * a * peri_mark, blur=8))
    hx, hy = fly_xy(F)
    craft(cv, hx, hy, 1.45, a)
    return hx, hy


# ---------------------------------------------------------------- top block: counter + hook
def counter(cv, t, a=1.0, pulse=0.0):
    n = MPS * max(0.0, t)
    label(cv, "EARTH, WHILE YOU WATCH", 90, 360, B.HAZE, 26, a)
    scaled(cv, 90, 448, 1 + 0.08 * pulse)
    text(cv, f"+{n:,.0f} MILES", 0, 0, "mono", 66, B.STAR, a)
    cv.restore()


def hook_block(cv, t, a=1.0, dy=0.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per)
    scaled(cv, 90, 625 + dy, s)
    sz = B.fit(["TO REACH", "JUPITER,"], "display", 124, 850)
    text(cv, "TO REACH", 0, 0, "display", sz, B.STAR, a)
    text(cv, "JUPITER,", 0, sz * 1.1, "display", sz, B.STAR, a)
    gradient_text(cv, "IT CAME BACK.", 0, sz * 1.1 + 112, "display_black", B.fit(["IT CAME BACK."], "display_black", 160, 850), a)
    cv.restore()


# ---------------------------------------------------------------- scene 1: frame 0, DEC 3, 2,000 miles, GPS
GPS_R = (3959 + 12550) / 3959            # GPS orbit radius in Earth radii (gps.gov: 12,550 miles up)


def cam1(t):
    """Camera scale about the Earth: punch in on the stakes beat, pull out to show the GPS ring."""
    if t > S1 + 0.5 or t < 0:
        return 1.0
    s = 1.0 + 0.22 * pop(t, A["stakes"] - 0.05, 0.3)
    s += (0.42 - s) * prog(t, A["gps"] - 0.25, 0.7)
    return s


def pan1(t):
    return 150.0 * prog(t, A["gps"] - 0.25, 0.7) if 0 <= t <= S1 + 0.5 else 0.0


def scene1(cv, t, a):
    if a <= 0:
        return
    s = cam1(t)
    dy = pan1(t)
    kg = prog(t, A["gps"] - 0.2, 0.6)
    cv.save()
    cv.translate(EC[0], EC[1] + dy)
    cv.scale(s, s)
    cv.translate(-EC[0], -EC[1])
    if kg > 0:                               # GPS orbit ring + its satellites
        pr = paint(B.HAZE, 0.75 * a * kg, stroke=2.5 / s)
        pr.setPathEffect(skia.DashPathEffect.Make([14 / s, 12 / s], 0))
        cv.drawCircle(EC[0], EC[1], GPS_R * ER, pr)
        for j in range(6):
            th = 2 * math.pi * (j / 6 + 0.05 * t)
            gx, gy = EC[0] + GPS_R * ER * math.cos(th), EC[1] + GPS_R * ER * math.sin(th)
            cv.drawCircle(gx, gy, 9 / s, paint(B.STAR, a * kg))
            cv.drawCircle(gx, gy, 20 / s, paint(B.STAR, 0.25 * a * kg, blur=6 / s))
    earth(cv, EC[0], EC[1], ER, a, spin=t / END)
    km = prog(t, A["m2000"] - 0.15, 0.35) if t < S1 + 0.5 else 0.0
    flyby(cv, t, a, peri_mark=km)
    cv.restore()
    # labels in screen space (inside x 90-930, y 220-1500)
    ks = pop(t, A["stakes"] - 0.05, 0.35) if t < S1 + 0.5 else 0.0
    if ks > 0:
        aa = a * clamp01(ks * 2)
        B.pill(cv, "THURSDAY, DEC 3", 90, 560, B.TOPIC["SCIENCE"], 32, aa)
        label(cv, "NASA'S EUROPA CLIPPER", 90, 680, B.STAR, 30, aa * (1 - kg))
    if km > 0:
        k2 = pop(t, A["m2000"] - 0.1, 0.4)
        scaled(cv, 90, 820, 0.7 + 0.3 * k2)
        gradient_text(cv, "2,000 MILES UP", 0, 0, "display_black", B.fit(["2,000 MILES UP"], "display_black", 104, 840),
                      a * clamp01(k2 * 2))
        cv.restore()
        px, py = fly_xy(0.0)
        sx, sy = EC[0] + (px - EC[0]) * s, EC[1] + dy + (py - EC[1]) * s
        label(cv, "ABOUT", sx + 40, min(sy - 30, 1440) - 30 * kg, B.HAZE, 24, a * km * (1 - kg))
        label(cv, "2,000 MI", sx + 40, min(sy, 1470) - 30 * kg, B.STAR, 28, a * km * (1 - kg))
    if kg > 0:
        label(cv, "CLOSER THAN GPS SATELLITES", 90, 880, B.STAR, 30, a * kg)
        gy = EC[1] + dy + GPS_R * ER * s          # bottom of the GPS ring
        label(cv, "GPS ORBIT", 540, min(gy - 120, 1440), B.HAZE, 26, a * kg, align="c")
        label(cv, "12,550 MILES UP", 540, min(gy - 82, 1478), B.STAR, 28, a * kg, align="c")


# ---------------------------------------------------------------- scene 2: the truck and the ball
ROAD = 1290
YOU_X = 160
HIT_X = 600                               # the truck's front bumper when the ball hits it
VT = 70.0                                 # truck speed on screen (px/s; schematic)


def truck_x(t):
    return HIT_X + VT * (A["bounces"] - t)


def truck(cv, xf, a=1.0):
    """A box truck driving left (cab on the left): neon outline in ultraviolet with a white core."""
    if a <= 0:
        return
    y = ROAD - 34
    cab = skia.Path()
    cab.moveTo(xf, y); cab.lineTo(xf, y - 100); cab.lineTo(xf + 40, y - 165); cab.lineTo(xf + 125, y - 165)
    cab.lineTo(xf + 125, y); cab.close()
    box = skia.Path()
    box.addRect(skia.Rect.MakeLTRB(xf + 135, y - 235, xf + 470, y))
    win_ = skia.Path()
    win_.moveTo(xf + 14, y - 100); win_.lineTo(xf + 46, y - 150); win_.lineTo(xf + 110, y - 150); win_.lineTo(xf + 110, y - 100)
    win_.close()
    cv.drawPath(cab, paint(B.NIGHT, a))
    cv.drawPath(box, paint(B.NIGHT, a))
    for p in (cab, box):
        glow_stroke(cv, p, B.ULTRAVIOLET, 4, a=a, glow=0.8)
    glow_stroke(cv, win_, B.ULTRAVIOLET, 2.5, a=0.8 * a, glow=0.5, core=False)
    for wx in (xf + 70, xf + 300, xf + 400):
        cv.drawCircle(wx, y + 2, 32, paint(B.VOID, a))
        glow_stroke(cv, circle_path(wx, y + 2, 30), B.ULTRAVIOLET, 4, a=a, glow=0.7)
        cv.drawCircle(wx, y + 2, 8, paint(B.HAZE, a))
    for j in range(4):                       # speed lines behind the box
        yy = y - 200 + j * 50
        cv.drawLine(xf + 500, yy, xf + 560 + 20 * (j % 2), yy, paint(B.HAZE, 0.5 * a, stroke=3))


def ball_x(t):
    tt, tb = A["throw"], A["bounces"]
    vin = (HIT_X - 14 - YOU_X) / max(0.3, tb - tt)
    if t < tt:
        return YOU_X, 0.0
    if t < tb:
        return YOU_X + vin * (t - tt), vin
    return HIT_X - 14 - vin * (130 / 30) * (t - tb), -vin * 130 / 30


def scene2(cv, t, a):
    if a <= 0:
        return
    # the road
    cv.drawLine(-10, ROAD, 1090, ROAD, paint(B.DUSK, a, stroke=4))
    pd = paint(B.DUSK, a, stroke=4)
    pd.setPathEffect(skia.DashPathEffect.Make([40, 30], (t * VT) % 70))
    cv.drawLine(-10, ROAD + 60, 1090, ROAD + 60, pd)
    # you
    cv.drawCircle(YOU_X, ROAD - 12, 13, paint(B.STAR, a))
    label(cv, "YOU", YOU_X, ROAD + 120, B.STAR, 34, a, align="c")
    xf = truck_x(t)
    truck(cv, xf, a)
    label(cv, "TRUCK: 50 MPH", min(max(xf + 140, 400), 930 - B.measure("TRUCK: 50 MPH", "mono", 34, 0.2)), ROAD - 300, B.STAR, 34, a * prog(t, A["truckw"] - 0.1, 0.3))
    # the ball (sun-pink marker), its trail
    bx, v = ball_x(t)
    by = ROAD - 150
    if t < A["throw"]:
        by = ROAD - 70 - 80 * prog(t, A["throw"] - 0.35, 0.35)
    if bx > -60:
        if v != 0:
            n = 8 if v > 0 else 14
            for j in range(1, n):
                cv.drawCircle(bx - math.copysign(1, v) * j * (10 if v > 0 else 22), by, 14 - j * (0.9 if v > 0 else 0.8),
                              paint(B.SUN_PINK, 0.3 * a * (1 - j / n)))
        cv.drawCircle(bx, by, 30, paint(B.SUN_PINK, 0.35 * a, blur=10))
        cv.drawCircle(bx, by, 16, paint(B.SUN_PINK, a))
    kin = prog(t, A["throw"], 0.25) * (1 - prog(t, A["bounces"] - 0.05, 0.15))
    if kin > 0:
        label(cv, "BALL: 30 MPH", max(YOU_X - 40, min(bx - 100, 480)), by - 64, B.SUN_PINK, 34, a * kin)
    # the hit: a flash on the bumper
    kh = pop(t, A["bounces"] - 0.02, 0.25) * (1 - prog(t, A["bounces"] + 0.25, 0.4))
    if kh > 0:
        cv.drawCircle(HIT_X - 10, by, 60 * kh, paint(B.FLARE, 0.5 * a * kh, blur=18))
    # the heading, then the readout
    kt = prog(t, T["truck"] + 0.05, 0.3) * (1 - prog(t, A["faster"] - 0.3, 0.2))
    if kt > 0:
        text(cv, "HERE'S THE TRICK.", 90, 760, "display", B.fit(["HERE'S THE TRICK."], "display", 80, 840), B.STAR, a * kt)
    ko = pop(t, A["faster"] - 0.1, 0.4)
    if ko > 0:
        label(cv, "BOUNCES BACK AT", 90, 650, B.HAZE, 28, a * clamp01(ko * 2))
        scaled(cv, 90, 800, 0.7 + 0.3 * ko)
        gradient_text(cv, "130 MPH", 0, 0, "display_black", 150, a * clamp01(ko * 2))
        cv.restore()
    kst = prog(t, A["steals"] - 0.1, 0.35)
    if kst > 0:
        label(cv, "THE EXTRA CAME", 90, 900, B.STAR, 30, a * kst)
        label(cv, "FROM THE TRUCK", 90, 945, B.STAR, 30, a * kst)
        # a pulse from the truck toward the ball's exit
        u = clamp01((t - A["steals"]) / 0.6)
        if 0 < u < 1:
            cv.drawCircle(xf + 230 - 400 * u, ROAD - 150, 26, paint(B.ULTRAVIOLET, 0.6 * a * (1 - u), blur=10))


# ---------------------------------------------------------------- scene 3: Earth is the truck, 67,000 mph
SUN = (300.0, 1160.0)
ORB = 470.0


def earth_angle(t):
    return math.radians(-14 + 5.5 * (t - S2))   # counterclockwise on screen: Earth on the right side moving up


def scene3(cv, t, a):
    if a <= 0:
        return
    # the Sun: the pink ring (brand sun ring)
    cv.drawCircle(SUN[0], SUN[1], 90, paint(B.MAGENTA, 0.18 * a, blur=36))
    glow_stroke(cv, circle_path(SUN[0], SUN[1], 80), B.SUN_PINK, 6, a=a)
    label(cv, "SUN", SUN[0], SUN[1] + 14, B.STAR, 28, a * prog(t, A["sun"] - 0.1, 0.3), align="c")
    # the orbit
    po = paint(B.HAZE, 0.45 * a, stroke=3)
    po.setPathEffect(skia.DashPathEffect.Make([12, 12], 0))
    cv.drawCircle(SUN[0], SUN[1], ORB, po)
    th = earth_angle(t)
    # the trail along the orbit, behind Earth
    arc = skia.Path()
    rect = skia.Rect.MakeLTRB(SUN[0] - ORB, SUN[1] - ORB, SUN[0] + ORB, SUN[1] + ORB)
    arc.addArc(rect, -math.degrees(th), 34)
    glow_stroke(cv, arc, B.CYAN, 5, a=a, glow=0.9)
    ex, ey = SUN[0] + ORB * math.cos(th), SUN[1] - ORB * math.sin(th)
    earth(cv, ex, ey, 58, a, spin=t / END)
    kt = pop(t, A["etruck"] - 0.1, 0.35)
    if kt > 0:
        B.pill(cv, "THE TRUCK", min(ex - 20, 700), ey - 150, B.ULTRAVIOLET, 28, a * clamp01(kt * 2))
    kh = prog(t, A["earthw"], 0.3) * (1 - prog(t, A["m67"] - 0.35, 0.2))
    if kh > 0:
        text(cv, "EARTH IS", 90, 640, "display", 80, B.STAR, a * kh)
        text(cv, "THE TRUCK.", 90, 735, "display", 80, B.STAR, a * kh)
    km = pop(t, A["m67"] - 0.1, 0.4)
    if km > 0:
        label(cv, "EARTH AROUND THE SUN", 90, 600, B.HAZE, 28, a * clamp01(km * 2))
        scaled(cv, 90, 740, 0.7 + 0.3 * km)
        gradient_text(cv, "67,000 MPH", 0, 0, "display_black", B.fit(["67,000 MPH"], "display_black", 130, 840),
                      a * clamp01(km * 2))
        cv.restore()
        B.source_chip(cv, "NASA: ABOUT 67,000 MILES PER HOUR", 1420, a * prog(t, A["m67"] + 0.3, 0.4))


# ---------------------------------------------------------------- scene 4: almost half fuel, saved for braking
def scene4(cv, t, a):
    if a <= 0:
        return
    cx, cy = 540, 1010
    s = 2.6
    # wings, body, dish (a bigger, cleaner drawing of the craft)
    for d in (-1, 1):
        for j in range(5):
            x0 = cx + d * (40 + j * 62) - (58 if d < 0 else 0)
            rr = skia.Rect.MakeXYWH(x0, cy - 32, 58, 64)
            cv.drawRect(rr, paint(B.CYAN, 0.12 * a))
            cv.drawRect(rr, paint(B.CYAN, 0.9 * a, stroke=2.5))
        cv.drawLine(cx + d * 30, cy, cx + d * 40, cy, paint(B.STAR, a, stroke=4))
    body = skia.Rect.MakeXYWH(cx - 30, cy - 70, 60, 150)
    cv.drawRect(body, paint(B.NIGHT, a))
    # the fuel inside the body: fills to 47 % (6,060 of 12,800 lb)
    kf = prog(t, A["half"] - 0.4, 0.6)
    fh = 150 * 0.473 * kf
    cv.drawRect(skia.Rect.MakeXYWH(cx - 30, cy + 80 - fh, 60, fh), paint(B.SUN_PINK, 0.85 * a))
    glow_stroke(cv, B.path_of([(cx - 30, cy - 70), (cx + 30, cy - 70), (cx + 30, cy + 80), (cx - 30, cy + 80), (cx - 30, cy - 70)]),
                B.CYAN, 3, a=a, glow=0.7)
    dish = skia.Rect.MakeXYWH(cx - 55, cy - 125, 110, 44)
    glow_stroke(cv, skia.Path().addOval(dish), B.CYAN, 3, a=a, glow=0.7)
    label(cv, "EUROPA CLIPPER AT LAUNCH", 540, 860, B.HAZE, 26, a, align="c")
    # the bar: fuel share of the launch weight
    B.progress_bar(cv, 0.473 * kf, "FUEL", "6,060 OF 12,800 LB", x=90, y=1190, w=840, a=a * prog(t, A["launch"] - 0.1, 0.3))
    kh = pop(t, A["half"] - 0.1, 0.4)
    if kh > 0:
        scaled(cv, 90, 700, 0.7 + 0.3 * kh)
        gradient_text(cv, "ALMOST HALF", 0, 0, "display_black", B.fit(["ALMOST HALF"], "display_black", 128, 840), a * clamp01(kh * 2))
        cv.restore()
    kb = prog(t, A["braking"] - 0.1, 0.35)
    if kb > 0:
        label(cv, "SAVED FOR BRAKING", 90, 1330, B.STAR, 30, a * kb)
    kj = pop(t, A["jupiter"] - 0.1, 0.4)
    if kj > 0:
        label(cv, "AT JUPITER, APRIL 2030", 90, 1375, B.STAR, 30, a * clamp01(kj * 2))
        jx, jy, jr = 820, 1360, 66 * (0.6 + 0.4 * kj)
        cv.drawCircle(jx, jy, jr, paint(B.NIGHT, a))
        cv.save()
        cv.clipPath(circle_path(jx, jy, jr), doAntiAlias=True)
        for k, (dy, w) in enumerate([(-0.5, 0.12), (-0.18, 0.16), (0.15, 0.1), (0.45, 0.14)]):
            cv.drawRect(skia.Rect.MakeXYWH(jx - jr, jy + dy * jr, 2 * jr, w * jr), paint(B.HAZE if k % 2 else B.ULTRAVIOLET, 0.55 * a))
        cv.restore()
        glow_stroke(cv, circle_path(jx, jy, jr), B.ULTRAVIOLET, 3, a=a * clamp01(kj * 2), glow=0.6)


# ---------------------------------------------------------------- scene 5: the swing, into frame 0
def scene5(cv, t, a):
    if a <= 0:
        return
    earth(cv, EC[0], EC[1], ER, a, spin=t / END)
    ga = prog(t, A["steal"], 0.4) * (1 - prog(t, T_BACK - 0.2, 0.5))
    flyby(cv, t, a, glow_after=0.6 * ga)
    kf = pop(t, A["free"] - 0.1, 0.35) * (1 - prog(t, T_BACK - 0.25, 0.3))
    if kf > 0:
        B.pill(cv, "FUEL USED FOR THE PUSH: 0", 540, 820, B.CYAN, 32, a * clamp01(kf * 2), align="c")
    ks = prog(t, A["steal"] - 0.1, 0.3) * (1 - prog(t, T_BACK - 0.25, 0.3))
    if ks > 0:
        text(cv, "A SLIVER OF", 90, 640, "display", 72, B.STAR, a * ks)
        text(cv, "EARTH'S SPEED.", 90, 735, "display", B.fit(["EARTH'S SPEED."], "display", 72, 840), B.STAR, a * ks)


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    B.topic_tag(cv, "SCIENCE")
    B.watermark(cv)
    pulse = pop(t, A["m67"] - 0.05, 0.3) * (1 - prog(t, A["m67"] + 0.5, 0.4))
    counter(cv, t, pulse=pulse)
    back = prog(t, T_BACK, 0.75)
    a1 = win(t, -1, S1 + 0.1, 0, 0.3)
    scene1(cv, t, a1)
    out = prog(t, A["stakes"] - 0.05, 0.22)
    hook_block(cv, t, max(1 - out, back) if t < S1 else back, dy=-60 * out if t < S1 else 0.0)
    scene2(cv, t, win(t, S1, S2 + 0.1, 0.3, 0.3))
    scene3(cv, t, win(t, S2, S3 + 0.1, 0.3, 0.3))
    scene4(cv, t, win(t, S3, S4 + 0.1, 0.3, 0.3))
    scene5(cv, t, win(t, S4, END + 1, 0.3, 0))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.0, A["stakes"] + 0.4, A["m2000"] + 0.5, A["gps"] + 0.7,
                                                    A["throw"] + 0.3, A["bounces"] + 0.15, A["steals"] + 0.4,
                                                    A["etruck"] + 0.4, A["m67"] + 0.6, A["half"] + 0.5, A["jupiter"] + 0.5,
                                                    A["steal"] + 0.3, A["free"] + 0.3, T_BACK + 0.4, END - 1 / FPS]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 8, 480 * ((len(ims) + 7) // 8)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 8) * 270, (i // 8) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "big":
        for x in sys.argv[2:]:
            B.to_pil(frame(float(x))).save(os.path.join(HERE, f"big_{x}.png"))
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
                        os.path.join(HERE, "v060.silent.mp4")], check=True)
        print("v060.silent.mp4", NF, "frames")
