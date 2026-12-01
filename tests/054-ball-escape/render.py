"""054 "Will the ball escape?" (TREND slot #2, made 1 Dec 2026 for Wed 2 Dec 12:55).

Trend: the "Will the ball escape?" ball-bouncing simulation (Know Your Meme: viral on Shorts since Nov 2023, single
videos at 38-67 million views; still a staple of faceless satisfying-physics feeds in 2026). Our version: one ball,
20 nested rings that rotate, each with one gap; every bounce plays the next note of an original melody, every ring the
ball gets through shatters. One question (will it escape?), a running number (rings left + a stopwatch), the answer at
the end (15.8 s), then the rings rebuild into frame 0 (seamless loop).
Variables tested: FORMAT = satisfying physics simulation (no voice, music on every bounce), STYLE = flat rainbow on
black (no glow), LENGTH = 18.4 s.

    python3 sim.py 5 && python3 render.py stills | part 0 2 | part 1 2 | concat 2
"""
import sys, os, math, json, subprocess, colorsys, random
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
import brand as B

HERE = os.path.dirname(os.path.abspath(__file__))
PL = json.load(open(os.path.join(HERE, "plan.json")))
FPS = PL["FPS"]
END = PL["END"]
NF = int(round(END * FPS))
W, H = 1080, 1920
CX, CY = PL["CX"], PL["CY"]
RADII = PL["RADII"]
NR = len(RADII)
RW = PL["RING_W"]
BR = PL["BALL_R"]
GAP = PL["GAP"]
OMS = PL["oms"]
PHS = PL["phases"]
EV = PL["events"]
POS = {int(k): v for k, v in PL["pos"].items()}
BREAK = {e["ring"]: e["t"] for e in EV if e["kind"] == "break"}
BOUNCES = [e for e in EV if e["kind"] == "bounce"]
T_ESC = BREAK[NR - 1]
T_BACK = END - 0.85            # rebuild into frame 0

BG = (10, 10, 15)
WHITE = (246, 246, 250)
GREY = (150, 152, 168)
YELLOW = (255, 214, 0)
F_BLACK = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/Inter-Black.ttf")
F_BOLD = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/Inter-Bold.ttf")
F_MONO = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/JBMono-Bold.ttf")


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def ring_rgb(i):
    h = (0.98 - 0.80 * i / (NR - 1)) % 1.0        # pink/red inside > orange > yellow > green > cyan > blue outside
    r, g, b = colorsys.hsv_to_rgb(h, 0.72, 1.0)
    return (int(r * 255), int(g * 255), int(b * 255))


