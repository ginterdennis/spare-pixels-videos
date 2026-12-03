"""061 TREND #5 "Guess my candy order." (made 3 Dec 2026 for Sat 5 Dec 12:55 Berlin).

Our faceless take on the "Go to color" candy game (Virlo, 3 Dec 2026: peaking, 47 videos, ~41.7M views): five
candies hidden under a lid, four guesses with "N in the right spot" feedback (0, 0, 2, 3), a 5-4-3-2-1 lock-in
countdown, the hidden order revealed in the last ~2 s, then the lid drops back and row 1 falls in again (frame 0).
Puzzle and proof: puzzle.py / README.md. Style: clean 3D (glossy inflated candies shaded from a height field,
contact shadows, a soft pastel table), no voice, 16.67 s (115.2 BPM x 32 beats = exactly 500 frames).

    python3 render.py stills [t ...] | big t ... | part k n | concat n
"""
import sys, os, math, subprocess
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
from scipy import ndimage
import brand as B
from puzzle import HIDDEN, CLUES

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BPM = 115.2
BEAT = 60 / BPM                     # 0.5208 s
END = 32 * BEAT                     # 16.667 s
NF = int(round(END * FPS))          # 500


def bt(b):
    return b * BEAT


# ---------------------------------------------------------------- timeline (beats)
FB = [4.5, 8.5, 12.5, 16.5]                                  # clue k lands (badge + status)
DROPB = [[-0.5 + 0.5 * i for i in range(5)]] + [[FB[k] + 1.0 + 0.5 * i for i in range(5)] for k in range(3)]
LOCKB = 18.0                                                 # "LOCK IN YOUR ORDER", countdown 5..1
COUNTB = [18.0, 20.0, 22.0, 24.0, 26.0]
REVEALB = 28.0                                               # lid lifts: the answer
POPB = 30.0                                                  # guess candies pop away (row 1 first)
LIDB0, LIDB1 = 30.6, 31.6                                    # lid falls back, lands
F_T = [bt(b) for b in FB]
REVEAL = bt(REVEALB)
STAKES = F_T[0]                                              # 2.34 s: "0 IN THE RIGHT SPOT"
FALL = 0.36                                                  # s a candy takes to fall in
CUT_ROW = END - 0.66                                         # after this, row 1 is the next loop's row 1
CUT_LID = bt(30.3)                                           # after this, the lid is the next loop's lid

# ---------------------------------------------------------------- layout
CX = [152, 274, 396, 518, 640]
ROW_Y = [836, 968, 1100, 1232]
HID_Y = 684
BADGE_X0, BADGE_X1 = 728, 930
BADGE_CX = (BADGE_X0 + BADGE_X1) / 2
CANDY = 108                          # logical candy box (px)
RES = 2                              # sprites are stored at 2x
ZOOM_C = (540, 980)

# ---------------------------------------------------------------- palette
TABLE_TOP = np.array([246, 236, 250], np.float32)
TABLE_BOT = np.array([228, 220, 250], np.float32)
PLUM = (43, 22, 82)
PLUM_SOFT = (120, 98, 160)
POP_PINK = (255, 104, 168)
GREEN_T = (18, 168, 96)
SHADOW = (88, 52, 128)
BASE = {"R": (232, 44, 66), "Y": (255, 192, 28), "G": (36, 192, 104), "B": (38, 136, 255), "P": (128, 62, 220)}


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def back_out(u, c=1.9):
    u = clamp01(u)
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def col(rgb, a=1.0):
    return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, max(0.0, min(1.0, a)))


def paint(rgb, a=1.0, blur=0.0, stroke=None):
    p = skia.Paint(Color4f=col(rgb, a), AntiAlias=True)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def to_image(rgba):
    """float RGBA (straight alpha, 0..1) -> skia image (premultiplied)."""
    a = rgba[..., 3:4]
    pm = np.concatenate([rgba[..., :3] * a, a], axis=2)
    arr = np.ascontiguousarray(np.clip(pm * 255 + 0.5, 0, 255).astype(np.uint8))
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()


