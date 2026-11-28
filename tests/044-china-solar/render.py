"""044 "More solar panels than people." (NEWS, daily current-affairs explainer, made 28 Nov 2026).

China's energy agency (NEA, 25 Nov 2026) counted 1.33 TW of solar at the end of October. Even at 700 W a panel
that's 1.9 billion panels for 1.4 billion people. Yet in 2025 solar made ~1/9 of China's electricity: a panel's
watts are its noon, full-sun output; over a year it delivers ~1/8 of that. So 1.33 TW ~ 170 big power stations
running day and night. Running number: panels added while you watch (2026 pace, ~5 million a week = ~8.3 a second).
Sigmoid Horizon Neon Eclipse look (kit/brand.py). Seamless loop: the last frame is frame 0.

    python3 render.py stills            # contact sheet -> stills.jpg
    python3 render.py part 0 2          # frames, half 0 of 2 (run both halves in parallel)
    python3 render.py concat 2          # join halves -> v044.silent.mp4
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, col, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END, DUR

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
RATE = 5_000_000 / (7 * 86400)          # panels a second at "about 5 million a week"
PANEL_FILL = (22, 18, 52)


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
    """0..1 with a little overshoot (back-out)."""
    u = clamp01((t - t0) / d)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2 if u > 0 else 0.0


# ---------------------------------------------------------------- pieces
def panel_field(cv, t, a=1.0):
    """Rows of solar panels on the planet, in perspective, drifting towards the viewer (periodic over END)."""
    if a <= 0:
        return
    hy, vx = 1405.0, 540.0
    period = END / max(1, round(END / 3.0))
    ph = (t % period) / period
    cv.save()
    cv.clipPath(circle_path(540, 1390 + 1500, 1500), True)
    for r in range(12, -1, -1):
        z = (r + 1 - ph) / 12.0                       # 1 far .. 0 near
        if z <= 0.02 or z >= 1.0:
            continue
        y0 = hy + 520 * (1 - z) ** 2.2 + 6
        y1 = hy + 520 * max(0.0, 1 - min(1, z + 0.055)) ** 2.2 + 6
        if y0 < y1:
            y0, y1 = y1, y0
        h = y0 - y1
        if h < 2:
            continue
        sc = 0.18 + 1.9 * (1 - z) ** 2.2
        pw, gap = 150 * sc, 26 * sc
        n = int(1080 / (pw + gap)) + 4
        fade = clamp01((1 - z) * 2.4) * a
        for i in range(-n // 2 - 1, n // 2 + 2):
            xc = vx + i * (pw + gap)
            topw = pw * (1 - 0.18 * (h / max(h, 1)))
            p = skia.Path()
            p.moveTo(xc - topw / 2, y1); p.lineTo(xc + topw / 2, y1); p.lineTo(xc + pw / 2, y0); p.lineTo(xc - pw / 2, y0); p.close()
            cv.drawPath(p, paint(PANEL_FILL, 0.95 * fade))
            cv.drawPath(p, paint(B.ULTRAVIOLET, 0.55 * fade, stroke=max(1.0, 2.2 * sc)))
            gl = 0.5 + 0.5 * math.sin(2 * math.pi * (t / period) + i * 0.7 + r * 0.9)
            if gl > 0.92:
                cv.drawPath(p, paint(B.CYAN, 0.35 * fade * (gl - 0.92) / 0.08, blur=6 * sc))
    cv.restore()


def counter(cv, t, a=1.0):
    n = int(RATE * max(0.0, t))
    label(cv, "PANELS ADDED WHILE YOU WATCH", 90, 360, B.HAZE, 27, a)
    bump = 1.0 + 0.06 * max(0.0, 1 - ((t * RATE) % 1) / 0.25)
    cv.save()
    cv.translate(90, 440)
    cv.scale(bump, bump)
    text(cv, f"+{n:,}", 0, 0, "mono", 76, B.STAR, a)
    cv.restore()


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per)
    cv.save()
    cv.translate(90, 600)
    cv.scale(s, s)
    text(cv, "MORE", 0, 0, "display", 104, B.STAR, a)
    gradient_text(cv, "SOLAR PANELS", 0, 150, "display_black", B.fit(["SOLAR PANELS"], "display_black", 132, 820), a)
    text(cv, "THAN PEOPLE.", 0, 290, "display", B.fit(["THAN PEOPLE."], "display", 104, 820), B.STAR, a)
    cv.restore()


def bars(cv, t, a, y=1000):
    if a <= 0:
        return
    k1 = pop(t, A["stakes"], 0.45)
    k2 = pop(t, A["stakes"] + 0.18, 0.45)
    hi1 = 1.0 + 0.5 * max(0.0, 1 - abs(t - A["bn19"] - 0.15) / 0.3)
    hi2 = 1.0 + 0.5 * max(0.0, 1 - abs(t - A["bn14"] - 0.15) / 0.3)
    for j, (name, val, frac, k, hi) in enumerate([("SOLAR PANELS", "1.9 BILLION+", 1.0, k1, hi1), ("PEOPLE", "1.4 BILLION", 1.4 / 1.9, k2, hi2)]):
        yy = y + j * 120
        aa = a * clamp01(k * 1.5)
        label(cv, name, 90, yy, B.HAZE if j else B.STAR, 30, aa)
        text(cv, val, 990, yy, "mono", 34 if hi < 1.1 else 34 * min(hi, 1.25), B.STAR, aa, align="r")
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(90, yy + 24, 900, 34), 17, 17)
        cv.drawRRect(rr, paint(B.DUSK, aa))
        fw = max(34, 900 * frac * clamp01(k))
        rf = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(90, yy + 24, fw, 34), 17, 17)
        if j == 0:
            cv.drawRRect(rf, paint(B.MAGENTA, aa, shader=B.gradient(90, 990, (B.SUN_PINK, B.ULTRAVIOLET, B.CYAN))))
        else:
            cv.drawRRect(rf, paint(B.HAZE, 0.85 * aa))


def source(cv, s, y, a):
    if a <= 0:
        return
    w = B.measure(s.upper(), "mono", 24, 0.2) + 70
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(90, y, w, 64), 14, 14)
    cv.drawRRect(rr, paint(B.NIGHT, a))
    cv.drawRRect(rr, paint(B.DUSK, a, stroke=2))
    label(cv, s, 125, y + 41, B.HAZE, 24, a)


def big_tw(cv, t, a):
    if a <= 0:
        return
    k = pop(t, A["tw"] - 0.05, 0.4)
    y = 760 - 120 * prog(t, A["w700"] - 0.4, 0.5)
    cv.save()
    cv.translate(540, y)
    s = 0.6 + 0.4 * k
    cv.scale(s, s)
    gradient_text(cv, "1.33 TW", 0, 0, "mono", 210, a * clamp01(k * 2), align="c")
    cv.restore()
    text(cv, "= 1,330,000,000,000 WATTS", 540, y + 86, "mono", 36, B.HAZE, a * clamp01(k * 2), align="c", tracking=0.04)
    k7 = pop(t, A["w700"], 0.35)
    if k7 > 0:
        # one panel with its label
        cx, cy = 540, y + 200
        cv.save()
        cv.translate(cx, cy)
        cv.scale(0.7 + 0.3 * k7, 0.7 + 0.3 * k7)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-230, -52, 170, 104), 8, 8)
        cv.drawRRect(rr, paint(PANEL_FILL, a * k7))
        for gx in range(1, 4):
            cv.drawLine(-230 + gx * 42.5, -52, -230 + gx * 42.5, 52, paint(B.ULTRAVIOLET, 0.7 * a * k7, stroke=2))
        cv.drawLine(-230, 0, -60, 0, paint(B.ULTRAVIOLET, 0.7 * a * k7, stroke=2))
        cv.drawRRect(rr, paint(B.CYAN, a * k7, stroke=3))
        text(cv, "÷ 700 W", -20, 22, "mono", 64, B.STAR, a * k7)
        cv.restore()


def ninth(cv, t, a):
    if a <= 0:
        return
    label(cv, "CHINA'S ELECTRICITY, 2025", 540, 600, B.HAZE, 30, a, align="c")
    x0, w, g, y0, h = 105, 86, 10, 650, 170
    for i in range(9):
        k = pop(t, T["ninth"] + 0.05 * i, 0.3)
        x = x0 + i * (w + g)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y0 + (1 - k) * 60, w, h), 12, 12)
        lit = i == 0 and t >= A["ninth"]
        if lit:
            cv.drawRRect(rr, paint(B.MAGENTA, a * 0.5, blur=18, shader=B.gradient(x, x + w)))
            cv.drawRRect(rr, paint(B.MAGENTA, a, shader=B.gradient(x, x + w)))
        else:
            cv.drawRRect(rr, paint(B.DUSK, a * clamp01(k * 2)))
            cv.drawRRect(rr, paint(B.ULTRAVIOLET, 0.35 * a * clamp01(k * 2), stroke=2))
    ks = pop(t, A["ninth"], 0.4)
    if ks > 0:
        label(cv, "SOLAR", x0 + w / 2, y0 + h + 48, B.CYAN, 26, a * ks, align="c")
        cv.save()
        cv.translate(540, 1080)
        cv.scale(0.7 + 0.3 * ks, 0.7 + 0.3 * ks)
        text(cv, "1 IN 9", 0, 0, "display_black", 190, B.STAR, a * clamp01(ks * 2), align="c")
        cv.restore()
    source(cv, "NBS 2025 COMMUNIQUE: 1,173 OF 10,575 TWH", 1180, a * prog(t, T["ninth"] + 0.6, 0.4))


# the day chart (scenes noon / night / eighth)
CX0, CX1, CY0, CY1 = 130, 950, 720, 1130          # plot box: x = 0..24 h, y = 0..label


def day_curve(h, peak=1.0, width=6.2):
    """Panel output (0..1 of label) at hour h on a clear day."""
    u = (h - 12) / width
    return peak * max(0.0, math.cos(min(abs(u), 1) * math.pi / 2)) ** 1.6 if abs(u) < 1 else 0.0


def chart(cv, t, a):
    if a <= 0:
        return
    def X(hh):
        return CX0 + (CX1 - CX0) * hh / 24
    def Y(v):
        return CY1 - (CY1 - CY0) * v
    # axis + label line
    cv.drawLine(CX0, CY1, CX1, CY1, paint(B.DUSK, a, stroke=4))
    p = paint(B.SUN_PINK, 0.8 * a, stroke=3)
    p.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
    cv.drawLine(CX0, CY0, CX1, CY0, p)
    label(cv, "LABEL: 700 W", CX0, CY0 - 22, B.SUN_PINK, 26, a)
    for hh, s in ((0, "0:00"), (12, "NOON"), (24, "24:00")):
        label(cv, s, X(hh), CY1 + 48, B.HAZE, 24, a, align="c")
    # night shading
    kn = prog(t, A["nightw"] - 0.1, 0.4)
    for h0, h1 in ((0, 5.8), (18.2, 24)):
        cv.drawRect(skia.Rect.MakeLTRB(X(h0), CY0, X(h1), CY1), paint(B.NIGHT, 0.9 * a * kn))
    if kn > 0:
        label(cv, "NIGHT: 0 W", X(2.9), CY1 - 30, B.HAZE, 22, a * kn, align="c")
        label(cv, "0 W", X(21.1), CY1 - 30, B.HAZE, 22, a * kn, align="c")
    # the sun travels along its arc (enters on "noon")
    su = prog(t, T["noon"] - 0.2, A["noon"] - T["noon"] + 0.45, ease=lambda x: x)
    hour = 5.8 + 6.2 * su if t < A["nightw"] else 12 + 6.2 * prog(t, A["nightw"] - 0.6, 0.7, ease=lambda x: x)
    draw_to = hour
    sy = Y(day_curve(hour) * 1.0) - 60
    sun_a = a * (1 - prog(t, A["year"] - 0.2, 0.3))
    if su > 0 and sun_a > 0:
        cv.drawCircle(X(hour), sy, 48, paint(B.MAGENTA, 0.18 * sun_a, blur=24))
        glow_stroke(cv, circle_path(X(hour), sy, 40), B.SUN_PINK, 6, a=sun_a)
    # clear-day output curve, drawn up to the sun
    pts = [(X(hh), Y(day_curve(hh))) for hh in np.linspace(0, max(0.01, draw_to), 120)]
    if su > 0:
        clouds = prog(t, A["clouds"] - 0.1, 0.4)
        winter = prog(t, A["winter"] - 0.1, 0.4)
        path = B.path_of(pts)
        glow_stroke(cv, path, B.CYAN, 6, a=a * (1 - 0.6 * clouds))
        if clouds > 0:
            cp = [(X(hh), Y(day_curve(hh) * (1 - 0.55 * math.exp(-((hh - 13.5) / 1.3) ** 2) - 0.3 * math.exp(-((hh - 9.5) / 1.0) ** 2)))) for hh in np.linspace(0, 24, 160)]
            glow_stroke(cv, B.path_of(cp), B.ULTRAVIOLET, 5, a=a * clouds * (1 - winter * 0.5))
            # a cloud
            cxx = X(9.5 + 4 * prog(t, A["clouds"], 1.4, ease=lambda x: x))
            for dx, dy, r in ((-40, 8, 34), (0, -10, 44), (44, 6, 32)):
                cv.drawCircle(cxx + dx, CY0 + 60 + dy, r, paint(B.HAZE, 0.55 * a * clouds * (1 - prog(t, A["year"] - 0.2, 0.3))))
        if winter > 0:
            wp = [(X(hh), Y(day_curve(hh, 0.55, 4.3))) for hh in np.linspace(0, 24, 120)]
            glow_stroke(cv, B.path_of(wp), B.SUN_PINK, 4, a=a * winter, core=False)
            label(cv, "WINTER", X(12), Y(0.55) - 22, B.SUN_PINK, 24, a * winter * (1 - prog(t, A["year"], 0.3)), align="c")
    # over a year: the average, an eighth of the label
    ky = prog(t, A["year"] - 0.1, 0.6)
    if ky > 0:
        ya = Y(1 / 8)
        cv.drawRect(skia.Rect.MakeLTRB(CX0, ya, CX0 + (CX1 - CX0) * ky, CY1), paint(B.CYAN, 0.28 * a))
        cv.drawLine(CX0, ya, CX0 + (CX1 - CX0) * ky, ya, paint(B.CYAN, a, stroke=5))
        label(cv, "YEAR AVERAGE", CX0, ya - 18, B.CYAN, 24, a * ky)
    ke = pop(t, A["eighthw"], 0.4)
    if ke > 0:
        cv.save()
        cv.translate(600, 600)
        cv.scale(0.7 + 0.3 * ke, 0.7 + 0.3 * ke)
        gradient_text(cv, "1/8", 0, 0, "mono", 130, a * clamp01(ke * 2), align="c")
        cv.restore()
        B.eclipse_ring(cv, 600, 556, 92, a=a * clamp01(ke * 2) * 0.9, w=5, dot=False)


def plants(cv, t, a):
    if a <= 0:
        return
    cols, rows = 17, 10
    x0, y0, dx, dy = 118, 600, 50, 44
    for i in range(170):
        r, c = divmod(i, cols)
        at = T["plants"] + 0.15 + 1.4 * i / 170
        k = prog(t, at, 0.25)
        x, y = x0 + c * dx, y0 + r * dy
        pulse = 0.75 + 0.25 * math.sin(2 * math.pi * (t - at) / 1.6 + i)
        if k > 0:
            cv.drawCircle(x, y, 13, paint(B.CYAN, 0.35 * a * k * pulse, blur=8))
            cv.drawRect(skia.Rect.MakeXYWH(x - 9, y - 9, 18, 18), paint(B.CYAN, a * k))
        else:
            cv.drawRect(skia.Rect.MakeXYWH(x - 9, y - 9, 18, 18), paint(B.DUSK, a))
    k = pop(t, A["p170"], 0.4)
    if k > 0:
        cv.save()
        cv.translate(540, 1170)
        cv.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
        gradient_text(cv, "170", 0, 0, "mono", 200, a * clamp01(k * 2), align="c")
        cv.restore()
        label(cv, "BIG POWER STATIONS, DAY + NIGHT", 540, 1250, B.HAZE, 28, a * prog(t, A["daynight"] - 0.2, 0.3), align="c")


def week(cv, t, a):
    if a <= 0:
        return
    k = pop(t, A["million"] - 0.05, 0.4)
    cv.save()
    cv.translate(540, 820)
    cv.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
    gradient_text(cv, "+5,000,000", 0, 0, "mono", 150, a * clamp01(k * 2), align="c")
    cv.restore()
    label(cv, "NEW PANELS EVERY WEEK (2026 PACE)", 540, 900, B.HAZE, 28, a * prog(t, A["everyweek"] - 0.2, 0.3), align="c")


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    t_back = END - 0.75                         # the loop tail: frame-0 composition fades back in
    # sun: up in the opening and the loop tail, sets for the day chart
    rise = 1.0 - prog(t, T["noon"] - 0.6, 0.6) + prog(t, T["plants"] - 0.2, 0.8)
    B.horizon(cv, rise=clamp01(rise))
    field_a = 1.0 - 0.75 * prog(t, T["ninth"] - 0.3, 0.4) + 0.75 * prog(t, T["week"] - 0.2, 0.5)
    panel_field(cv, t, clamp01(field_a))
    B.topic_tag(cv, "ENERGY")
    B.watermark(cv)
    counter(cv, t)
    hook_a = max(win(t, -1, T["count"] + 0.25, 0, 0.3), prog(t, t_back, 0.7))
    hook_block(cv, t, hook_a)
    bars(cv, t, win(t, A["stakes"], T["ninth"] + 0.1, 0, 0.3) if t < t_back else 0)
    big_tw(cv, t, win(t, T["count"], T["ninth"] + 0.1, 0.01, 0.3))
    source(cv, "NEA DATA, END OF OCTOBER 2026", 1250, win(t, A["tw"] + 0.3, T["ninth"] + 0.1, 0.3, 0.3))
    ninth(cv, t, win(t, T["ninth"] - 0.05, T["noon"] + 0.05, 0.25, 0.3))
    chart(cv, t, win(t, T["noon"], T["plants"] + 0.05, 0.3, 0.3))
    plants(cv, t, win(t, T["plants"], T["week"] + 0.05, 0.3, 0.3))
    week(cv, t, win(t, T["week"], t_back + 0.25, 0.3, 0.4))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, A["stakes"] + 0.5, A["tw"] + 0.5, A["bn14"] + 0.4, A["ninth"] + 0.6,
                                                    A["noon"] + 0.3, A["winter"] + 0.5, A["eighthw"] + 0.5, A["p170"] + 0.6, A["everyweek"], END - 0.02]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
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
                        os.path.join(HERE, "v044.silent.mp4")], check=True)
        print("v044.silent.mp4", NF, "frames")
    elif cmd == "frame0":
        B.to_pil(frame(float(sys.argv[2]) if len(sys.argv) > 2 else 0)).save(os.path.join(HERE, "f0.png"))
