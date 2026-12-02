"""058 TREND #4 "$100 a month. Guess the gap." (made 2 Dec 2026 for Fri 4 Dec 12:55).

The "Wearing vs Styling" split-reveal trend (Virlo, week of 30 Nov 2026: the fastest-rising format, +221 % creators,
example videos 46.7M / 6.2M / 4M views) as money maths: the same $100 a month for 40 years, SAVING (a jar, 0 %) vs
INVESTING (7 % a year, compounded monthly). Year 10: $12,000 vs $17,308; 20: $24,000 vs $52,093; 30: $36,000 vs
$121,997; 40: $48,000 vs $262,481. The gap: $214,481. 7 % is an assumption close to the S&P 500's long-run average
after inflation (about 10 % a year before inflation, 1926-2025, NerdWallet); real returns jump around.
Variable: VOICE = none (text + music only; compare 052, a voiced maths story). Style: chalkboard (new).
Seamless loop: an eraser swipe wipes the board back to frame 0.

    python3 render.py stills | part k n | concat n
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BEAT = 60 / 128                          # 128 BPM; 32 beats = 15.0 s, so the music tiles the loop
END = 32 * BEAT
NF = int(round(END * FPS))
REVEAL = 5 * BEAT                        # 2.34 s: the race starts (stakes beat)
RACE1 = 25 * BEAT                        # 11.72 s: year 40
ANSWER = 26 * BEAT                       # 12.19 s: the gap
SAME = 27.5 * BEAT                       # 12.89 s: "same $48,000 put in"
ERASE0, ERASE1 = 30 * BEAT, 31 * BEAT    # 14.06-14.53 s: eraser swipe back to frame 0
R_M = 0.07 / 12

FONT = "/home/claude/kit/fonts/PermanentMarker.ttf"
CHALK = (236, 238, 228)
YELLOW = (246, 222, 120)
PINK = (246, 150, 170)
BLUE = (150, 205, 240)
BOARD = (15, 29, 24)

_fc = {}


def F(size):
    if size not in _fc:
        _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]


def fv(years):
    n = 12 * years
    return 100 * ((1 + R_M) ** n - 1) / R_M


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def back_out(u):
    u = clamp01(u)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# ---------------------------------------------------------------- static layers: board, chalk grain, icon
rng = np.random.default_rng(58)
_board = np.zeros((H, W, 3), np.float32) + np.array(BOARD, np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vign = 1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
_board *= vign[:, :, None]
_board += rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
smear = Image.new("L", (W, H), 0)
sd = ImageDraw.Draw(smear)
for k in range(9):
    cx, cy = rng.uniform(0, W), rng.uniform(200, H - 300)
    sd.ellipse([cx - 260, cy - 60, cx + 260, cy + 60], fill=int(rng.uniform(10, 22)))
smear = np.asarray(smear.filter(ImageFilter.GaussianBlur(40)), np.float32) / 255.0
_board += smear[:, :, None] * 80
BOARD_ARR = np.clip(_board, 0, 255)
GRAIN = np.clip(0.7 + 0.3 * rng.random((H, W)), 0, 1).astype(np.float32)        # chalk: patchy alpha
GRAIN = np.asarray(Image.fromarray((GRAIN * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0


def _icon_layer():
    import brand as B
    import skia
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    B.watermark(cv)
    a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)
    return a


ICON = _icon_layer()


# ---------------------------------------------------------------- drawing helpers (into an RGBA chalk layer)
def ctext(d, s, x, y, size, rgb=CHALK, a=1.0, anchor="ls"):
    if a <= 0:
        return
    d.text((x, y), s, font=F(size), fill=rgb + (int(255 * a),), anchor=anchor)


def chalk_line(d, pts, rgb=CHALK, a=1.0, w=6, seed=0):
    if a <= 0 or len(pts) < 2:
        return
    r = np.random.default_rng(seed)
    jit = [(x + r.normal(0, 1.2), y + r.normal(0, 1.2)) for x, y in pts]
    d.line(jit, fill=rgb + (int(255 * a),), width=w, joint="curve")


def column(d, cx, base, h, rgb, a=1.0, seed=0):
    """A chalk bar with hatching."""
    if a <= 0:
        return
    w = 230
    x0, x1 = cx - w / 2, cx + w / 2
    top = base - h
    chalk_line(d, [(x0, base), (x0, top), (x1, top), (x1, base)], rgb, a, 7, seed)
    if h > 6:
        step = 26
        k = 0
        y = base - 8
        while y > top + 4:
            y2 = max(top + 4, y - 60)
            d.line([(x0 + 10, y), (x0 + 10 + (y - y2), y2)], fill=rgb + (int(150 * a),), width=4)
            k += 1
            y -= step
        # diagonal hatch across the full width
        for xs in range(int(x0) - 400, int(x1), 30):
            p0 = (xs, base - 6)
            p1 = (xs + (h - 10), top + 4)
            # clip the segment to the bar
            def clip(p, q):
                (ax, ay), (bx, by) = p, q
                t0, t1 = 0.0, 1.0
                for lo, hi, a_, b_ in ((x0 + 8, x1 - 8, ax, bx),):
                    dx = b_ - a_
                    if abs(dx) < 1e-6:
                        if not (lo <= a_ <= hi):
                            return None
                    else:
                        ta, tb = (lo - a_) / dx, (hi - a_) / dx
                        t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
                if t0 >= t1:
                    return None
                return (ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)
            seg = clip(p0, p1)
            if seg:
                d.line(seg, fill=rgb + (int(110 * a),), width=4)


def coin(d, x, y, r, rgb=YELLOW, a=1.0):
    if a <= 0:
        return
    d.ellipse([x - r, y - r, x + r, y + r], outline=rgb + (int(255 * a),), width=5)
    ctext(d, "$", x, y + r * 0.42, int(r * 1.15), rgb, a, anchor="ms")


# ---------------------------------------------------------------- the frame
LX, RX = 300, 780
BASE = 1310
HMAX = 600


def years_at(t):
    if t < REVEAL:
        return 0.0
    u = clamp01((t - REVEAL) / (RACE1 - REVEAL))
    return 40 * (0.12 * ease(u) + 0.88 * u)


def board_state(t):
    """t in [0, END). Returns the values the frame shows."""
    if t >= ERASE1:
        return 0.0
    if t >= ERASE0:
        return 40.0
    return years_at(t)


def draw_board(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y = board_state(t)
    left, right = 1200 * y, fv(y)
    hook_a = 1.0 if (t < REVEAL or t >= ERASE1) else 0.0
    hook_out = clamp01((t - REVEAL) / 0.18) if REVEAL <= t < REVEAL + 0.18 else (1.0 if REVEAL + 0.18 <= t < ERASE1 else 0.0)
    # topic word
    ctext(d, "MATH", 90, 290, 44, YELLOW, 0.9)
    # hook (frame 0)
    if hook_a > 0 or hook_out < 1:
        a = 1 - hook_out if t >= REVEAL and t < ERASE1 else 1.0
        bre = 1 + 0.01 * math.sin(2 * math.pi * t / (END / 6))
        ctext(d, "$100 A MONTH.", 90, 455, int(108 * bre), CHALK, a)
        ctext(d, "GUESS THE GAP.", 90, 595, int(100 * bre), YELLOW, a)
        chalk_line(d, [(92, 614), (900, 608)], YELLOW, a * 0.9, 7, 3)
    # year counter + timeline (after the reveal)
    if REVEAL <= t < ERASE1:
        k = back_out((t - REVEAL) / 0.3)
        a = clamp01(k * 2)
        ctext(d, f"YEAR {int(y):d}", 90, 440, int(120 * (0.7 + 0.3 * k)), CHALK, a)
        ctext(d, "SAME $100 A MONTH", 90, 505, 40, YELLOW, a * 0.95)
        x0, x1, ty = 92, 988, 550
        chalk_line(d, [(x0, ty), (x1, ty)], CHALK, a * 0.8, 5, 9)
        for yr in (0, 10, 20, 30, 40):
            xt = x0 + (x1 - x0) * yr / 40
            d.line([(xt, ty - 12), (xt, ty + 12)], fill=CHALK + (int(200 * a),), width=4)
            ctext(d, str(yr), xt, ty + 52, 30, CHALK, a * 0.8, anchor="ms")
        xd = x0 + (x1 - x0) * y / 40
        d.ellipse([xd - 13, ty - 13, xd + 13, ty + 13], fill=YELLOW + (int(255 * a),))
    # columns
    hl = HMAX * left / fv(40)
    hr = HMAX * right / fv(40)
    column(d, LX, BASE, hl, BLUE, 1.0, 11)
    column(d, RX, BASE, hr, YELLOW, 1.0, 12)
    chalk_line(d, [(110, BASE + 2), (970, BASE - 2)], CHALK, 0.95, 7, 4)
    # value above each bar
    ctext(d, f"${left:,.0f}", LX, BASE - hl - 30, 62, BLUE, 1.0, anchor="ms")
    ctext(d, f"${right:,.0f}", RX, BASE - hr - 30, 62, YELLOW, 1.0, anchor="ms")
    # labels under the baseline
    ctext(d, "SAVING", LX, BASE + 80, 62, BLUE, 1.0, anchor="ms")
    ctext(d, "0% (A JAR)", LX, BASE + 135, 40, CHALK, 0.85, anchor="ms")
    ctext(d, "VS", 540, BASE + 80, 50, CHALK, 0.7, anchor="ms")
    ctext(d, "INVESTING", RX, BASE + 80, 62, YELLOW, 1.0, anchor="ms")
    ctext(d, "7% A YEAR", RX, BASE + 135, 40, CHALK, 0.85, anchor="ms")
    # coins dropping into both bars (periodic: 4 beats per drop, 8 drops per loop)
    per = 4 * BEAT
    for j, cx in enumerate((LX, RX)):
        u = ((t + j * per / 2) % per) / per
        top = BASE - (hl if j == 0 else hr)
        cy = (top - 340) + 330 * min(1.0, u / 0.55) ** 2
        aa = 1.0 if u < 0.55 else max(0.0, 1 - (u - 0.55) / 0.15)
        if not (ANSWER - 0.1 <= t < ERASE1):
            coin(d, cx + (j * 2 - 1) * 10, min(cy, top - 40), 44, YELLOW if j else BLUE, aa)
    # coin rain while the hook is up (periodic: 2 beats per fall, 16 falls per loop)
    if t < REVEAL + 0.2 or t >= ERASE1 - 0.05:
        ra = 1.0 if t < REVEAL else (max(0.0, 1 - (t - REVEAL) / 0.2) if t < ERASE1 else clamp01((t - ERASE1 + 0.05) / 0.2))
        perr = 2 * BEAT
        for i in range(12):
            u = ((t / perr) + i / 12.0 * 5) % 1.0
            cx = 120 + (i * 77) % 860
            cy = 660 + 620 * u
            coin(d, cx, cy, 30, YELLOW if i % 2 else BLUE, ra * (1 - max(0.0, (u - 0.85) / 0.15)))
    # the answer: the gap
    if ANSWER <= t < ERASE1:
        k = back_out((t - ANSWER) / 0.35)
        a = clamp01(k * 2)
        ytop, ybot = BASE - hr, BASE - hl
        bx = RX - 150
        chalk_line(d, [(bx + 22, ytop + 8), (bx, ytop + 8), (bx, ybot - 8), (bx + 22, ybot - 8)], PINK, a, 7, 21)
        sz = int(78 * (0.6 + 0.4 * k))
        ctext(d, "THE GAP:", 300, 820, int(56 * (0.6 + 0.4 * k)), PINK, a, anchor="ms")
        ctext(d, "$214,481", 300, 920, sz + 10, PINK, a, anchor="ms")
        # chalk circle around the number
        cxx, cyy, rx, ry = 300, 892, 230, 78
        pts = [(cxx + rx * math.cos(th) * (1 + 0.03 * math.sin(5 * th)), cyy + ry * math.sin(th)) for th in np.linspace(-0.3, 2 * math.pi * min(1.0, (t - ANSWER) / 0.4) - 0.2, 60)]
        chalk_line(d, pts, PINK, a, 6, 22)
        ks = clamp01((t - SAME) / 0.3)
        ctext(d, "SAME $48,000 PUT IN.", 300, 1010, 40, CHALK, ks, anchor="ms")
    return lay


def frame(t):
    t = t % END
    lay = np.asarray(draw_board(t), np.float32)
    alpha = lay[:, :, 3:4] / 255.0 * GRAIN[:, :, None]
    out = BOARD_ARR * (1 - alpha) + lay[:, :, :3] * alpha
    # eraser swipe: a soft band sweeping left to right; behind it the board is already back at frame 0
    if ERASE0 <= t < ERASE1 + 0.2:
        u = clamp01((t - ERASE0) / (ERASE1 - ERASE0))
        ex = -200 + (W + 400) * u
        f0 = np.asarray(draw_board(ERASE1), np.float32)
        a0 = f0[:, :, 3:4] / 255.0 * GRAIN[:, :, None]
        clean = BOARD_ARR * (1 - a0) + f0[:, :, :3] * a0
        m = np.clip((ex - xx) / 160.0, 0, 1)[:, :, None] if t < ERASE1 else 1.0
        out = clean * m + out * (1 - m)
        if t < ERASE1:
            band = np.exp(-((xx - ex) / 70.0) ** 2)[:, :, None] * 0.25
            out = out * (1 - band) + 200 * band
    # a gentle push-in that breathes with the beat (periodic: 8 cycles per loop)
    z = 1.0 + 0.014 * (1 + math.sin(2 * math.pi * t / (END / 8)))
    if z > 1.0001:
        im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        nw, nh = int(round(W * z)), int(round(H * z))
        im = im.resize((nw, nh), Image.BILINEAR)
        ox, oy = (nw - W) // 2, (nh - H) // 2
        out = np.asarray(im.crop((ox, oy, ox + W, oy + H)), np.float32)
    ia = ICON[:, :, 3:4] / 255.0
    out = out * (1 - ia) + ICON[:, :, :3] * ia
    return np.clip(out, 0, 255).astype(np.uint8)


def render_range(path, f0, f1):
    import kit
    w = kit.Writer(path, crf=16)
    for f in range(f0, f1):
        w.write(frame(f / FPS))
    w.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if cmd == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [0, 1.2, REVEAL + 0.3, 5.0, 7.5, 10.0, RACE1, ANSWER + 0.5, SAME + 0.6, ERASE0 + 0.25, ERASE1 + 0.1, END - 1 / 30]
        ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 6, 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts], "END", END)
    elif cmd == "big":
        for x in sys.argv[2:]:
            Image.fromarray(frame(float(x))).save(os.path.join(HERE, f"big_{x}.png"))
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
                        os.path.join(HERE, "v058.silent.mp4")], check=True)
        print("v058.silent.mp4", NF, "frames")