# ---------------------------------------------------------------- height-field shading (the clean 3D look)
L_DIR = np.array([-0.42, -0.62, 0.66]); L_DIR /= np.linalg.norm(L_DIR)
H_VEC = L_DIR + np.array([0, 0, 1.0]); H_VEC /= np.linalg.norm(H_VEC)
B_DIR = np.array([0.35, 0.75, 0.25]); B_DIR /= np.linalg.norm(B_DIR)      # bounce light from the table


def normals(h):
    hy, hx = np.gradient(h)
    n = np.stack([-hx, -hy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def shade(n, base, spec=1.0, gloss=70, amb=0.40, sat_dark=1.15, env=(236, 226, 250)):
    base = np.array(base, np.float32) / 255
    dark = base * 0.50
    dark = np.clip(dark + (dark - dark.mean()) * (sat_dark - 1), 0, 1)
    light = np.clip(base * 1.06 + 0.03, 0, 1)
    diff = np.clip(n @ L_DIR, 0, 1)[..., None]
    c = dark + (light - dark) * np.clip(amb + (1 - amb) * diff ** 0.9, 0, 1)
    bounce = np.clip(n @ B_DIR, 0, 1)[..., None] ** 2
    envc = np.array(env, np.float32) / 255
    c = c + (envc - c) * 0.22 * bounce
    nh = np.clip(n @ H_VEC, 0, 1)[..., None]
    rim = (1 - np.clip(n[..., 2:3], 0, 1)) ** 3
    c = c + (envc - c) * 0.18 * rim
    c = c + spec * (0.95 * nh ** gloss + 0.16 * nh ** 9)
    return np.clip(c, 0, 1)


def path_mask(path_fn, n):
    """Render a skia path (built in unit coords [-1,1]) to an n x n float mask."""
    surf = skia.Surface(n, n)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    cv.translate(n / 2, n / 2)
    cv.scale(n / 2, n / 2)
    cv.drawPath(path_fn(), skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3].astype(np.float32) / 255


def poly(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def shape_path(kind):
    if kind == "G":                                   # ball
        p = skia.Path(); p.addCircle(0, 0, 0.86); return p
    if kind == "P":                                   # oval
        p = skia.Path(); p.addOval(skia.Rect(-0.95, -0.60, 0.95, 0.60)); return p
    if kind == "B":                                   # rounded square
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-0.74, -0.74, 0.74, 0.74), 0.26, 0.26)); return p
    if kind == "R":                                   # heart
        ts = np.linspace(0, 2 * np.pi, 400, endpoint=False)
        x = 16 * np.sin(ts) ** 3
        y = -(13 * np.cos(ts) - 5 * np.cos(2 * ts) - 2 * np.cos(3 * ts) - np.cos(4 * ts))
        x = x / 17.0 * 0.96
        y = (y + 2.2) / 17.0 * 0.96
        return poly(list(zip(x, y)))
    if kind == "Y":                                   # 5-point star (corners rounded later)
        pts = []
        for k in range(10):
            r = 1.0 if k % 2 == 0 else 0.50
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((r * math.cos(a), r * math.sin(a) + 0.06))
        return poly(pts)
    raise KeyError(kind)


