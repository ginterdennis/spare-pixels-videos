"""The homework-notebook look of the series "What would I need that for?" (since 6 Dec 2026).

A sheet of school notebook paper (cream paper, blue rules, red margin line, three binder holes), blue ballpoint ink,
pencil grey, red teacher's pen and a yellow highlighter, drawn with a slight hand wobble that boils at 8 fps
(periodic, so the seamless loop never jumps). Handwriting = Kalam (kit/fonts, OFL). Numbers in pen = Kalam too.
Episodes import this module so the series keeps one look:

    sys.path.insert(0, "/home/claude/spare-pixels-videos/series/what-would-i-need-that-for")
    import notebook as N
    N.set_boil(t); N.paper(cv); N.hand(cv, "text", x, y, 80, N.INK) ...; N.series_tag(cv, 1); N.B.watermark(cv)
"""
import os, sys, math, random
sys.path.insert(0, "/home/claude/kit")
import skia
import brand as B  # noqa: F401  (watermark, to_rgb, to_pil)

W, H = 1080, 1920
FONTS = "/home/claude/kit/fonts"
HAND = skia.Typeface.MakeFromFile(os.path.join(FONTS, "Kalam-Bold.ttf"))
HAND_R = skia.Typeface.MakeFromFile(os.path.join(FONTS, "Kalam-Regular.ttf"))

PAPER = (250, 247, 238)
RULE = (178, 204, 232)
MARGIN = (232, 128, 128)
INK = (28, 58, 150)        # blue ballpoint
PENCIL = (98, 98, 108)
RED = (205, 38, 38)        # teacher's red pen
HILITE = (255, 228, 92)    # yellow highlighter
GREEN = (36, 140, 70)
DARK = (34, 34, 40)

RULE_TOP, RULE_GAP, MARGIN_X = 236, 64, 132
SERIES = "WHAT WOULD I NEED THAT FOR?"

_BOIL = 0


def set_boil(t):
    """Hand-drawn wobble changes 8 times a second, 3 states (periodic)."""
    global _BOIL
    _BOIL = int(math.floor(t * 8)) % 3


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


def P(rgb, a=1.0, stroke=None):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(255 * clamp01(a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def wob(pts, amp=1.8, seed=0):
    r = random.Random(seed * 7919 + _BOIL * 104729)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def line(cv, pts, rgb=INK, w=6, a=1.0, seed=0, amp=1.8, close=False, dash=None):
    if a <= 0:
        return
    pts = wob(pts, amp, seed)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    pt = P(rgb, a, stroke=w)
    if dash:
        pt.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    cv.drawPath(p, pt)


def seg(cv, x0, y0, x1, y1, rgb=INK, w=6, a=1.0, seed=0, amp=1.8, n=6, dash=None):
    """A hand-drawn straight line (several points so the wobble bends it slightly)."""
    pts = [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]
    line(cv, pts, rgb, w, a, seed, amp, dash=dash)


def box(cv, x, y, w, h, rgb=INK, sw=6, a=1.0, seed=0, fill=None, fill_a=1.0):
    if fill is not None and a > 0:
        cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(fill, a * fill_a))
    line(cv, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], rgb, sw, a, seed, close=True)


def circ(cv, x, y, r, rgb=INK, w=6, a=1.0, seed=0, fill=None, n=24, open_gap=0.0):
    if a <= 0:
        return
    m = int(n * (1 - open_gap))
    pts = [(x + r * math.cos(2 * math.pi * k / n - 1.9), y + r * 0.92 * math.sin(2 * math.pi * k / n - 1.9))
           for k in range(m + 1)]
    pts = wob(pts, 1.4, seed)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if fill is not None:
        cv.drawPath(p, P(fill, a))
    cv.drawPath(p, P(rgb, a, stroke=w))


def ring(cv, x, y, rx, ry, rgb=RED, w=7, a=1.0, seed=0, k=1.0):
    """A teacher's pen circle around something, drawn on with k in 0..1 (overshoots like a real hand)."""
    if a <= 0 or k <= 0:
        return
    n = 40
    tot = 1.12 * k
    pts = []
    for i in range(int(n * tot) + 1):
        u = i / n
        ang = 2 * math.pi * u - 2.2
        rr = 1 + 0.05 * u
        pts.append((x + rx * rr * math.cos(ang), y + ry * rr * math.sin(ang)))
    if len(pts) > 1:
        line(cv, pts, rgb, w, a, seed, 1.2)


