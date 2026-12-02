"""057 "2 of 3 satellites: one company." (NEWS, daily current-affairs explainer, made 2 Dec 2026 for Thu 3 Dec).

Starlink has about 11,000 working satellites, about 65% of all working spacecraft (Jonathan McDowell's catalog via
Space.com, Dec 1, 2026; AeroCorner: 11,148 of 17,099 on Oct 26). Why so many? The old way: one geostationary satellite
22,000 miles up sees about a third of Earth, but the signal's round trip makes calls lag (Ookla Q1 2025 medians: GEO
683-684 ms; Starlink 45 ms). Starlink flies ~60x lower (~340 miles), so the lag almost disappears, but each one sees only
a small circle and races past at ~17,000 mph, so keeping one above everyone all the time takes thousands.
TECH tag, Neon Eclipse (kit/brand.py). Frame 0 = a moving subject (a swarm orbiting Earth). Seamless loop.

    python3 render.py stills | part k n | concat n
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END, S1, S2, S3, T_BACK

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
MPS = 17000 / 3600                       # miles a second at ~17,000 mph
R = np.random.default_rng(57)
DOTS = [(R.uniform(0, 2 * math.pi), R.uniform(0.1, 1.45), R.uniform(1.12, 1.42), int(R.integers(1, 3)), i % 3 != 2)
        for i in range(108)]              # phase, inclination, radius (x Earth), revolutions per loop, is Starlink (2 of 3)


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


def mix(a, b, k):
    return tuple(int(a[c] + (b[c] - a[c]) * k) for c in range(3))


def earth(cv, cx, cy, r, a=1.0, spin=0.0):
    """The planet: dark disc, faint meridians, an eclipse-gradient rim."""
    if a <= 0:
        return
    cv.drawCircle(cx, cy, r, paint(B.PLANET, a))
    cv.save()
    cv.clipPath(circle_path(cx, cy, r), doAntiAlias=True)
    for k in range(6):
        ph = (k / 6 + spin) % 1.0
        x = cx + r * math.cos(math.pi * ph)
        w = abs(r * math.cos(math.pi * ph) - r * math.cos(math.pi * ph)) + 2 * r * abs(math.sin(math.pi * ph)) * 0.02
        rr = skia.Rect.MakeLTRB(cx - abs(x - cx), cy - r, cx + abs(x - cx), cy + r)
        cv.drawOval(rr, paint(B.DUSK, 0.8 * a, stroke=2))
    for k in (-2, -1, 0, 1, 2):
        yy = cy + k * r * 0.38
        hw = math.sqrt(max(0.0, r * r - (yy - cy) ** 2))
        cv.drawLine(cx - hw, yy, cx + hw, yy, paint(B.DUSK, 0.8 * a, stroke=2))
    cv.restore()
    sh = B.gradient(cx - r, cx + r)
    glow_stroke(cv, circle_path(cx, cy, r), B.CYAN, 4, a=a, shader=sh, glow=0.9)


def swarm(cv, t, cx, cy, r, a=1.0, recolor=0.0, front=True):
    """Satellites on tilted orbits; periodic over END. Starlink dots turn cyan with `recolor`."""
    if a <= 0:
        return
    for ph, inc, rad, rev, sl in DOTS:
        for tr in (3, 2, 1, 0):                      # short trail behind each satellite
            th = ph + 2 * math.pi * rev * (t - tr * 0.05) / END
            x = cx + r * rad * math.cos(th)
            z = math.sin(th)
            y = cy + r * rad * z * math.sin(inc) * 0.85 - r * rad * math.cos(th) * 0.12 * math.cos(inc)
            is_front = z > 0
            if is_front != front:
                continue
            if not is_front and math.hypot(x - cx, y - cy) < r:
                continue
            rgb = mix(B.HAZE, B.CYAN, recolor) if sl else B.HAZE
            al = a * (1.0 if is_front else 0.45) * (1.0 if sl or recolor < 0.5 else 0.6) * (1.0 - 0.25 * tr)
            if tr == 0 and sl and recolor > 0:
                cv.drawCircle(x, y, 12, paint(B.CYAN, 0.35 * al * recolor, blur=6))
            cv.drawCircle(x, y, (7.5 if is_front else 5.5) * (1 - 0.18 * tr), paint(rgb, al))


# ---------------------------------------------------------------- scene 1: the swarm (frame 0) and 2 of 3
E1 = (540, 1150, 215)


def scene1(cv, t, a):
    if a <= 0:
        return
    cx, cy, r = E1
    rec = prog(t, A["stakes"] - 0.05, 0.35) if t < T_BACK - 1 else 0.0
    swarm(cv, t, cx, cy, r, a, rec, front=False)
    earth(cv, cx, cy, r, a, spin=t / END)
    swarm(cv, t, cx, cy, r, a, rec, front=True)
    ks = prog(t, A["stakes"], 0.3) if t < T_BACK - 1 else 0.0
    label(cv, "2 IN 3 WORKING SATELLITES", 540, 1460, B.STAR, 30, a * ks, align="c")
    k = pop(t, A["sl"] - 0.05, 0.4) if t < T_BACK - 1 else 0.0
    if k > 0:
        aa = a * clamp01(k * 2)
        B.pill(cv, "STARLINK", 540, 820, B.CYAN, 34, aa, align="c")
    k2 = pop(t, A["n11"] - 0.05, 0.4) if t < T_BACK - 1 else 0.0
    if k2 > 0:
        scaled(cv, 540, 760, 0.6 + 0.4 * k2)
        gradient_text(cv, "11,000", 0, 0, "mono", 150, a * clamp01(k2 * 2), align="c")
        cv.restore()


def counter(cv, t, a=1.0):
    n = MPS * max(0.0, t)
    label(cv, "ONE STARLINK, WHILE YOU WATCH", 90, 360, B.HAZE, 26, a)
    text(cv, f"+{n:,.0f} MILES", 90, 448, "mono", 66, B.STAR, a)


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per)
    scaled(cv, 90, 640, s)
    text(cv, "2 OF 3 SATELLITES:", 0, 0, "display", B.fit(["2 OF 3 SATELLITES:"], "display", 84, 880), B.STAR, a)
    gradient_text(cv, "ONE COMPANY.", 0, 140, "display_black", B.fit(["ONE COMPANY."], "display_black", 128, 880), a)
    cv.restore()


# ---------------------------------------------------------------- scene 2: the old way, one satellite 22,000 miles up
E2 = (540, 1300, 105)
GEO_R = 6.6                               # geostationary orbit radius in Earth radii (22,236 mi + 3,959 mi) / 3,959 mi


def sat_icon(cv, x, y, s, rgb, a):
    cv.drawRect(skia.Rect.MakeXYWH(x - 12 * s, y - 12 * s, 24 * s, 24 * s), paint(rgb, a))
    for d in (-1, 1):
        rr = skia.Rect.MakeXYWH(x + d * 16 * s - (34 * s if d < 0 else 0), y - 8 * s, 34 * s, 16 * s)
        cv.drawRect(rr, paint(rgb, 0.25 * a))
        cv.drawRect(rr, paint(rgb, a, stroke=2.5 * s))
    cv.drawCircle(x, y, 26 * s, paint(rgb, 0.25 * a, blur=10))


def scene2(cv, t, a):
    if a <= 0:
        return
    cx, cy, r = E2
    sy = cy - r * GEO_R
    earth(cv, cx, cy, r, a, spin=t / END)
    # coverage cone: tangents from the satellite to the planet
    d = cy - sy
    ang = math.asin(r / d)
    kc = prog(t, A["third"] - 0.15, 0.4)
    if kc > 0:
        p = skia.Path()
        tx = math.cos(ang) * r * math.cos(ang)
        p.moveTo(cx, sy)
        p.lineTo(cx - r * math.cos(ang), cy - r * math.sin(ang))
        p.lineTo(cx + r * math.cos(ang), cy - r * math.sin(ang))
        p.close()
        cv.drawPath(p, paint(B.ULTRAVIOLET, 0.16 * a * kc))
        glow_stroke(cv, B.path_of([(cx, sy), (cx - r * math.cos(ang), cy - r * math.sin(ang))]), B.ULTRAVIOLET, 2.5, a=a * kc, glow=0.5)
        glow_stroke(cv, B.path_of([(cx, sy), (cx + r * math.cos(ang), cy - r * math.sin(ang))]), B.ULTRAVIOLET, 2.5, a=a * kc, glow=0.5)
        label(cv, "SEES ABOUT", 90, cy - 20, B.STAR, 28, a * kc)
        label(cv, "1/3 OF EARTH", 90, cy + 20, B.STAR, 28, a * kc)
    # the satellite drops in on "old way", then the height line
    ks = pop(t, A["old"] - 0.1, 0.45)
    yy = sy - 300 * (1 - ks)
    sat_icon(cv, cx, yy, 1.6, B.SUN_PINK, a * clamp01(ks * 2))
    kh = prog(t, A["m22"] - 0.1, 0.4)
    if kh > 0:
        pd = paint(B.HAZE, a * kh, stroke=3)
        pd.setPathEffect(skia.DashPathEffect.Make([12, 10], 0))
        cv.drawLine(cx + 150, sy, cx + 150, cy - r, pd)
        label(cv, "22,000", cx + 175, (sy + cy) / 2 - 10, B.STAR, 34, a * kh)
        label(cv, "MILES UP", cx + 175, (sy + cy) / 2 + 30, B.HAZE, 26, a * kh)
    # the lag: a signal pulse up and back down, a slow timer
    kl = prog(t, A["lags"] - 0.2, 0.3)
    if kl > 0:
        u = ((t - A["lags"] + 0.2) / 1.4) % 1.0
        up = u < 0.5
        f = u * 2 if up else (1 - u) * 2
        py = (cy - r) + (sy - (cy - r)) * f
        cv.drawCircle(cx - 40, py, 12, paint(B.SUN_PINK, a * kl))
        cv.drawCircle(cx - 40, py, 26, paint(B.SUN_PINK, 0.35 * a * kl, blur=10))
        kt = pop(t, A["half"] - 0.1, 0.4)
        if kt > 0:
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(250, 490, 580, 80), 40, 40)
            cv.drawRRect(rr, paint(B.NIGHT, a * kt))
            cv.drawRRect(rr, paint(B.SUN_PINK, a * kt, stroke=3))
            text(cv, "LAG: 0.68 SECONDS", 540, 545, "mono", 40, B.SUN_PINK, a * clamp01(kt * 2), align="c")
    B.source_chip(cv, "OOKLA MEDIAN LATENCY, Q1 2025", 1420, a * prog(t, A["half"], 0.4))


# ---------------------------------------------------------------- scene 3: 60 times lower, small circles, 17,000 mph
ARC_TOP = 1240                           # top of the planet's edge in scene 3
ARC_R = 2200


def arc_y(x):
    return ARC_TOP + (ARC_R - math.sqrt(max(0.0, ARC_R ** 2 - (x - 540) ** 2)))


def scene3(cv, t, a):
    if a <= 0:
        return
    t0 = S2
    # the planet edge (brand horizon arc, drawn as a big circle edge)
    p = skia.Path()
    p.addCircle(540, ARC_TOP + ARC_R, ARC_R)
    cv.drawPath(p, paint(B.PLANET, a))
    glow_stroke(cv, p, B.CYAN, 5, a=a, shader=B.gradient(0, 1080), glow=1.0)
    # YOU: a dish on the ground
    yx = 540
    yy = arc_y(yx)
    cv.drawCircle(yx, yy - 10, 14, paint(B.STAR, a))
    label(cv, "YOU", yx, yy + 60, B.STAR, 28, a, align="c")
    # satellites: a row streaming left to right, speed rises on "races"
    hs = 150                              # orbit height on screen (340 mi, exaggerated)
    sp0, sp1 = 110.0, 420.0
    ramp = prog(t, A["races"] - 0.2, 0.6)
    # position = integral of speed (continuous)
    tt = t - t0
    tr = A["races"] - 0.2 - t0
    if tt < tr:
        dist = sp0 * tt
    else:
        q = tt - tr
        dist = sp0 * tr + sp0 * q + (sp1 - sp0) * max(0.0, q - 0.3)
    gap = 300.0
    kd = prog(t, A["lower"] - 0.2, 0.5)
    kcirc = prog(t, A["circle"] - 0.2, 0.4)
    nearest = None
    for j in range(-1, 6):
        x = -150 + ((dist + j * gap) % (gap * 5))
        y = arc_y(x) - hs - 180 * (1 - kd)
        # coverage circle on the ground
        if kcirc > 0:
            cw = 120
            rr = skia.Rect.MakeLTRB(x - cw, arc_y(x) - 18, x + cw, arc_y(x) + 18)
            cv.drawOval(rr, paint(B.CYAN, 0.18 * a * kcirc))
            cv.drawOval(rr, paint(B.CYAN, 0.6 * a * kcirc, stroke=2))
            pc = skia.Path()
            pc.moveTo(x, y); pc.lineTo(x - cw, arc_y(x)); pc.lineTo(x + cw, arc_y(x)); pc.close()
            cv.drawPath(pc, paint(B.CYAN, 0.07 * a * kcirc))
        if ramp > 0.05:
            for s_ in range(1, 6):
                cv.drawCircle(x - s_ * 22 * ramp, y, 6 - s_, paint(B.CYAN, 0.25 * a * ramp))
        sat_icon(cv, x, y, 0.9, B.CYAN, a)
        if nearest is None or abs(x - yx) < abs(nearest[0] - yx):
            nearest = (x, y)
    # the link: YOU to the nearest satellite (hands over as they pass)
    if nearest and abs(nearest[0] - yx) < 220:
        pl = paint(B.STAR, 0.8 * a, stroke=3)
        pl.setPathEffect(skia.DashPathEffect.Make([10, 8], -(t * 120) % 18))
        cv.drawLine(yx, yy - 20, nearest[0], nearest[1] + 18, pl)
    # height label
    if kd > 0:
        label(cv, "~340 MILES UP", 90, ARC_TOP - hs - 120, B.HAZE, 28, a * kd)
        label(cv, "60X LOWER", 90, ARC_TOP - hs - 80, B.STAR, 34, a * kd)
    kl = pop(t, A["lag2"] - 0.1, 0.4) * (1 - prog(t, T["catch"] - 0.1, 0.3))
    if kl > 0:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(250, 760, 580, 80), 40, 40)
        cv.drawRRect(rr, paint(B.NIGHT, a * kl))
        cv.drawRRect(rr, paint(B.CYAN, a * kl, stroke=3))
        text(cv, "LAG: 0.045 SECONDS", 540, 815, "mono", 40, B.CYAN, a * clamp01(kl * 2), align="c")
    km = pop(t, A["mph"] - 0.1, 0.4)
    if km > 0:
        scaled(cv, 540, 800, 0.6 + 0.4 * km)
        gradient_text(cv, "17,000 MPH", 0, 0, "display_black", B.fit(["17,000 MPH"], "display_black", 120, 860), a * clamp01(km * 2), align="c")
        cv.restore()
    B.source_chip(cv, "OOKLA MEDIAN LATENCY, Q1 2025", 1420, a * prog(t, A["lag2"], 0.4) * (1 - prog(t, T["catch"], 0.3)))


# ---------------------------------------------------------------- scene 4: thousands
def scene4(cv, t, a):
    if a <= 0:
        return
    cx, cy, r = 540, 1130, 250
    n = int(2400 * prog(t, A["thousands"] - 0.6, 0.8))
    rng = np.random.default_rng(4)
    pts = rng.normal(size=(2400, 3))
    pts /= np.linalg.norm(pts, axis=1)[:, None]
    rot = 2 * math.pi * (t - S3) / 12.0
    earth(cv, cx, cy, r, a, spin=t / END)
    for i in range(n):
        x0, y0, z0 = pts[i]
        x = x0 * math.cos(rot) + z0 * math.sin(rot)
        z = -x0 * math.sin(rot) + z0 * math.cos(rot)
        if z < -0.1 and math.hypot(x, y0) < 0.97:
            continue
        rr = r * 1.1
        cv.drawCircle(cx + x * rr, cy + y0 * rr, 2.6, paint(B.CYAN, a * (0.95 if z > 0 else 0.4)))
    kt = pop(t, A["thousands"] - 0.1, 0.4)
    if kt > 0:
        scaled(cv, 540, 780, 0.6 + 0.4 * kt)
        gradient_text(cv, "THOUSANDS.", 0, 0, "display_black", B.fit(["THOUSANDS."], "display_black", 130, 860), a * clamp01(kt * 2), align="c")
        cv.restore()
    label(cv, "ONE ABOVE YOU, ALL THE TIME", 540, 1450, B.STAR, 28, a * prog(t, A["above"], 0.4), align="c")


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    B.topic_tag(cv, "TECH")
    B.watermark(cv)
    counter(cv, t)
    back = prog(t, T_BACK, 0.75)
    a1 = max(win(t, -1, S1 + 0.1, 0, 0.3), back)
    scene1(cv, t, a1)
    hook_block(cv, t, max(win(t, -1, A["stakes"] + 0.05, 0, 0.2), back))
    scene2(cv, t, win(t, S1, S2 + 0.1, 0.3, 0.3))
    scene3(cv, t, win(t, S2, S3 + 0.1, 0.3, 0.3))
    scene4(cv, t, win(t, S3, T_BACK + 0.3, 0.3, 0.45))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, A["stakes"] + 0.4, A["n11"] + 0.5, A["m22"] + 0.4, A["third"] + 0.5,
                                                    A["half"] + 0.6, A["lower"] + 0.5, A["lag2"] + 0.6, A["circle"] + 0.5,
                                                    A["mph"] + 0.5, A["thousands"] + 0.5, T_BACK + 0.4, END - 0.02]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 7, 480 * ((len(ims) + 6) // 7)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 7) * 270, (i // 7) * 480))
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
                        os.path.join(HERE, "v057.silent.mp4")], check=True)
        print("v057.silent.mp4", NF, "frames")