def candy_sprite(kind, px):
    """RGBA float image (px x px) of a glossy candy. Ball, oval and square use analytic heights (sphere, ellipsoid,
    superellipsoid: no creases); heart and star are inflated from their outline (distance field, smoothed)."""
    ss = 3
    n = px * ss
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) + 0.5) / (n / 2) - 1
    if kind in "GPB":
        if kind == "G":
            q = (xx ** 2 + yy ** 2) / 0.86 ** 2
            zc = 0.86 * 0.95
            z = np.sqrt(np.clip(1 - q, 0, 1))
        elif kind == "P":
            q = (xx / 0.95) ** 2 + (yy / 0.60) ** 2
            zc = 0.50
            z = np.sqrt(np.clip(1 - q, 0, 1))
        else:
            q = (np.abs(xx) / 0.76) ** 4 + (np.abs(yy) / 0.76) ** 4
            zc = 0.50
            z = np.clip(1 - q, 0, 1) ** 0.25
        m = np.clip((1 - q) * n * 0.35, 0, 1)            # anti-aliased edge
        h = zc * z * (n / 2)
        h = ndimage.gaussian_filter(h, n * 0.004)
    else:
        m = path_mask(lambda: shape_path(kind), n)
        if kind == "Y":                                   # round the star's corners
            m = ndimage.gaussian_filter(m, n * 0.035)
            m = np.clip((m - 0.5) * 6 + 0.5, 0, 1)
        inside = m > 0.5
        d = ndimage.distance_transform_edt(inside).astype(np.float32)
        d = ndimage.gaussian_filter(d, n * 0.006) * inside
        rin = d.max()
        u = np.clip(d / rin, 0, 1)
        h = rin * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) * 0.80
        h = ndimage.gaussian_filter(h, n * 0.022) * inside
    nrm = normals(h)
    c = shade(nrm, BASE[kind], gloss=90 if kind != "Y" else 70)
    rgba = np.concatenate([c, m[..., None]], -1)
    return downsample(rgba, ss)


def shadow_sprite(alpha, blur):
    pad = int(blur * 3) + 4
    a = np.pad(alpha, pad)
    a = ndimage.gaussian_filter(a, blur)
    rgb = np.ones(a.shape + (3,), np.float32) * np.array(SHADOW, np.float32) / 255
    return to_image(np.concatenate([rgb, a[..., None]], -1)), pad


def rrect_height(w, h, r, bevel, ss=1):
    """Pillow height field of a rounded rect (for the lid and the badges)."""
    def pth():
        p = skia.Path()
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-1, -h / w, 1, h / w), 2 * r / w, 2 * r / w))
        return p
    n = w * ss
    m = path_mask(pth, n)
    m = m[(n - h * ss) // 2:(n - h * ss) // 2 + h * ss]
    d = ndimage.distance_transform_edt(np.pad(m > 0.5, 2))[2:-2, 2:-2].astype(np.float32)   # the shape touches the array edge
    d = ndimage.gaussian_filter(d, 1.5 * ss, mode="constant")
    u = np.clip(d / (bevel * ss), 0, 1)
    hh = bevel * ss * (u * u * (3 - 2 * u))
    return m, hh


def downsample(rgba, ss):
    if ss == 1:
        return rgba
    hh, ww = rgba.shape[0] // ss, rgba.shape[1] // ss
    pm = np.concatenate([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3:4]], -1)[:hh * ss, :ww * ss]
    pm = pm.reshape(hh, ss, ww, ss, 4).mean(axis=(1, 3))
    a = pm[..., 3:4]
    return np.concatenate([np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0), a], -1)


def text_mask(s, size, w, h, cx_list, cy, role="inter_black"):
    surf = skia.Surface(w, h)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    f = FONT(role, size)
    for cx in cx_list:
        tw = f.measureText(s)
        cv.drawString(s, cx - tw / 2, cy, f, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3].astype(np.float32) / 255


_fonts = {}


def FONT(role, size):
    k = (role, round(size, 1))
    if k not in _fonts:
        files = {"inter_black": "Inter-Black", "unb": "Unbounded-Black", "inter_xb": "Inter-ExtraBold"}
        tf = skia.Typeface.MakeFromFile(os.path.join(B.FONTS, files[role] + ".ttf"))
        f = skia.Font(tf, k[1])
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        _fonts[k] = f
    return _fonts[k]


# ---------------------------------------------------------------- the lid (debossed "?" marks)
LID_X0, LID_X1 = 74, 718
LID_H = 156
LID_W = LID_X1 - LID_X0