def P(rgb, a=1.0, stroke=None):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(c) for c in rgb], int(255 * clamp01(a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


def text(cv, s, x, y, size, rgb=WHITE, a=1.0, face=None, align="c"):
    f = skia.Font(face or F_BLACK, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else (x - w if align == "r" else x)
    cv.drawString(s, x0, y, f, P(rgb, a))
    return w


def mix(c1, c2, k):
    return tuple(c1[j] + (c2[j] - c1[j]) * clamp01(k) for j in range(3))


# ---------------------------------------------------------------- pieces
def ring_angle(i, t):
    return PHS[i] + OMS[i] * t


def draw_ring(cv, i, t, a=1.0, scale=1.0, flash=0.0, active=False):
    R = RADII[i] * scale
    th = ring_angle(i, t)
    start = math.degrees(th + GAP / 2)
    sweep = math.degrees(2 * math.pi - GAP)
    path = skia.Path()
    path.addArc(skia.Rect(CX - R, CY - R, CX + R, CY + R), start, sweep)
    col = mix(ring_rgb(i), WHITE, flash)
    w = RW * (1.25 if active else 1.0)
    cv.drawPath(path, P(col, a, stroke=w))


def ball_xy(f):
    return POS[max(min(f, NF), -FPS)]


def frag_state(i, k, dt):
    """Fragment k of ring i, dt seconds after the break: (x0, y0, x1, y1, alpha)."""
    n = 44
    R = RADII[i]
    tb = BREAK[i]
    th0 = ring_angle(i, tb) + GAP / 2
    span = (2 * math.pi - GAP)
    a0 = th0 + span * (k + 0.1) / n
    a1 = th0 + span * (k + 0.9) / n
    rnd = random.Random(i * 1000 + k)
    vr = rnd.uniform(160, 460)
    vt = rnd.uniform(-120, 120)
    spin = rnd.uniform(-7, 7)
    am = (a0 + a1) / 2
    mx, my = CX + R * math.cos(am), CY + R * math.sin(am)
    vx = vr * math.cos(am) - vt * math.sin(am)
    vy = vr * math.sin(am) + vt * math.cos(am) - 120
    x = mx + vx * dt
    y = my + vy * dt + 0.5 * 1500 * dt * dt
    half = R * (a1 - a0) / 2 * (1 - 0.35 * clamp01(dt / 0.9))
    ang = am + math.pi / 2 + spin * dt
    return (x - half * math.cos(ang), y - half * math.sin(ang), x + half * math.cos(ang), y + half * math.sin(ang),
            clamp01(1 - dt / 0.95))


def rings_left(t):
    return NR - sum(1 for i in range(NR) if BREAK[i] <= t)


# ---------------------------------------------------------------- frame
def frame(t):
    f = int(round(t * FPS))
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*BG))
    back = smooth((t - T_BACK) / 0.8) if t >= T_BACK else 0.0
    tt = t - END if t >= T_BACK else t          # time on the frame-0 clock during the rebuild

    # rings
    for i in range(NR):
        if t < BREAK[i]:
            fl = 0.0
            for e in BOUNCES:
                if e["ring"] == i and 0 <= t - e["t"] < 0.14:
                    fl = max(fl, 1 - (t - e["t"]) / 0.14)
            active = all(BREAK[j] <= t for j in range(i))
            draw_ring(cv, i, t, 1.0, 1.0, 0.85 * fl, active)
        if back > 0:
            sc = 0.55 + 0.45 * smooth((t - T_BACK - 0.012 * i) / 0.5)
            draw_ring(cv, i, tt, back, sc, 0.0, i == 0)
    # shatter fragments
    for i in range(NR):
        dt = t - BREAK[i]
        if 0 <= dt < 0.95:
            col = mix(ring_rgb(i), WHITE, clamp01(1 - dt / 0.12))
            for k in range(44):
                x0, y0, x1, y1, al = frag_state(i, k, dt)
                cv.drawLine(x0, y0, x1, y1, P(col, al, stroke=RW * 0.9))
    # bounce ripples
    for e in BOUNCES:
        dt = t - e["t"]
        if 0 <= dt < 0.3:
            R = RADII[e["ring"]] - RW / 2
            x, y = CX + R * math.cos(e["ang"]), CY + R * math.sin(e["ang"])
            cv.drawCircle(x, y, 12 + 70 * dt / 0.3, P(ring_rgb(e["ring"]), 0.75 * (1 - dt / 0.3), stroke=4))

    # ball + trail
    def draw_ball(fr, a):
        cur = sum(1 for i in range(NR) if BREAK[i] <= fr / FPS) if fr >= 0 else 0
        col = ring_rgb(min(cur, NR - 1))
        for k in range(10, 0, -1):
            x0, y0 = ball_xy(fr - k)
            x1, y1 = ball_xy(fr - k + 1)
            cv.drawLine(x0, y0, x1, y1, P(col, a * 0.55 * (1 - k / 11), stroke=2 * BR * (1 - k / 13)))
        x, y = ball_xy(fr)
        cv.drawCircle(x, y, BR, P(WHITE, a))

    if t < T_BACK + 0.05:
        draw_ball(f, 1.0 if t < T_BACK else 1 - back)
    if back > 0:
        draw_ball(f - NF, back)

    # escape: flash + result
    de = t - T_ESC
    if 0 <= de < 0.25:
        cv.drawPaint(P(WHITE, 0.35 * (1 - de / 0.25)))
    if de >= 0.15:
        a = smooth((de - 0.15) / 0.3) * (1 - smooth((t - T_BACK + 0.3) / 0.3))
        sc = 1 + 0.25 * (1 - smooth((de - 0.15) / 0.3))
        cv.save()
        cv.translate(CX, CY)
        cv.scale(sc, sc)
        cv.translate(-CX, -CY)
        text(cv, "ESCAPED!", CX, CY + 20, 150, YELLOW, a)
        text(cv, f"{T_ESC:.1f} SECONDS", CX, CY + 120, 52, WHITE, a, F_MONO)
        cv.restore()

    # HUD: question (always on), rings left, stopwatch
    text(cv, "WILL THE BALL", 540, 512, 92, WHITE)
    text(cv, "ESCAPE?", 540, 628, 128, YELLOW)
    n_now = rings_left(t) if t < T_BACK + 0.4 else NR
    bump = 0.0
    for i in range(NR):
        d = t - BREAK[i]
        if 0 <= d < 0.18:
            bump = max(bump, 1 - d / 0.18)
    last = n_now == 1
    text(cv, "LAST RING" if last else "RINGS LEFT", 90, 262, 30, YELLOW if last else GREY, 1.0, F_BOLD, "l")
    cv.save()
    s = 1 + 0.18 * bump
    cv.translate(90, 360)
    cv.scale(s, s)
    text(cv, f"{n_now}", 0, 0, 104, YELLOW if (last or n_now == 0) else WHITE, 1.0, F_MONO, "l")
    cv.restore()
    clock = min(t, T_ESC) if t < T_BACK + 0.4 else 0.0
    text(cv, "TIME", 400, 262, 30, GREY, 1.0, F_BOLD, "l")
    text(cv, f"{clock:.1f}", 400, 360, 104, WHITE, 1.0, F_MONO, "l")
    B.watermark(cv)
    return surf


def render_range(path, f0, f1):
    import kit
    w = kit.Writer(path, crf=16)
    for fr in range(f0, f1):
        w.write(B.to_rgb(frame(fr / FPS)))
    w.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.0, BREAK[0] + 0.1, 4.2, 7.6, 9.52, 11.0, 13.5, T_ESC + 0.05,
                                                    T_ESC + 0.6, T_BACK + 0.4, END - 1 / FPS]
        ims = [B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        B.to_pil(frame(ts[0])).save(os.path.join(HERE, "f0.png"))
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
                        os.path.join(HERE, "v054.silent.mp4")], check=True)
        print("v054.silent.mp4", NF, "frames")
