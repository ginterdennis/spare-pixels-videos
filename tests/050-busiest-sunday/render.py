"""050 "3 million people. One day." (NEWS, daily current-affairs explainer, made 30 Nov 2026 for Tue 1 Dec).

TSA screened 3,043,874 people at US airport checkpoints on Sunday, Nov 29, 2026 (the busiest day of 2026): about 35 a
second (running number). Three days earlier, on Thanksgiving, 1,394,436 (less than half). Why: people fly out Tue/Wed
to make Thursday dinner, few fly on the day, and everyone flies home over the weekend before work and school on
Monday; Sunday is the last chance. Week of bars: Tue 2.73M, Wed 2.82M, Thu 1.39M, Fri 2.37M, Sat 2.74M, Sun 3.04M.
Sigmoid Horizon Neon Eclipse look (kit/brand.py), MATH tag. Frame 0 shows a moving subject (a crowd streaming through
a security gate), not a text slide (046's text-slide opening lost 69% of viewers in the first second).
Seamless loop: the last frame is frame 0.

    python3 render.py stills            # contact sheet -> stills.jpg
    python3 render.py part 0 2          # frames, half 0 of 2 (run both halves in parallel)
    python3 render.py concat 2          # join halves -> v050.silent.mp4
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
RATE = 3043874 / 86400                    # people a second on Sunday, Nov 29 (TSA count / seconds in a day)
T_BACK = END - 0.8                        # the loop tail: the frame-0 composition fades back in

DAYS = [("TUE", 2727681), ("WED", 2818714), ("THU", 1394436), ("FRI", 2370651), ("SAT", 2739418), ("SUN", 3043874)]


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


def person(cv, x, y, s, rgb, a, bag=False):
    """A tiny traveller: head + rounded body (+ a roller bag)."""
    if a <= 0:
        return
    cv.drawCircle(x, y - 46 * s, 11 * s, paint(rgb, a))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 13 * s, y - 32 * s, 26 * s, 34 * s), 10 * s, 10 * s)
    cv.drawRRect(rr, paint(rgb, a))
    cv.drawLine(x - 6 * s, y, x - 7 * s, y + 18 * s, paint(rgb, a, stroke=6 * s))
    cv.drawLine(x + 6 * s, y, x + 7 * s, y + 18 * s, paint(rgb, a, stroke=6 * s))
    if bag:
        br = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 16 * s, y - 8 * s, 18 * s, 26 * s), 4 * s, 4 * s)
        cv.drawRRect(br, paint(rgb, 0.8 * a, stroke=3 * s))
        cv.drawLine(x + 25 * s, y - 8 * s, x + 25 * s, y - 22 * s, paint(rgb, 0.8 * a, stroke=3 * s))


# ---------------------------------------------------------------- the security gate with the crowd streaming through
GX, GY = 540, 1250                       # gate centre x, floor y
GW, GH = 250, 400


def gate_scene(cv, t, a=1.0):
    if a <= 0:
        return
    # floor line
    cv.drawLine(60, GY + 20, 1020, GY + 20, paint(B.DUSK, a, stroke=3))
    # the stream: two lanes of people, periodic over END (integer number of passes)
    L = 1300.0
    for lane, (yy, s, n_pass, n_ppl, bright) in reversed(list(enumerate(((GY - 4, 1.9, 4, 13, 1.0), (GY - 95, 1.2, 3, 11, 0.45))))):
        v = L * n_pass / END
        for i in range(n_ppl):
            x = ((i * L / n_ppl + v * t) % L) - 110
            dx = abs(x - GX)
            inside = max(0.0, 1 - dx / (GW * 0.45))
            rgb = tuple(int(B.HAZE[c] + (B.CYAN[c] - B.HAZE[c]) * inside) for c in range(3))
            fade = clamp01((x + 100) / 140) * clamp01((1180 - x) / 140)
            if lane == 0 and inside > 0.2:
                cv.drawCircle(x, yy - 30 * s, 34 * s, paint(B.CYAN, 0.25 * a * inside, blur=12))
            person(cv, x, yy, s, rgb, a * fade * bright, bag=(i % 3 == 0))
    # the walk-through gate (glowing outline)
    p = skia.Path()
    p.moveTo(GX - GW / 2, GY + 20); p.lineTo(GX - GW / 2, GY - GH); p.lineTo(GX + GW / 2, GY - GH); p.lineTo(GX + GW / 2, GY + 20)
    glow_stroke(cv, p, B.ULTRAVIOLET, 9, a=a, glow=1.0)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(GX - 60, GY - GH - 50, 120, 36), 10, 10)
    cv.drawRRect(rr, paint(B.NIGHT, a))
    blink = 0.5 + 0.5 * math.sin(2 * math.pi * t / (END / round(END / 0.6)))
    cv.drawCircle(GX - 30, GY - GH - 32, 8, paint(B.CYAN, a * (0.4 + 0.6 * blink)))
    cv.drawCircle(GX, GY - GH - 32, 8, paint(B.ULTRAVIOLET, a * 0.6))
    cv.drawCircle(GX + 30, GY - GH - 32, 8, paint(B.SUN_PINK, a * (1 - 0.6 * blink)))


def counter(cv, t, a=1.0):
    n = int(RATE * max(0.0, t))
    label(cv, "THROUGH U.S. AIRPORT SECURITY", 90, 360, B.HAZE, 26, a)
    label(cv, "WHILE YOU WATCH (SUNDAY'S PACE)", 90, 398, B.HAZE, 26, a)
    bump = 1.0 + 0.05 * max(0.0, 1 - ((t * RATE) % 1.0) / 0.3)
    scaled(cv, 90, 480, bump)
    text(cv, f"+{n:,} PEOPLE", 0, 0, "mono", 70, B.STAR, a)
    cv.restore()


def hook_block(cv, t, a=1.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.012 * math.sin(2 * math.pi * t / per)
    scaled(cv, 90, 660, s)
    text(cv, "3 MILLION PEOPLE.", 0, 0, "display", B.fit(["3 MILLION PEOPLE."], "display", 92, 880), B.STAR, a)
    gradient_text(cv, "ONE DAY.", 0, 150, "display_black", 140, a)
    cv.restore()


def stakes(cv, t, a):
    """2-3 s beat: 3,043,874 slams in; then 35 a second."""
    if a <= 0:
        return
    k = pop(t, A["stakes"], 0.4)
    scaled(cv, 540, 700, 0.6 + 0.4 * k)
    gradient_text(cv, "3,043,874", 0, 0, "mono", 136, a * clamp01(k * 2), align="c")
    cv.restore()
    label(cv, "SUNDAY, NOV 29", 540, 770, B.STAR, 32, a * clamp01(k * 2), align="c")
    ks = pop(t, A["n35"] - 0.05, 0.35)
    if ks > 0:
        aa = a * clamp01(ks * 2)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(300, 520, 480, 66), 33, 33)
        cv.drawRRect(rr, paint(B.NIGHT, aa))
        cv.drawRRect(rr, paint(B.CYAN, aa, stroke=3))
        text(cv, f"= 35 EVERY SECOND", 540, 565, "mono", 34, B.CYAN, aa, align="c")
    B.source_chip(cv, "TSA CHECKPOINT COUNT, SUN NOV 29, 2026", 1420, a * prog(t, A["stakes"] + 0.5, 0.4))


# ---------------------------------------------------------------- the week as bars
BX0, BX1, BY = 120, 960, 1250
BH = 560 / 3.2e6                         # px per person


def bar_x(i):
    w = (BX1 - BX0) / len(DAYS)
    return BX0 + w * i + w * 0.14, w * 0.72


def bars(cv, t, a):
    if a <= 0:
        return
    cv.drawLine(BX0 - 20, BY, BX1 + 20, BY, paint(B.DUSK, a, stroke=4))
    # which bars are on stage
    show = {}
    sun_k = pop(t, T["thu"] - 0.1, 0.45)
    thu_k = pop(t, A["thu"] - 0.05, 0.45)
    show["SUN"] = sun_k
    show["THU"] = thu_k
    show["TUE"] = pop(t, A["tue"] - 0.1, 0.4)
    show["WED"] = pop(t, A["wed"] - 0.1, 0.4)
    show["FRI"] = pop(t, A["monday"] + 0.1, 0.4)
    show["SAT"] = pop(t, A["home"] - 0.05, 0.4)
    out_lit = prog(t, A["tue"], 0.3) * (1 - prog(t, T["eat"], 0.3))
    thu_dim = prog(t, A["fewer"] - 0.1, 0.3)
    home_lit = prog(t, A["home"], 0.3)
    sun_hi = prog(t, A["lastw"] - 0.1, 0.35)
    for i, (d, n) in enumerate(DAYS):
        k = show.get(d, 0.0)
        if k <= 0:
            continue
        x, w = bar_x(i)
        h = n * BH * min(1.0, k)
        rr = skia.Rect.MakeXYWH(x, BY - h, w, h)
        rgb = B.ULTRAVIOLET
        if d in ("TUE", "WED"):
            rgb = tuple(int(B.ULTRAVIOLET[c] + (B.CYAN[c] - B.ULTRAVIOLET[c]) * out_lit) for c in range(3))
        if d in ("FRI", "SAT", "SUN"):
            rgb = tuple(int(B.ULTRAVIOLET[c] + (B.MAGENTA[c] - B.ULTRAVIOLET[c]) * home_lit) for c in range(3))
        al = a * (1 - 0.55 * thu_dim if d == "THU" else 1.0)
        cv.drawRect(rr, paint(rgb, 0.22 * al))
        p = skia.Path()
        p.addRect(rr)
        glow_stroke(cv, p, rgb, 4, a=al, glow=0.7, cap="butt")
        label(cv, d, x + w / 2, BY + 52, B.STAR if k > 0.5 else B.HAZE, 30, al * clamp01(k * 2), align="c")
        label(cv, f"{n / 1e6:.2f}M", x + w / 2, BY - h - 22, B.STAR, 26, al * clamp01(k * 2 - 1), align="c")
    # THU: less than half of SUN
    if thu_k > 0 and t < T["out"] + 0.3:
        aa = a * prog(t, A["half"] - 0.1, 0.3) * (1 - prog(t, T["out"], 0.3))
        x, w = bar_x(2)
        xs, ws = bar_x(5)
        yh = BY - DAYS[5][1] * BH / 2
        pd = paint(B.SUN_PINK, aa, stroke=3)
        pd.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
        cv.drawLine(x - 10, yh, xs + ws + 10, yh, pd)
        label(cv, "HALF OF SUNDAY", xs + ws, yh - 18, B.SUN_PINK, 24, aa, align="r")
    # outbound / table / home labels
    label(cv, "FLY OUT", bar_x(0)[0] + bar_x(1)[1] + 16, 650, B.CYAN, 30, a * out_lit, align="c")
    if out_lit > 0:
        xa, ya = bar_x(0)[0] + 10, 690
        glow_stroke(cv, B.path_of([(xa, ya), (bar_x(1)[0] + bar_x(1)[1] - 10, ya)]), B.CYAN, 4, a=a * out_lit, glow=0.6)
    label(cv, "AT THE TABLE", bar_x(2)[0] + bar_x(2)[1] / 2, 900, B.STAR, 26, a * prog(t, A["table"] - 0.1, 0.3) * (1 - prog(t, T["back"], 0.3)), align="c")
    km = pop(t, A["monday"] - 0.1, 0.4)
    if km > 0:
        scaled(cv, 540, 625, 0.6 + 0.4 * km)
        gradient_text(cv, "MONDAY: WORK + SCHOOL", 0, 0, "display_black", B.fit(["MONDAY: WORK + SCHOOL"], "display_black", 64, 840), a * clamp01(km * 2), align="c")
        cv.restore()
    label(cv, "FLY HOME", bar_x(3)[0] + bar_x(3)[1] / 2, 770, B.MAGENTA, 28, a * home_lit, align="c")
    if sun_hi > 0:
        xs, ws = bar_x(5)
        top = BY - DAYS[5][1] * BH
        B.eclipse_ring(cv, xs + ws / 2, top + 70, 58, a=a * sun_hi, w=5, dot=False)
        label(cv, "LAST", xs + ws / 2, top + 64, B.STAR, 22, a * sun_hi, align="c")
        label(cv, "CHANCE", xs + ws / 2, top + 90, B.STAR, 22, a * sun_hi, align="c")
    B.source_chip(cv, "TSA DAILY COUNTS, THANKSGIVING WEEK", 1420, a * prog(t, T["out"], 0.4))


# ---------------------------------------------------------------- frame
def frame(t):
    surf, cv = B.new_frame()
    B.ground(cv, t, loop=END)
    rise = 1.0 - 0.7 * prog(t, T["thu"] - 0.4, 0.6) + 0.7 * prog(t, T_BACK - 0.1, 0.7)
    B.horizon(cv, rise=clamp01(rise))
    B.topic_tag(cv, "MATH")
    B.watermark(cv)
    counter(cv, t)
    back = prog(t, T_BACK, 0.75)
    gate_a = max(win(t, -1, T["thu"] + 0.1, 0, 0.35), back)
    gate_scene(cv, t, gate_a)
    hook_a = max(win(t, -1, A["stakes"] + 0.05, 0, 0.2), back)
    hook_block(cv, t, hook_a)
    stakes(cv, t, win(t, A["stakes"], T["thu"] + 0.05, 0, 0.3) if t < T_BACK else 0)
    bars(cv, t, win(t, T["thu"] - 0.1, T_BACK + 0.3, 0.3, 0.45))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, A["stakes"] + 0.4, A["n35"] + 0.5, A["half"] + 0.5,
                                                    A["wed"] + 0.5, A["table"] + 0.3, A["home"] + 0.5, A["weekend"] + 0.5,
                                                    A["lastw"] + 0.5, A["same"] + 0.6, END - 0.02]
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
                        os.path.join(HERE, "v050.silent.mp4")], check=True)
        print("v050.silent.mp4", NF, "frames")