def make_lid():
    ss = 2
    m, hh = rrect_height(LID_W, LID_H, 44, 26, ss)
    qm = text_mask("?", 92 * ss, LID_W * ss, LID_H * ss, [(c - LID_X0) * ss for c in CX], (LID_H / 2 + 33) * ss)
    qm = ndimage.gaussian_filter(qm, 1.6 * ss)
    hh = hh - 7 * ss * qm
    nrm = normals(ndimage.gaussian_filter(hh, 1.2 * ss))
    c = shade(nrm, (255, 206, 228), spec=0.40, gloss=60, amb=0.62, sat_dark=1.0)
    c = c * (1 - 0.30 * qm[..., None]) + np.array([214, 80, 146], np.float32) / 255 * 0.30 * qm[..., None]
    return to_image(downsample(np.concatenate([c, m[..., None]], -1), ss))


def make_pill(w, h, base, spec=0.5):
    ss = 2
    m, hh = rrect_height(w, h, h // 2, h * 0.34, ss)
    nrm = normals(hh)
    c = shade(nrm, base, spec=spec, gloss=50, amb=0.70, sat_dark=1.0)
    return to_image(downsample(np.concatenate([c, m[..., None]], -1), ss))


SPR = {}
SHD = {}
for _k in "RYGBP":
    _s = candy_sprite(_k, CANDY * RES)
    SPR[_k] = to_image(_s)
    SHD[_k] = (shadow_sprite(_s[..., 3], 7 * RES), shadow_sprite(_s[..., 3], 2.2 * RES))


LID = make_lid()
PILL = make_pill(BADGE_X1 - BADGE_X0, 100, (252, 250, 255))
PILL_GOLD = make_pill(BADGE_X1 - BADGE_X0, 100, (255, 214, 92), spec=0.7)
DISC = make_pill(124, 124, (252, 250, 255))


# ---------------------------------------------------------------- static base: table, trays, title
def make_base():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = (yy / H)[..., None]
    img = TABLE_TOP * (1 - g) + TABLE_BOT * g
    spot = np.exp(-(((xx - 260) / 700) ** 2 + ((yy - 520) / 900) ** 2))[..., None]
    img = img + 10 * spot
    vign = (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.75)) ** 2)[..., None]
    img = img * (1 - 0.10 * vign)
    # trays (grooves) and shallow candy dimples, shaded from a height field
    hf = np.zeros((H, W), np.float32)
    trays = np.zeros((H, W), np.float32)
    for cy in ROW_Y + [HID_Y]:
        x0, x1, y0, y1 = 86, 706, cy - 62, cy + 62
        box = ((xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1))
        # rounded ends
        r = 62
        for ex in (x0 + r, x1 - r):
            pass
        inner = np.zeros_like(box)
        inner |= (xx >= x0 + r) & (xx <= x1 - r) & (yy >= y0) & (yy <= y1)
        inner |= ((xx - (x0 + r)) ** 2 + (yy - cy) ** 2 <= r * r)
        inner |= ((xx - (x1 - r)) ** 2 + (yy - cy) ** 2 <= r * r)
        trays = np.maximum(trays, inner.astype(np.float32))
        for cx in CX:
            dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            hf -= 6 * np.clip(1 - (dd / 54) ** 2, 0, 1)
    d_in = ndimage.distance_transform_edt(trays > 0.5).astype(np.float32)
    hf -= 16 * np.clip(d_in / 14, 0, 1) ** 0.7
    hf = ndimage.gaussian_filter(hf, 2.0)
    nrm = normals(hf)
    lit = np.clip(nrm @ L_DIR, 0, 1) / L_DIR[2]
    img = img * (0.55 + 0.45 * lit[..., None]) + 8 * (lit[..., None] - 1)
    img = img * (1 - 0.035 * trays[..., None])
    rng = np.random.default_rng(61)
    img = img + rng.normal(0, 1.1, (H, W, 1)).astype(np.float32)
    rgba = np.concatenate([np.clip(img / 255, 0, 1), np.ones((H, W, 1), np.float32)], -1)
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.drawImage(to_image(rgba), 0, 0)
    draw_title(cv)
    return surf.makeImageSnapshot()