def underline(cv, x0, x1, y, rgb=RED, w=7, a=1.0, seed=0, k=1.0):
    if k <= 0:
        return
    seg(cv, x0, y, x0 + (x1 - x0) * k, y + 4, rgb, w, a, seed, 1.5)


def highlight(cv, x, y, w, h, a=1.0, k=1.0):
    if a <= 0 or k <= 0:
        return
    cv.save()
    p = P(HILITE, 0.55 * a)
    p.setBlendMode(skia.BlendMode.kMultiply)
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w * k, h), p)
    cv.restore()


def hand(cv, s, x, y, size, rgb=INK, a=1.0, align="l", rot=0.0, bold=True):
    """Handwriting (Kalam). Returns the width."""
    if a <= 0:
        return 0
    f = skia.Font(HAND if bold else HAND_R, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.translate(-x, -y)
    cv.drawString(s, x0, y, f, P(rgb, a))
    cv.restore()
    return w


def hand_w(s, size, bold=True):
    return skia.Font(HAND if bold else HAND_R, size).measureText(s)


def paper(cv, a=1.0, grid=False):
    """The notebook sheet. grid=True: graph paper (for the maths scenes) instead of ruled lines."""
    cv.drawRect(skia.Rect.MakeWH(W, H), P(PAPER, a))
    if grid:
        g = 48
        for x in range(MARGIN_X % g, W, g):
            cv.drawLine(x, 0, x, H, P(RULE, 0.55 * a, stroke=1.6))
        for y in range(RULE_TOP % g, H, g):
            cv.drawLine(0, y, W, y, P(RULE, 0.55 * a, stroke=1.6))
    else:
        for y in range(RULE_TOP, H, RULE_GAP):
            cv.drawLine(0, y, W, y, P(RULE, a, stroke=2.2))
    cv.drawLine(MARGIN_X, 0, MARGIN_X, H, P(MARGIN, 0.9 * a, stroke=2.6))
    for y in (420, 960, 1500):
        cv.drawCircle(52, y, 22, P((232, 226, 212), a))
        cv.drawCircle(52, y, 22, P((214, 206, 190), a, stroke=2))


def series_tag(cv, ep, a=1.0):
    """Small pencil header in the safe zone: the series name + episode number."""
    hand(cv, SERIES, 160, 262, 34, PENCIL, a, bold=False)
    hand(cv, f"#{ep}", 160 + hand_w(SERIES, 34, False) + 16, 262, 34, RED, a)


def stamp(cv, lines, cx, cy, k, size=92, rgb=RED, rot=-6, a=1.0, pad=36):
    """Teacher's red stamp: a rough box with 1-2 lines of handwriting, popping in with k (0..1.2)."""
    if k <= 0 or a <= 0:
        return
    s = 0.55 + 0.45 * min(1.25, k)
    ws = [hand_w(l, size) for l in lines]
    bw, bh = max(ws) + 2 * pad, size * 1.05 * len(lines) + pad * 1.2
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(rot)
    cv.scale(s, s)
    cv.drawRect(skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh), P(PAPER, 0.93 * a))
    line(cv, [(-bw / 2, -bh / 2), (bw / 2, -bh / 2), (bw / 2, bh / 2), (-bw / 2, bh / 2)], rgb, 8, a, 901, close=True)
    line(cv, [(-bw / 2 + 12, -bh / 2 + 12), (bw / 2 - 12, -bh / 2 + 12), (bw / 2 - 12, bh / 2 - 12),
              (-bw / 2 + 12, bh / 2 - 12)], rgb, 3, a * 0.8, 902, close=True)
    y = -bh / 2 + pad * 0.6 + size * 0.86
    for l in lines:
        hand(cv, l, 0, y, size, rgb, a, align="c")
        y += size * 1.05
    cv.restore()


def arrow(cv, x0, y0, x1, y1, rgb=INK, w=6, a=1.0, seed=0, head=26):
    """A hand-drawn arrow (drawn as lines: the fonts have no arrow glyphs)."""
    seg(cv, x0, y0, x1, y1, rgb, w, a, seed)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (1, -1):
        hx = x1 - head * math.cos(ang + s * 0.5)
        hy = y1 - head * math.sin(ang + s * 0.5)
        seg(cv, x1, y1, hx, hy, rgb, w, a, seed + 3 + s, n=2)
