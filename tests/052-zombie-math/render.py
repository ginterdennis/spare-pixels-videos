"""052 "One zombie. Times Square. Noon." (TREND slot, made 30 Nov 2026 for Tue 1 Dec).

Trend: the animated, narrated, second-person "outbreak survival story" (newengen, week of 27 Nov 2026: "Zombie Outbreak
Survival Stories", stick figures, numbered parts, cliffhangers). Our version turns it into doubling maths: one bite at
noon, every zombie bites one new person an hour, so the count doubles: 1,024 at 10 PM, a million by breakfast, and after
29 hours (5 PM the next day) 2^29 = 536,870,912 > 341.8 million Americans (Census, July 1 2025). Why: each hour adds
as many as all the hours before it combined.
Variable tested: STYLE = whiteboard marker + stick figures (first non-neon, non-paper style), FORMAT = trend story.
Seamless loop: the last frame is frame 0; the line boil (hand-drawn wobble, 8 fps) is periodic.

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

BOARD = (247, 245, 239)
INK = (32, 32, 40)
RED = (214, 48, 49)
GREEN = (38, 150, 72)
BLUE = (37, 99, 235)
GREY = (160, 160, 170)
MARKER = skia.Typeface.MakeFromFile(os.path.join("/home/claude/kit/fonts", "PermanentMarker.ttf"))
INTER = skia.Typeface.MakeFromFile(os.path.join("/home/claude/kit/fonts", "Inter-Black.ttf"))


def clamp01(x):
    return max(0.0, min(1.0, x))


def prog(t, t0, d):
    u = clamp01((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
    return u * u * (3 - 2 * u)


def pop(t, t0, d=0.35):
    u = clamp01((t - t0) / d)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2 if u > 0 else 0.0


def win(t, t0, t1, fi=0.25, fo=0.25):
    if t < t0 or t >= t1:
        return 0.0
    return clamp01(min((t - t0) / fi if fi else 1, (t1 - t) / fo if fo else 1))


def P(rgb, a=1.0, stroke=None, cap=True):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(255 * clamp01(a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


BOIL = 0


def boil_seed(t):
    return int(math.floor(t * 8)) % 3


def wob(pts, amp=2.2, seed=0):
    r = random.Random(seed * 7919 + BOIL * 104729)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def line(cv, pts, rgb=INK, w=7, a=1.0, seed=0, amp=2.2, close=False):
    pts = wob(pts, amp, seed)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    cv.drawPath(p, P(rgb, a, stroke=w))


def circ(cv, x, y, r, rgb=INK, w=7, a=1.0, seed=0, fill=None):
    n = 22
    pts = [(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    pts = wob(pts, 1.6, seed)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    if fill is not None:
        cv.drawPath(p, P(fill, a))
    cv.drawPath(p, P(rgb, a, stroke=w))


def text(cv, s, x, y, size, rgb=INK, a=1.0, align="c", face=None, rot=0.0):
    f = skia.Font(face or MARKER, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.translate(-x, -y)
    cv.drawString(s, x0, y, f, P(rgb, a))
    cv.restore()
    return w


def stick(cv, x, y, s=1.0, rgb=INK, zombie=False, walk=0.0, a=1.0, seed=0, w=6):
    """Stick figure standing on (x, y). Zombies hold their arms straight forward."""
    if a <= 0:
        return
    hy = y - 150 * s
    circ(cv, x, hy, 20 * s, rgb, w, a, seed, fill=BOARD)
    neck, hip = (x, hy + 20 * s), (x, y - 62 * s)
    line(cv, [neck, hip], rgb, w, a, seed + 1)
    sw = math.sin(walk) * 0.45
    for side, ph in ((1, sw), (-1, -sw)):
        line(cv, [hip, (x + side * 10 * s + 55 * s * math.sin(ph), y)], rgb, w, a, seed + 2 + side)
    sh = (x, hy + 38 * s)
    if zombie:
        for dy in (-4, 6):
            line(cv, [sh, (x + 58 * s, sh[1] + dy * s)], rgb, w, a, seed + 5 + dy)
        cv.drawCircle(x + 8 * s, hy - 4 * s, 3.5 * s, P(rgb, a))
    else:
        for side in (1, -1):
            line(cv, [sh, (x + side * 34 * s, sh[1] + 52 * s)], rgb, w, a, seed + 8 + side)
        cv.drawCircle(x + 7 * s, hy - 4 * s, 3.5 * s, P(rgb, a))


def lerpc(c1, c2, k):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


# ---------------------------------------------------------------- clock + counter (HUD)
def clock(cv, t, label, a=1.0):
    x, y, r = 900, 470, 62
    circ(cv, x, y, r, INK, 6, a, 31, fill=BOARD)
    hrs = {"12:00 PM": 0, "1:00 PM": 1, "4:00 PM": 4, "10:00 PM": 10, "8:00 AM": 20, "3:00 PM": 27, "5:00 PM": 29}.get(label, 0)
    ang = (hrs % 12) / 12 * 2 * math.pi - math.pi / 2
    line(cv, [(x, y), (x + 34 * math.cos(ang), y + 34 * math.sin(ang))], INK, 7, a, 32)
    line(cv, [(x, y), (x, y - 48)], INK, 4, a, 33)
    text(cv, label, x, y + r + 44, 36, RED, a)


def counter(cv, n, a=1.0, bump=0.0):
    text(cv, "ZOMBIES", 90, 300, 40, INK, a, align="l")
    s = f"{n:,}"
    size = 104 if len(s) <= 7 else 84
    text(cv, s, 90, 300 + size + 4 + 10 * bump, size * (1 + 0.08 * bump), GREEN, a, align="l")


def zombies_at(t):
    if t < A["bite"]:
        return 1
    if t < T["rule"]:
        return 2
    if t < T["ten"]:
        k = clamp01((t - A["every"]) / max(0.3, A["doubles"] + 0.3 - A["every"]))
        return 2 ** (1 + int(k * 4))          # 2 > 4 > 8 > 16 > 32
    if t < T["million"]:
        return 1024
    if t < T["five"]:
        return 1048576
    if t < A["more"]:
        k = clamp01((t - A["p5"] + 0.2) / max(0.3, A["more"] - A["p5"]))
        return [134217728, 268435456][min(1, int(k * 2))]
    return 536870912


def clock_label(t):
    if t < T["rule"]:
        return "12:00 PM"
    if t < T["ten"]:
        return f"{max(1, zombies_at(t).bit_length() - 1)}:00 PM"
    if t < T["million"]:
        return "10:00 PM"
    if t < T["five"]:
        return "8:00 AM"
    if t < A["more"]:
        return "3:00 PM" if zombies_at(t) < 268435456 else "4:00 PM"
    return "5:00 PM"


# ---------------------------------------------------------------- scene A: Times Square at noon, one bite
def street_base(cv, t, seed=0):
    # buildings with blank billboards (no brands)
    for i, (x, w, h, col) in enumerate(((60, 230, 520, RED), (310, 200, 590, BLUE), (530, 220, 470, GREEN), (770, 250, 560, RED))):
        top = 1150 - h
        line(cv, [(x, 1150), (x, top), (x + w, top), (x + w, 1150)], INK, 6, 1, seed + 40 + i)
        bx, by = x + 22, top + 50
        line(cv, [(bx, by), (bx + w - 44, by), (bx + w - 44, by + 120), (bx, by + 120)], col, 6, 1, seed + 50 + i, close=True)
        for k in range(3):
            yy = by + 30 + k * 32
            line(cv, [(bx + 20, yy), (bx + w - 64 - 30 * ((k + i) % 2), yy)], col, 4, 0.7, seed + 60 + i * 3 + k)
        for r_ in range(3):
            for c_ in range(2):
                wx, wy = x + 40 + c_ * (w - 110), top + 230 + r_ * 130
                if wy < 1080:
                    line(cv, [(wx, wy), (wx + 50, wy), (wx + 50, wy + 60), (wx, wy + 60)], INK, 4, 0.8, seed + 70 + i * 6 + r_ * 2 + c_, close=True)
    line(cv, [(0, 1150), (1080, 1150)], INK, 8, 1, seed + 90)
    line(cv, [(0, 1215), (1080, 1215)], GREY, 5, 1, seed + 91)


def scene_a(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    street_base(cv, t)
    # the zombie walks in from the right, bites at A["bite"], the person turns green
    zx = 760 - 200 * prog(t, -0.2, A["bite"] + 0.1)
    turn = prog(t, A["bite"], 0.5)
    stick(cv, zx, 1150, 1.5, GREEN, zombie=False, walk=0, a=0)  # (spacer)
    stick(cv, zx, 1150, 1.5, GREEN, zombie=True, walk=t * 6, seed=3)
    stick(cv, 420, 1150, 1.5, lerpc(INK, GREEN, turn), zombie=turn > 0.5, walk=t * 6 * turn, seed=9)
    if A["bite"] - 0.05 < t < A["bite"] + 0.6:
        k = prog(t, A["bite"] - 0.05, 0.6)
        text(cv, "CHOMP", 560, 860 - 40 * k, 70, RED, 1 - k * 0.6, rot=-8)
    cv.restore()


def hook_text(cv, t, a=1.0):
    if a <= 0:
        return
    per = END / max(1, round(END / 2.4))
    s = 1.0 + 0.015 * math.sin(2 * math.pi * t / per)
    cv.save()
    cv.translate(540, 1330)
    cv.scale(s, s)
    text(cv, "ONE ZOMBIE.", 0, 0, 96, INK, a)
    text(cv, "TIMES SQUARE. NOON.", 0, 110, 84, RED, a)
    cv.restore()


def stakes(cv, t, a=1.0):
    if a <= 0:
        return
    k = pop(t, A["stakes"], 0.35)
    if k <= 0:
        return
    cv.save()
    cv.translate(520, 740)
    cv.rotate(-3)
    cv.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-410, -110, 820, 220), 26, 26)
    cv.drawRRect(rr, P(BOARD, a))
    line(cv, [(-410, -110), (410, -110), (410, 110), (-410, 110)], RED, 9, a, 77, close=True)
    text(cv, "HOW LONG UNTIL", 0, -18, 74, INK, a)
    text(cv, "ALL OF AMERICA?", 0, 72, 74, RED, a)
    cv.restore()


# ---------------------------------------------------------------- scene B: the doubling tree
def scene_b(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    rows = [1, 2, 4, 8, 16]
    span = max(0.3, A["doubles"] + 0.3 - A["every"])
    for i, n in enumerate(rows):
        k = prog(t, A["every"] + span * i / 5 - 0.3, 0.35)
        if k <= 0:
            continue
        y = 720 + i * 150
        s = [1.0, 0.85, 0.7, 0.55, 0.42][i]
        gap = 860 / n
        for j in range(n):
            x = 110 + gap * (j + 0.5)
            stick(cv, x, y + 40, s, GREEN, zombie=True, walk=t * 5 + j, a=k, seed=100 + i * 20 + j % 20, w=5)
            if i > 0:
                px = 110 + (860 / (n // 2)) * (j // 2 + 0.5)
                line(cv, [(px, y - 150 + 50), (x, y - 150 * s + 10)], GREY, 3, k * 0.8, 300 + i * 20 + j % 20)
        text(cv, f"{i}:00 PM" if i else "NOON", 90, y - 60, 30, RED, k, align="l")
    text(cv, "x2 EVERY HOUR", 540, 1470, 70, RED, prog(t, A["doubles"] - 0.2, 0.3))
    cv.restore()


# ---------------------------------------------------------------- scene C: 10 PM, 1,024 on one street
def scene_c(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    street_base(cv, t, seed=5)
    k = prog(t, T["ten"] + 0.1, max(0.5, A["n1024"] + 0.6 - T["ten"]))
    shown = int(1024 * k)
    r = random.Random(52)
    for i in range(1024):
        if i >= shown:
            break
        x = 40 + (i % 64) * 15.6 + r.uniform(-3, 3)
        y = 1172 + (i // 64) * 18 + r.uniform(-2, 2)
        cv.drawCircle(x, y - 8, 5.2, P(GREEN, 1))
        cv.drawLine(x, y - 3, x, y + 9, P(GREEN, 1, stroke=3))
    # night: a dark wash over the sky and a moon
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 1150), P(INK, 0.06))
    circ(cv, 700, 470, 40, INK, 5, 1, 401, fill=BOARD)
    text(cv, "ON ONE STREET", 500, 560, 64, RED, prog(t, A["street"] - 0.2, 0.3))
    cv.restore()


# ---------------------------------------------------------------- scene D: breakfast, a million (city from above)
def scene_d(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    k = prog(t, T["million"] + 0.1, max(0.6, A["mil"] + 0.4 - T["million"]))
    cx, cy = 540, 1000
    for gy in range(8):
        for gx in range(7):
            x, y = 95 + gx * 130, 620 + gy * 110
            d = math.hypot(x + 50 - cx, y + 40 - cy) / 620
            fill = clamp01((k - d) * 4)
            if fill > 0:
                cv.drawRect(skia.Rect.MakeXYWH(x + 4, y + 4, 92, 72), P(GREEN, 0.75 * fill))
            line(cv, [(x, y), (x + 100, y), (x + 100, y + 80), (x, y + 80)], INK, 4, 1, 500 + gy * 7 + gx, close=True)
    # the sun comes up
    sk = prog(t, T["million"], 1.0)
    circ(cv, 600, 470 - 40 * sk, 40, RED, 5, 1, 520)
    cv.restore()


# ---------------------------------------------------------------- scene E: 29 hours vs 341.8 million Americans
def scene_e(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    px = 620 / 341.8e6
    y0 = 700
    text(cv, "PEOPLE IN AMERICA", 90, y0 - 30, 44, BLUE, 1, align="l")
    line(cv, [(90, y0), (90 + 341.8e6 * px, y0), (90 + 341.8e6 * px, y0 + 110), (90, y0 + 110)], BLUE, 7, 1, 600, close=True)
    text(cv, "341.8 MILLION", 90 + 20, y0 + 78, 50, BLUE, 1, align="l")
    n = zombies_at(t)
    grow = prog(t, T["five"] - 0.1, 0.4)
    wz = min(960, n * px) * grow
    y1 = 960
    text(cv, "ZOMBIES", 90, y1 - 30, 44, GREEN, 1, align="l")
    if wz > 4:
        cv.drawRect(skia.Rect.MakeXYWH(90, y1, wz, 110), P(GREEN, 0.3))
        line(cv, [(90, y1), (90 + wz, y1), (90 + wz, y1 + 110), (90, y1 + 110)], GREEN, 7, 1, 610, close=True)
    text(cv, f"{n / 1e6:,.0f} MILLION", 110, y1 + 78, 50, GREEN, grow, align="l")
    kk = pop(t, A["more"] - 0.1, 0.4)
    if kk > 0:
        cv.save()
        cv.translate(540, 1300)
        cv.rotate(-4)
        cv.scale(0.6 + 0.4 * kk, 0.6 + 0.4 * kk)
        text(cv, "29 HOURS.", 0, 0, 150, RED, clamp01(kk * 2))
        cv.restore()
    cv.restore()


# ---------------------------------------------------------------- scene F: why (each hour = everything before)
def scene_f(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(BOARD, a))
    # bar of 64 units: segments 1,1,2,4,8,16,32 (each new one = all before it)
    seg = [1, 1, 2, 4, 8, 16, 32]
    u = 860 / 64
    x = 110
    y = 900
    k_all = prog(t, T["why"] + 0.1, max(0.5, A["adds"] - T["why"]))
    for i, s in enumerate(seg):
        ks = prog(k_all * 7, i, 1.0)
        if ks <= 0:
            break
        w = s * u * ks
        last = i == len(seg) - 1
        col = RED if last else GREEN
        cv.drawRect(skia.Rect.MakeXYWH(x, y, w, 140), P(col, 0.25))
        line(cv, [(x, y), (x + w, y), (x + w, y + 140), (x, y + 140)], col, 5, 1, 700 + i, close=True)
        x += s * u
    kb = prog(t, A["adds"] + 0.2, 0.4)
    if kb > 0:
        mid = 110 + 32 * u
        line(cv, [(110, y - 40), (110, y - 70), (mid - 6, y - 70), (mid - 6, y - 40)], GREEN, 5, kb, 720)
        text(cv, "ALL HOURS BEFORE", (110 + mid) / 2, y - 95, 40, GREEN, kb)
        line(cv, [(mid + 6, y + 180), (mid + 6, y + 210), (970, y + 210), (970, y + 180)], RED, 5, kb, 721)
        text(cv, "THE NEXT HOUR", (mid + 970) / 2, y + 270, 40, RED, kb)
    kc = pop(t, A["combined"] - 0.2, 0.4)
    if kc > 0:
        text(cv, "SAME SIZE.", 540, 1420, 110, INK, clamp01(kc * 2), rot=-3)
    text(cv, "DOUBLING", 520, 660, 100, INK, prog(t, A["dbl"] - 0.1, 0.3))
    cv.restore()


# ---------------------------------------------------------------- frame
def frame(t):
    global BOIL
    BOIL = boil_seed(t)
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*BOARD))
    back = prog(t, T_BACK, 0.75)
    a_a = max(win(t, -1, T["rule"] + 0.1, 0, 0.25), back)
    scene_a(cv, t if t < T_BACK else t - END, a_a)
    scene_b(cv, t, win(t, T["rule"], T["ten"] + 0.1))
    scene_c(cv, t, win(t, T["ten"], T["million"] + 0.1))
    scene_d(cv, t, win(t, T["million"], T["five"] + 0.1))
    scene_e(cv, t, win(t, T["five"], T["why"] + 0.1))
    scene_f(cv, t, win(t, T["why"], T_BACK + 0.25, 0.25, 0.5))
    hook_text(cv, t if t < T_BACK else t - END, max(win(t, -1, A["stakes"] + 0.05, 0, 0.2), back))
    stakes(cv, t, win(t, A["stakes"], T["rule"] + 0.1, 0, 0.25) if t < T_BACK else 0)
    # HUD on every frame
    tt = t if t < T_BACK + 0.4 else t - END
    n = zombies_at(max(0.0, tt))
    bumps = [A["bite"], T["rule"], T["ten"], T["million"], T["five"], A["more"]]
    bump = max([0.0] + [max(0.0, 1 - abs(t - b) / 0.2) for b in bumps])
    counter(cv, n, 1.0, bump)
    clock(cv, t, clock_label(max(0.0, tt)))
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
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.4, A["stakes"] + 0.3, A["every"] + 1.5, A["doubles"] + 0.4,
                                                    A["n1024"] + 0.8, A["mil"] + 0.2, A["h29"] + 0.4, A["more"] + 0.5,
                                                    A["adds"] + 0.6, A["combined"] + 0.3, END - 0.02]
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
                        os.path.join(HERE, "v052.silent.mp4")], check=True)
        print("v052.silent.mp4", NF, "frames")