TITLE = [("GUESS MY", 96, 410), ("CANDY ORDER.", 96, 528)]
TITLE_SIZE = 104


def draw_title(cv):
    f = FONT("inter_black", TITLE_SIZE)
    for s, x, y in TITLE:
        # soft contact shadow, a pink extrusion, then the face
        cv.drawString(s, x + 10, y + 16, f, paint(SHADOW, 0.22, blur=9))
        for i in range(9, 0, -1):
            cv.drawString(s, x + i * 0.75, y + i * 0.95, f, paint((236, 82, 150) if i > 1 else (255, 120, 178)))
        cv.drawString(s, x, y, f, paint(PLUM))


BASE_IMG = make_base()


def make_icon():
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    B.watermark(cv)
    return surf.makeImageSnapshot()


ICON = make_icon()


# ---------------------------------------------------------------- per-element states
def drop_state(tau, tl):
    """Scale, height (0 = on the table, 1 = top of the fall) and alpha of a candy that lands at tl."""
    if tau < tl - FALL:
        return None
    if tau < tl:
        u = (tau - (tl - FALL)) / FALL
        z = 1 - u * u
        return dict(s=1 + 0.95 * z, z=z, a=clamp01(u * 3.5))
    d = tau - tl
    s = 1 + 0.16 * math.exp(-d / 0.09) * math.cos(2 * math.pi * d / 0.17)
    return dict(s=s, z=0.0, a=1.0)


def pop_away(st, tau, t0):
    if st is None or tau < t0:
        return st
    u = (tau - t0) / 0.2
    if u >= 1:
        return None
    k = 1 + 0.25 * math.sin(math.pi * min(1, u * 1.6)) if u < 0.62 else (1 - u) / 0.38 * 1.0
    st = dict(st)
    st["s"] *= max(0.0, k)
    st["a"] = clamp01((1 - u) * 2.5)
    return st


def guess_state(r, i, t):
    tau = t
    if r == 0 and t >= CUT_ROW:
        tau = t - END
    st = drop_state(tau, bt(DROPB[r][i]))
    t_pop = bt(POPB) + 0.022 * (r * 5 + i)
    if not (r == 0 and t >= CUT_ROW):
        st = pop_away(st, tau, t_pop)
    return st


def lid_state(t):
    """dy, scale, alpha, z (0 on the table, 1 lifted) of the lid."""
    tau = t - END if t >= CUT_LID else t
    tf, tl = bt(LIDB0) - END, bt(LIDB1) - END          # falls back / lands (negative: the end of the loop)
    if tau < tf:
        return dict(dy=-46, s=1.2, a=0.0, z=1.0)
    if tau < tl:
        u = (tau - tf) / (tl - tf)
        z = 1 - u * u
        return dict(dy=-46 * z, s=1 + 0.2 * z, a=clamp01(u * 2.2), z=z)
    if tau < tl + 0.8:
        d = tau - tl
        return dict(dy=0, s=1 + 0.035 * math.exp(-d / 0.12) * math.cos(2 * math.pi * d / 0.2), a=1.0, z=0.0)
    # countdown jiggles
    jig = 0.0
    for cb in COUNTB:
        d = tau - bt(cb)
        if 0 <= d < 0.4:
            jig += math.exp(-d / 0.1) * math.sin(2 * math.pi * d / 0.11)
    if tau < REVEAL:
        return dict(dy=0, s=1.0, a=1.0, z=0.0, jig=jig)
    u = clamp01((tau - REVEAL) / 0.42)
    z = ease(u) ** 0.8
    return dict(dy=-46 * z, s=1 + 0.2 * z, a=clamp01(1 - u * 1.15), z=z)


def hidden_hop(i, t):
    t0 = REVEAL + 0.16 + 0.09 * i
    d = t - t0
    if d < 0 or d > 0.5:
        return 1.0, 0.0
    return 1 + 0.22 * math.sin(math.pi * clamp01(d / 0.3)) + 0.05 * math.exp(-(d - 0.3) / 0.06) * (d > 0.3), d


