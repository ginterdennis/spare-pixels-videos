"""046 "Is your Cyber Monday deal real?" (NEWS, daily current-affairs explainer, made 29 Nov 2026 for Mon 30 Nov).

Adobe expects Americans to spend $15.1 billion online on Cyber Monday (Nov 30, 2026), the first $15B day:
about $175,000 a second (running number). The trick: a TV "was $899", now $499 = "$400 off, 44%" -- but the
crossed-out price is a number the store picks. A tracker (deal.ai) checked 972 products at big US stores every day
for three weeks: on Black Friday, 2 in 3 prices were ones the same store already charged in early November.
Answer: a deal is only real if it beats the lowest price of the last few weeks (example chart: real discount $0).
Sigmoid Horizon Neon Eclipse look (kit/brand.py), BUSINESS tag. Seamless loop: the last frame is frame 0.

    python3 render.py stills            # contact sheet -> stills.jpg
    python3 render.py part 0 2          # frames, half 0 of 2 (run both halves in parallel)
    python3 render.py concat 2          # join halves -> v046.silent.mp4
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B
from brand import paint, text, label, gradient_text, glow_stroke, circle_path, prog, clamp01
from timing import T, A, END

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NF = int(round(END * FPS))
RATE = 15.1e9 / 86400                     # dollars a second (Adobe forecast for the day, our division)
T_BACK = END - 0.8                        # the loop tail: the frame-0 composition fades back in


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


def scaled(cv, x, y, s):
    cv.save()
    cv.translate(x, y)
    cv.scale(s, s)


def source(cv, s, y, a, x=90):
    if a <= 0:
        return
    w = B.measure(s.upper(), "mono", 24, 0.2) + 70
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 64), 14, 14)
    cv.drawRRect(rr, paint(B.NIGHT, a))
    cv.drawRRect(rr, paint(B.DUSK, a, stroke=2))
    label(cv, s, x + 35, y + 41, B.HAZE, 24, a)


# ---------------------------------------------------------------- pieces
def counter(cv, t, a=1.0):
    n = int(RATE * max(0.0, t))
    label(cv, "U.S. ONLINE SPEND WHILE YOU WATCH", 90, 360, B.HAZE, 27, a)
    bump = 1.0 + 0.05 * max(0.0, 1 - (t % 0.5) / 0.2)
    scaled(cv, 90, 440, bump)
    text(cv, f"+${n:,}", 0, 0, "mono", 76, B.STAR, a)
    cv.restore()


def price_tag(cv, x, y, s, a, rot=0.0, was="$899", now="$499", strike=1.0, now_k=1.0, lit=0.0):
    """A hanging price tag (local origin = the string hole). strike/now_k animate the cross-out and the new price."""
    if a <= 0:
        return
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(s, s)
    p = skia.Path()
    p.moveTo(0, 0); p.lineTo(70, -40); p.lineTo(330, -40); p.lineTo(330, 210); p.lineTo(70, 210); p.lineTo(0, 170); p.close()
    cv.drawPath(p, paint(B.NIGHT, 0.96 * a))
    glow_stroke(cv, p, B.CYAN if lit > 0.5 else B.ULTRAVIOLET, 5, a=a, glow=0.8)
    cv.drawCircle(40, 85, 13, paint(B.VOID, a))
    cv.drawCircle(40, 85, 13, paint(B.HAZE, a, stroke=3))
    text(cv, was, 200, 60, "mono", 60, B.HAZE if strike > 0 else B.STAR, a, align="c")
    if strike > 0:
        w = B.measure(was, "mono", 60)
        cv.drawLine(200 - w / 2 - 6, 40, 200 - w / 2 - 6 + (w + 12) * clamp01(strike), 40, paint(B.SUN_PINK, a, stroke=6))
    if now_k > 0:
        scaled(cv, 200, 170, 0.6 + 0.4 * now_k)
        text(cv, now, 0, 0, "mono", 92, B.STAR, a * clamp01(now_k * 2), align="c")
        cv.restore()
    cv.restore()


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per)
    scaled(cv, 90, 640, s)
    text(cv, "IS YOUR", 0, 0, "display", 104, B.STAR, a)
    gradient_text(cv, "CYBER MONDAY", 0, 150, "display_black", B.fit(["CYBER MONDAY"], "display_black", 132, 820), a)
    text(cv, "DEAL REAL?", 0, 290, "display", 104, B.STAR, a)
    cv.restore()
    # the tag swings under the hook (periodic over END, so the loop doesn't jump)
    sw = 0.09 * math.sin(2 * math.pi * t / (END / max(1, round(END / 1.8))))
    cv.save()
    cv.translate(560, 1010)
    cv.drawLine(0, -70, 0, 0, paint(B.HAZE, 0.8 * (a * (1 - prog(t, A["stakes"] - 0.12, 0.15)) if t < T_BACK else a), stroke=3))
    cv.restore()
    ta = a * (1 - prog(t, A["stakes"] - 0.12, 0.15)) if t < T_BACK else a
    price_tag(cv, 560, 1010, 0.9, ta, rot=math.degrees(sw) + 8)


def stakes(cv, t, a):
    """2-3 s beat: $15,100,000,000 slams in; then it moves up and becomes the 'one day' card."""
    if a <= 0:
        return
    k = pop(t, A["stakes"], 0.4)
    up = prog(t, T["spend"] + 0.1, 0.5)
    y = 1090 - 400 * up
    scaled(cv, 540, y, (0.6 + 0.4 * k) * (1 - 0.15 * up))
    gradient_text(cv, "$15,100,000,000", 0, 0, "mono", 98, a * clamp01(k * 2), align="c")
    cv.restore()
    kk = clamp01(k * 2)
    label(cv, "ONLINE, IN ONE DAY", 540, y + 70, B.STAR, 32, a * kk, align="c")
    ks = pop(t, A["s175"] - 0.05, 0.35)
    if ks > 0:
        scaled(cv, 540, 1010, 0.6 + 0.4 * ks)
        text(cv, "$175,000", 0, 0, "mono", 170, B.STAR, a * clamp01(ks * 2), align="c")
        cv.restore()
        label(cv, "EVERY SECOND", 540, 1080, B.CYAN, 34, a * prog(t, A["sec"] - 0.1, 0.25), align="c")
    source(cv, "ADOBE FORECAST, CYBER MONDAY 2026", 1250, a * prog(t, A["b15"] + 0.2, 0.4))


def tv_scene(cv, t, a):
    if a <= 0:
        return
    k = prog(t, T["tv"] - 0.1, 0.45)
    lift = prog(t, A["crossed"] - 0.1, 0.5)
    # the TV: neon outline, a screen with a slow shimmer, a stand
    x0, y0, w, h = 150, 560, 640, 380
    cv.save()
    cv.translate(0, 40 * (1 - k))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, w, h), 22, 22)
    cv.drawRRect(rr, paint(B.NIGHT, a * k))
    sh = B.gradient(x0, x0 + w, (B.MAGENTA, B.ULTRAVIOLET, B.CYAN))
    inner = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 22, y0 + 22, w - 44, h - 44), 10, 10)
    cv.drawRRect(inner, paint(B.MAGENTA, 0.16 * a * k, shader=sh))
    for i in range(5):
        yy = y0 + 60 + i * 62 + 18 * math.sin(2 * math.pi * (t / 2.0) + i)
        cv.drawLine(x0 + 40, yy, x0 + w - 40, yy, paint(B.STAR, 0.05 * a * k, stroke=2))
    rp = skia.Path()
    rp.addRRect(rr)
    glow_stroke(cv, rp, B.ULTRAVIOLET, 5, a=a * k, glow=0.8)
    stand = skia.Path()
    stand.moveTo(x0 + w / 2 - 70, y0 + h + 60); stand.lineTo(x0 + w / 2, y0 + h); stand.lineTo(x0 + w / 2 + 70, y0 + h + 60)
    glow_stroke(cv, stand, B.ULTRAVIOLET, 4, a=a * k, glow=0.6)
    cv.restore()
    # the tag hangs off the TV's corner
    kp = pop(t, A["p899"] - 0.1, 0.35)
    strike = prog(t, A["p499"] - 0.25, 0.25, ease=lambda x: x)
    nk = pop(t, A["p499"], 0.35)
    price_tag(cv, 640, 860, 0.85 * kp, a, rot=6, was="$899", now="$499", strike=strike if t > A["p499"] - 0.25 else 0,
              now_k=nk, lit=0)
    # -$400 and 44% OFF badges
    ab = a * (1 - lift)
    k4 = pop(t, A["d400"] - 0.05, 0.35)
    if k4 > 0 and ab > 0:
        scaled(cv, 300, 1150, 0.6 + 0.4 * k4)
        text(cv, "-$400", 0, 0, "mono", 110, B.STAR, ab * clamp01(k4 * 2), align="c")
        cv.restore()
    k44 = pop(t, A["d44"] - 0.05, 0.35)
    if k44 > 0 and ab > 0:
        scaled(cv, 760, 1150, 0.6 + 0.4 * k44)
        gradient_text(cv, "44% OFF", 0, 0, "display_black", 84, ab * clamp01(k44 * 2), align="c")
        cv.restore()
    # the store picks the crossed-out number: it lifts out of the tag, a sun-pink marker ring around it
    if lift > 0:
        lx, ly = 540, 1200 - 50 * lift
        al = a * lift
        B.eclipse_ring(cv, lx, ly - 24, 120, a=al * 0.9, w=5, dot=True)
        text(cv, "$899", lx, ly, "mono", 76, B.STAR, al, align="c")
        cv.drawLine(lx - 85, ly - 22, lx + 85, ly - 22, paint(B.SUN_PINK, al, stroke=6))
        label(cv, "THE STORE PICKS THIS NUMBER", 540, 1340, B.SUN_PINK, 28,
              a * prog(t, A["store"] - 0.15, 0.3), align="c")


def tracker(cv, t, a):
    if a <= 0:
        return
    cols, rows = 36, 27                     # 972 dots, one per product
    x0, y0, dx, dy = 112, 620, 24, 22
    sweep_t = A["daily"] - 0.2
    span = max(0.6, T["already"] - 0.4 - sweep_t)
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        at = T["tracker"] + 0.1 + 0.9 * i / (cols * rows)
        k = prog(t, at, 0.15, ease=lambda x: x)
        if k <= 0:
            continue
        x, y = x0 + c * dx, y0 + r * dy
        lit = 0.0
        if t > sweep_t:
            ph = ((t - sweep_t) / span * 3 - c / cols) % 1.0      # three daily sweeps (three weeks)
            lit = max(0.0, 1 - ph / 0.18)
        cv.drawCircle(x, y, 5.5, paint(B.ULTRAVIOLET, a * k * 0.55))
        if lit > 0:
            cv.drawCircle(x, y, 8, paint(B.CYAN, 0.5 * a * lit, blur=5))
            cv.drawCircle(x, y, 5.5, paint(B.CYAN, a * lit))
    kn = pop(t, A["n972"] - 0.05, 0.35)
    if kn > 0:
        scaled(cv, 540, 1290, 0.6 + 0.4 * kn)
        gradient_text(cv, "972", 0, 0, "mono", 150, a * clamp01(kn * 2), align="c")
        cv.restore()
        label(cv, "PRODUCTS, BIG U.S. STORES", 540, 1350, B.STAR, 30, a * clamp01(kn * 2), align="c")
    label(cv, "CHECKED EVERY DAY, 3 WEEKS", 540, 580, B.CYAN, 28, a * prog(t, A["daily"] - 0.1, 0.3), align="c")


def already(cv, t, a):
    if a <= 0:
        return
    xs = (230, 540, 850)
    for j, x in enumerate(xs):
        k = pop(t, T["already"] + 0.1 + 0.12 * j, 0.35)
        lit = prog(t, A["two"] + 0.15 * j, 0.25) if j < 2 else 0.0
        price_tag(cv, x - 120, 700, 0.62 * k, a, rot=4 * (j - 1), was="$549" if j < 2 else "$529",
                  now="$499" if j < 2 else "$459", strike=1.0, now_k=1.0, lit=lit)
        if lit > 0:
            label(cv, "SAME PRICE", x, 900, B.CYAN, 24, a * lit, align="c")
            label(cv, "EARLY NOV", x, 934, B.CYAN, 24, a * lit, align="c")
    k2 = pop(t, A["two"] - 0.05, 0.4)
    if k2 > 0:
        scaled(cv, 540, 1150, 0.6 + 0.4 * k2)
        text(cv, "2 IN 3", 0, 0, "display_black", 170, B.STAR, a * clamp01(k2 * 2), align="c")
        cv.restore()
        label(cv, "BLACK FRIDAY PRICES THE STORE", 540, 1225, B.HAZE, 28, a * prog(t, A["early"] - 0.3, 0.3), align="c")
        label(cv, "ALREADY CHARGED IN EARLY NOVEMBER", 540, 1265, B.HAZE, 28, a * prog(t, A["early"] - 0.3, 0.3), align="c")
    source(cv, "DEAL.AI: 845 OF 1,283 PRICES", 1330, a * prog(t, A["two"] + 0.4, 0.4))


# price-history chart (example): Nov 1 .. Nov 30
CX0, CX1, CY0, CY1 = 140, 950, 590, 1040      # y: $400 at CY1, $950 at CY0 (axis labelled)


def hist_price(d):
    if d < 10:
        return 499
    if d < 18:
        return 549
    if d < 26:
        return 529
    return 499


def chart(cv, t, a):
    if a <= 0:
        return
    X = lambda d: CX0 + (CX1 - CX0) * (d - 1) / 29
    Y = lambda v: CY1 - (CY1 - CY0) * (v - 400) / 550
    label(cv, "EXAMPLE: ONE TV, NOVEMBER", CX0, CY0 - 40, B.HAZE, 26, a)
    cv.drawLine(CX0, CY1, CX1, CY1, paint(B.DUSK, a, stroke=4))
    for d, s in ((1, "NOV 1"), (27, "BLACK FRI")):
        label(cv, s, X(d), CY1 + 46, B.HAZE, 22, a, align="c")
    # the "was" line, high above everything
    pw = paint(B.SUN_PINK, 0.85 * a, stroke=3)
    pw.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
    cv.drawLine(CX0, Y(899), CX1, Y(899), pw)
    label(cv, "'WAS' $899", CX1, Y(899) - 20, B.SUN_PINK, 26, a, align="r")
    # the real price path, drawn day by day up to Cyber Monday
    u = prog(t, T["real"] - 0.1, max(0.6, A["lowest"] - T["real"] + 0.2), ease=lambda x: x)
    dmax = 1 + 29 * u
    pts = []
    for d in np.linspace(1, dmax, 240):
        pts.append((X(d), Y(hist_price(int(d)))))
    if len(pts) > 1:
        glow_stroke(cv, B.path_of(pts), B.CYAN, 6, a=a)
        cv.drawCircle(pts[-1][0], pts[-1][1], 12, paint(B.STAR, a))
    # the lowest recent price
    kl = prog(t, A["lowest"] - 0.1, 0.4)
    if kl > 0:
        pl = paint(B.CYAN, a * kl, stroke=3)
        pl.setPathEffect(skia.DashPathEffect.Make([10, 10], 0))
        cv.drawLine(CX0, Y(499), CX0 + (CX1 - CX0) * kl, Y(499), pl)
        label(cv, "LOWEST RECENT: $499", CX0, Y(499) + 46, B.CYAN, 26, a * kl)
    # the answer
    kz = pop(t, A["weeks"] - 0.1, 0.45)
    if kz > 0:
        label(cv, "REAL DISCOUNT", 540, 1165, B.STAR, 32, a * clamp01(kz * 2), align="c")
        scaled(cv, 540, 1305, 0.6 + 0.4 * kz)
        gradient_text(cv, "$0", 0, 0, "display_black", 150, a * clamp01(kz * 2), align="c")
        cv.restore()


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    rise = 1.0 - 0.65 * prog(t, T["tv"] - 0.5, 0.6) + 0.65 * prog(t, T_BACK - 0.1, 0.7)
    B.horizon(cv, rise=clamp01(rise))
    B.topic_tag(cv, "BUSINESS")
    B.watermark(cv)
    counter(cv, t)
    hook_a = max(win(t, -1, T["spend"] + 0.25, 0, 0.3), prog(t, T_BACK, 0.75))
    hook_block(cv, t, hook_a)
    stakes(cv, t, win(t, A["stakes"], T["tv"] + 0.05, 0, 0.3) if t < T_BACK else 0)
    tv_scene(cv, t, win(t, T["tv"] - 0.1, T["tracker"] + 0.05, 0.25, 0.3))
    tracker(cv, t, win(t, T["tracker"], T["already"] + 0.05, 0.25, 0.3))
    already(cv, t, win(t, T["already"], T["real"] + 0.05, 0.25, 0.3))
    chart(cv, t, win(t, T["real"] - 0.05, T_BACK + 0.3, 0.3, 0.45))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, A["stakes"] + 0.4, A["s175"] + 0.5, A["p499"] + 0.5,
                                                    A["d44"] + 0.5, A["store"] + 0.5, A["n972"] + 0.6, A["early"] + 0.5,
                                                    A["lowest"] + 0.5, A["weeks"] + 0.6, END - 0.02]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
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
                        os.path.join(HERE, "v046.silent.mp4")], check=True)
        print("v046.silent.mp4", NF, "frames")