# ---------------------------------------------------------------- drawing
def draw_candy(cv, k, x, y, s=1.0, z=0.0, a=1.0, sx=1.0, sy=1.0):
    if a <= 0 or s <= 0.01:
        return
    (soft, pad_s), (tight, pad_t) = SHD[k]
    # shadows stay on the table: offset and blur grow with height
    for img, pad, off, al in ((soft, pad_s, 10, 0.34), (tight, pad_t, 3, 0.42 * (1 - z))):
        if al <= 0:
            continue
        cv.save()
        sc = 1 + 0.25 * z
        cv.translate(x + off * 0.6 + 40 * z, y + off + 70 * z)
        cv.scale(sc * min(s, 1.2) / RES, sc * min(s, 1.2) / RES)
        p = skia.Paint(AntiAlias=True)
        p.setAlphaf(al * a * (1 - 0.6 * z))
        if z > 0.02:
            p.setImageFilter(skia.ImageFilters.Blur(14 * z * RES, 14 * z * RES))
        cv.drawImage(img, -img.width() / 2, -img.height() / 2, SAMP, p)
        cv.restore()
    cv.save()
    cv.translate(x, y)
    cv.scale(s * sx / RES, s * sy / RES)
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(a)
    img = SPR[k]
    cv.drawImage(img, -img.width() / 2, -img.height() / 2, SAMP, p)
    cv.restore()


def draw_lid(cv, st):
    if st["a"] <= 0:
        return
    cx, cy = (LID_X0 + LID_X1) / 2, HID_Y + st["dy"]
    z = st["z"]
    jig = st.get("jig", 0.0)
    # shadow on the table
    sh = skia.RRect.MakeRectXY(skia.Rect(LID_X0 + 8 + 50 * z, HID_Y - LID_H / 2 + 16 + 90 * z,
                                         LID_X1 + 8 + 50 * z, HID_Y + LID_H / 2 + 16 + 90 * z), 44, 44)
    cv.drawRRect(sh, paint(SHADOW, 0.30 * st["a"] * (1 - 0.5 * z), blur=10 + 26 * z))
    cv.save()
    cv.translate(cx + 5 * jig, cy)
    cv.rotate(1.4 * jig)
    cv.scale(st["s"], st["s"])
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(st["a"])
    cv.drawImage(LID, -LID_W / 2, -LID_H / 2, SAMP, p)
    cv.restore()


def draw_text_c(cv, s, x, y, size, rgb, a=1.0, role="inter_black", scale=1.0):
    if a <= 0 or scale <= 0.01:
        return
    f = FONT(role, size)
    w = f.measureText(s)
    cv.save()
    cv.translate(x, y)
    cv.scale(scale, scale)
    cv.drawString(s, -w / 2, size * 0.36, f, paint(rgb, a))
    cv.restore()


def draw_badge(cv, cy, n, k, a, gold=False):
    """k = pop progress (0..1+), n = count."""
    if a <= 0:
        return
    s = back_out(k, 2.4)
    cv.save()
    cv.translate(BADGE_CX, cy)
    cv.scale(s, s)
    w = BADGE_X1 - BADGE_X0
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 + 6, -50 + 12, w / 2 + 6, 50 + 12), 50, 50), paint(SHADOW, 0.28 * a, blur=9))
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(a)
    cv.drawImage(PILL_GOLD if gold else PILL, -w / 2, -50, SAMP, p)
    fn = FONT("inter_black", 66)
    digit = str(n)
    dc = GREEN_T if n > 0 else (150, 132, 186)
    if gold:
        dc = PLUM
    cv.drawString(digit, -w / 2 + 26, 22, fn, paint(dc, a))
    fr = FONT("inter_black", 31)
    cv.drawString("RIGHT", -w / 2 + 86, 12, fr, paint(PLUM if n > 0 or gold else PLUM_SOFT, a))
    fs = FONT("inter_black", 21)
    cv.drawString("SPOT" if n == 1 else "SPOTS", -w / 2 + 88, 37, fs, paint(PLUM_SOFT if not gold else PLUM, a))
    cv.restore()


def sparkle(cv, x, y, r, a):
    if a <= 0 or r <= 0:
        return
    w = r * 0.2
    pts = [(0, -r), (w, -w), (r, 0), (w, w), (0, r), (-w, w), (-r, 0), (-w, -w)]
    pth = poly([(x + px, y + py) for px, py in pts])
    cv.drawPath(pth, paint((255, 176, 40), 0.75 * a, blur=r * 0.3))
    cv.drawPath(pth, paint((255, 248, 220), a))


def status(t):
    """(text, number or None, pop time) for the line under the rows."""
    if t < F_T[0]:
        return None
    for k in range(3, -1, -1):
        if t >= bt(LOCKB):
            break
        if t >= F_T[k]:
            return (f"IN THE RIGHT SPOT", CLUES[k][1], F_T[k])
    if t < REVEAL:
        return ("LOCK IN YOUR ORDER", None, bt(LOCKB))
    return ("DID YOU GET IT?", None, REVEAL + 0.35)


def draw_status(cv, t):
    st = status(t)
    if st is None:
        return
    txt, n, t0 = st
    if t < t0:
        return
    k = back_out((t - t0) / 0.28, 2.2)
    a = clamp01((t - t0) / 0.08)
    if txt == "DID YOU GET IT?":
        a *= clamp01((bt(31.0) - t) / 0.3)
    y = 1388
    size = 70
    cv.save()
    cv.translate(540, y)
    cv.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k)
    if n is None:
        draw_text_c(cv, txt, 0, 0, size, PLUM, a)
    else:
        f = FONT("inter_black", size)
        fn = FONT("inter_black", size * 1.12)
        dn = str(n)
        wn = fn.measureText(dn)
        wt = f.measureText(" " + txt)
        x0 = -(wn + wt) / 2
        cv.drawString(dn, x0, size * 0.38, fn, paint(GREEN_T if n > 0 else POP_PINK, a))
        cv.drawString(" " + txt, x0 + wn, size * 0.36, f, paint(PLUM, a))
    cv.restore()


def draw_countdown(cv, t):
    if not (bt(LOCKB) - 0.1 <= t < REVEAL + 0.25):
        return
    a = clamp01((t - bt(LOCKB) + 0.1) / 0.15) * clamp01((REVEAL + 0.25 - t) / 0.2)
    cx, cy = BADGE_CX, HID_Y
    k_in = back_out((t - bt(LOCKB) + 0.1) / 0.3)
    cv.save()
    cv.translate(cx, cy)
    cv.scale(k_in, k_in)
    cv.drawCircle(7, 13, 60, paint(SHADOW, 0.28 * a, blur=9))
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(a)
    cv.drawImage(DISC, -62, -62, SAMP, p)
    frac = clamp01((REVEAL - t) / (REVEAL - bt(LOCKB)))
    r = 47
    cv.drawCircle(0, 0, r, paint((222, 210, 240), a, stroke=11))
    if frac > 0:
        arc = skia.Path()
        arc.addArc(skia.Rect(-r, -r, r, r), -90, 360 * frac)
        cv.drawPath(arc, paint(POP_PINK, a, stroke=11))
    n = 5 - int(clamp01((t - bt(LOCKB)) / (REVEAL - bt(LOCKB))) * 5 - 1e-6)
    n = max(1, min(5, n))
    tn = bt(COUNTB[5 - n])
    kk = back_out((t - tn) / 0.22, 2.6)
    draw_text_c(cv, str(n), 0, 0, 56, PLUM, a, scale=0.6 + 0.4 * kk)
    cv.restore()


def frame(t):
    t = t % END
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    # camera: a slow breathing push-in, periodic over the loop (4 cycles)
    z = 1 + 0.007 * (1 - math.cos(2 * math.pi * t / (END / 4)))
    cv.save()
    cv.translate(*ZOOM_C)
    cv.scale(z, z)
    cv.translate(-ZOOM_C[0], -ZOOM_C[1])
    cv.drawImage(BASE_IMG, 0, 0)
    # hidden candies (only while the lid is off the table, so nothing leaks)
    ls = lid_state(t)
    if ls["z"] > 0.001 or ls["a"] < 0.999:
        for i, k in enumerate(HIDDEN):
            s, d = hidden_hop(i, t)
            draw_candy(cv, k, CX[i], HID_Y, s=s, z=0.25 * (s - 1))
    draw_lid(cv, ls)
    # guess rows: landed candies first, falling ones on top
    falling = []
    for r, (g, n) in enumerate(CLUES):
        for i, k in enumerate(g):
            st = guess_state(r, i, t)
            if st is None:
                continue
            if st["z"] > 0:
                falling.append((st["z"], k, CX[i], ROW_Y[r], st))
            else:
                draw_candy(cv, k, CX[i], ROW_Y[r], s=st["s"], a=st["a"])
    # badges
    for r, (g, n) in enumerate(CLUES):
        if t >= F_T[r]:
            a = clamp01((t - F_T[r]) / 0.06) * clamp01((bt(POPB) + 0.4 + 0.08 * r - t) / 0.2)
            draw_badge(cv, ROW_Y[r], n, (t - F_T[r]) / 0.32, a)
    # the answer badge and sparkles
    if t >= REVEAL + 0.2:
        a = clamp01((t - REVEAL - 0.2) / 0.06) * clamp01((bt(30.9) - t) / 0.25)
        draw_badge(cv, HID_Y, 5, (t - REVEAL - 0.2) / 0.32, a, gold=True)
    for i in range(5):
        d = t - (REVEAL + 0.16 + 0.09 * i)                   # the candy's hop
        if 0 <= d < 0.4:                                     # a burst ring
            u = d / 0.4
            cv.drawCircle(CX[i], HID_Y, 46 + 50 * ease(u), paint((255, 255, 255), 0.85 * (1 - u), stroke=7 * (1 - u) + 1))
        if 0 <= d < 0.8:
            u = d / 0.8
            for j, (ox, oy, rr) in enumerate(((-50, -48, 30), (52, -34, 21), (34, 52, 16), (-44, 40, 13))):
                sparkle(cv, CX[i] + ox * (0.8 + 0.45 * u), HID_Y + oy * (0.8 + 0.45 * u), rr * math.sin(math.pi * u), 1.0)
    draw_countdown(cv, t)
    draw_status(cv, t)
    for zz, k, x, y, st in sorted(falling, key=lambda q: q[0]):
        draw_candy(cv, k, x, y, s=st["s"], z=st["z"], a=st["a"])
    cv.restore()
    cv.drawImage(ICON, 0, 0)
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    return np.ascontiguousarray(arr[..., :3])


def render_range(path, f0, f1):
    import kit
    w = kit.Writer(path, crf=16)
    for f in range(f0, f1):
        w.write(frame(f / FPS))
    w.close()


if __name__ == "__main__":
    from PIL import Image
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if cmd == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.5, 1.0, STAKES + 0.3, F_T[1] + 0.3, F_T[2] + 0.3,
                                                  F_T[3] + 0.4, bt(21), REVEAL + 0.12, REVEAL + 0.6, bt(30.4),
                                                  bt(31.0), bt(31.5), END - 1 / FPS]
        ims = [Image.fromarray(frame(t)).resize((270, 480), Image.LANCZOS) for t in ts]
        cols = 7
        sheet = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)), (255, 255, 255))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(os.path.join(HERE, "stills.jpg"), quality=88)
        print("stills.jpg", [round(t, 2) for t in ts], "END", round(END, 3), "NF", NF)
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
                        os.path.join(HERE, "v061.silent.mp4")], check=True)
        print("v061.silent.mp4", NF, "frames")
