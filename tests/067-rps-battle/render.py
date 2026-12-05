"""067 TREND #7 "Who wins?" (made 5 Dec 2026 for Mon 7 Dec 02:55 Berlin = Sun Dec 6, 8:55 PM ET).

A rock-paper-scissors battle royale in PAPER CUT-OUT style: 16 rocks, 16 sheets of paper and 16 pairs of scissors, cut
from construction paper, charge across a teal sheet. Every touch flips the loser to the winner's team (sim.py, seed
245, a plain agent simulation). The rock team leads, gets wiped out to ONE piece, survives while scissors finish off
paper, then snowballs back and takes all 48. The last catch lands on beat 30 (14.06 s), the "?" of the hook flips into
a rock, and the cut-outs fly back to their corners = frame 0.

    python3 sim.py plan 245 && python3 render.py stills [t ...] | big t | part k n | concat n | seam
"""
import sys, os, math, json, subprocess, random
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import skia
from scipy import ndimage
from scipy.optimize import linear_sum_assignment
import brand as B

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/t067"
os.makedirs(SCR, exist_ok=True)
PL = json.load(open(os.path.join(HERE, "plan.json")))
W, H, FPS = 1080, 1920, 30
BPM = 128.0
BEAT = 60.0 / BPM
END = 32 * BEAT                                    # 15.0 s
NF = int(round(END * FPS))                         # 450
HZ = PL["HZ"]
N, R = PL["N"], PL["R"]
AX0, AX1, AY0, AY1 = PL["arena"]
ROCK, PAPER, SCIS = 0, 1, 2
POS = np.array(PL["pos"], np.float64)              # (S, N, 2)
VEL = np.array(PL["vel"], np.float64)
TYP = np.array(PL["typ"], np.int64)                # (S, N)
CNT = np.array(PL["counts"], np.int64)             # (S, 3)
S_LAST = len(POS) - 1
EVENTS = PL["events"]                              # (step, victim, old, new, attacker)
A = PL["analysis"]
T_ANS = 30 * BEAT                                  # the last catch lands on beat 30 (14.0625 s)
RATE = (EVENTS[-1][0] / HZ) / T_ANS                # sim seconds per video second (~1.0003): last catch on beat 30
T_FB0, T_FB1 = END - 0.47, END                     # the fly-back to the corners
FLIP = 0.22


def vt(step):
    return step / HZ / RATE


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(u):
    u = clamp01(u)
    return u * u * (3 - 2 * u)


def back_out(u, c=1.7):
    u = clamp01(u)
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# ---------------------------------------------------------------- palette (construction paper)
BASE = (27, 39, 66)            # dark navy sheet
BASE2 = (36, 52, 86)
TEAL = (52, 150, 142)          # the arena sheet
TEAL_DK = (40, 122, 116)
CREAM = (255, 246, 226)
WHITE = (255, 253, 247)
INK = (38, 33, 31)
RED = (226, 64, 52)
PENCIL = (232, 46, 46)
YELLOW = (246, 196, 64)
CORAL = (242, 122, 90)
SKY = (140, 204, 240)
STONE = (143, 149, 158)
STONE_DK = (112, 118, 128)
STONE_LT = (186, 192, 199)
STEEL = (214, 219, 226)
STEEL_DK = (140, 148, 160)
RULE = (138, 178, 226)
MARGIN = (226, 120, 120)
TEAM_COL = {ROCK: STONE, PAPER: WHITE, SCIS: RED}

F_BLACK = skia.Typeface.MakeFromFile("/home/claude/kit/fonts/Unbounded-Black.ttf")
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
SS = 2.0                                            # sprites are drawn at 2x and scaled down


def col4(rgb, a=1.0):
    return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, clamp01(a))


def P(rgb, a=1.0, stroke=None, blur=0.0, cap="round"):
    p = skia.Paint(AntiAlias=True, Color4f=col4(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == "round" else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def img_from(arr):
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType)


# paper fibre: a tiling grey noise image used as an overlay shader on every paper surface
def _fibre(size=512, seed=7):
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.standard_normal((size, size)), 0.8) * 0.9
    n += ndimage.gaussian_filter(rng.standard_normal((size, size)), [0.6, 5.0]) * 2.2      # long fibres
    n += ndimage.gaussian_filter(rng.standard_normal((size, size)), [5.0, 0.6]) * 1.4
    flecks = (rng.random((size, size)) > 0.9985).astype(float)
    n -= ndimage.gaussian_filter(flecks, 0.7) * 25
    n = (n - n.min()) / (n.max() - n.min())
    g = (110 + 60 * n).astype(np.uint8)
    rgba = np.stack([g, g, g, np.full_like(g, 255)], -1)
    return img_from(rgba)


FIBRE = _fibre()


def fibre_paint(a=0.35):
    p = skia.Paint(AntiAlias=True)
    p.setShader(FIBRE.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, SAMP))
    p.setBlendMode(skia.BlendMode.kOverlay)
    p.setAlphaf(a)
    return p


def paper_fill(cv, path, rgb, tex=0.35):
    """a construction-paper surface: flat colour + fibre texture (overlay) clipped to the shape."""
    cv.drawPath(path, P(rgb))
    cv.save()
    cv.clipPath(path, skia.ClipOp.kIntersect, True)
    cv.drawPaint(fibre_paint(tex))
    cv.restore()


def shadow(cv, path, dx=6, dy=8, blur=5, a=0.42):
    cv.save()
    cv.translate(dx, dy)
    cv.drawPath(path, P((0, 0, 0), a, blur=blur))
    cv.restore()


def torn_rect(x0, y0, x1, y1, seed=0, amp=4.0, step=9.0):
    """a rectangle whose edges are hand-torn (jagged, slightly wavy)."""
    rnd = random.Random(seed)
    pts = []

    def edge(ax, ay, bx, by):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / step))
        nx, ny = -(by - ay) / L, (bx - ax) / L
        ph = rnd.uniform(0, 6.28)
        for i in range(n):
            u = i / n
            w = amp * (0.6 * math.sin(u * L / 37 + ph) + rnd.uniform(-0.7, 0.7))
            pts.append((ax + (bx - ax) * u + nx * w, ay + (by - ay) * u + ny * w))
    edge(x0, y0, x1, y0)
    edge(x1, y0, x1, y1)
    edge(x1, y1, x0, y1)
    edge(x0, y1, x0, y0)
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def blob(cx, cy, r, n=9, jit=0.16, seed=0):
    """a lumpy rounded blob (rock outline), smoothed with quadratic curves through edge midpoints."""
    rnd = random.Random(seed)
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.15, 0.15)
        rr = r * (1 + rnd.uniform(-jit, jit))
        pts.append((cx + rr * math.cos(a), cy + rr * 0.92 * math.sin(a)))
    p = skia.Path()
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    p.moveTo(*mid(pts[-1], pts[0]))
    for k in range(n):
        p.quadTo(*pts[k], *mid(pts[k], pts[(k + 1) % n]))
    p.close()
    return p


# ---------------------------------------------------------------- piece sprites (drawn at SS x, centred)
SPR = 128                                             # sprite canvas (1x px); content ~84 px


def _surface():
    s = skia.Surface(int(SPR * SS), int(SPR * SS))
    cv = s.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    cv.scale(SS, SS)
    cv.translate(SPR / 2, SPR / 2)
    return s, cv


def _finish(s):
    return s.makeImageSnapshot()


def rock_paths(v):
    body = blob(0, 0, 33, n=9, jit=0.15, seed=11 + v * 7)
    f1 = blob(-9 + 4 * v, 9 - 3 * v, 13, n=7, jit=0.2, seed=40 + v)
    f2 = blob(12 - 3 * v, -2 + 4 * v, 9, n=6, jit=0.25, seed=60 + v)
    hl = blob(-12, -14, 8, n=6, jit=0.25, seed=80 + v)
    return body, f1, f2, hl


def rock_sprite(v, silhouette=False):
    s, cv = _surface()
    body, f1, f2, hl = rock_paths(v)
    if silhouette:
        cv.drawPath(body, P((0, 0, 0)))
        cv.drawPath(body, P((0, 0, 0), stroke=10))
        return _finish(s)
    cv.drawPath(body, P(WHITE, stroke=10))                  # the white edge of a cut-out sticker
    paper_fill(cv, body, STONE, 0.5)
    for f, c in ((f1, STONE_DK), (f2, STONE_DK), (hl, STONE_LT)):
        shadow(cv, f, 1.5, 2.0, 1.5, 0.35)
        paper_fill(cv, f, c, 0.5)
    return _finish(s)


def paper_path():
    p = skia.Path()
    w, h, c = 25, 32, 11
    p.moveTo(-w, -h)
    p.lineTo(w - c, -h)
    p.lineTo(w, -h + c)
    p.lineTo(w, h)
    p.lineTo(-w, h)
    p.close()
    return p


def paper_sprite(v, silhouette=False):
    s, cv = _surface()
    body = paper_path()
    if silhouette:
        cv.drawPath(body, P((0, 0, 0)))
        cv.drawPath(body, P((0, 0, 0), stroke=3))
        return _finish(s)
    paper_fill(cv, body, WHITE, 0.3)
    cv.save()
    cv.clipPath(body, skia.ClipOp.kIntersect, True)
    for k in range(5 if v == 0 else 4):
        y = -18 + k * (10 if v == 0 else 12)
        cv.drawLine(-25, y, 25, y, P(RULE, 0.95, stroke=1.8))
    cv.drawLine(-15, -32, -15, 32, P(MARGIN, 0.95, stroke=1.8))
    cv.restore()
    fold = skia.Path()
    fold.moveTo(14, -32)
    fold.lineTo(14, -21)
    fold.lineTo(25, -21)
    fold.close()
    shadow(cv, fold, -1.5, 1.5, 1.2, 0.3)
    paper_fill(cv, fold, (226, 221, 210), 0.3)
    cv.drawPath(body, P((150, 146, 136), 0.9, stroke=1.4))
    return _finish(s)


def scissors_paths(op):
    """op = half opening angle (deg). The tips point to +x; the pivot is at x=-2."""
    parts = []
    for sgn in (-1, 1):
        m = skia.Matrix()
        m.setRotate(sgn * op, -2, 0)
        blade = skia.Path()
        blade.moveTo(-6, sgn * 1.0)
        blade.cubicTo(10, sgn * -6.5, 30, sgn * -5.5, 43, sgn * 1.5)
        blade.cubicTo(28, sgn * 4.5, 10, sgn * 5.5, -6, sgn * 6.5)
        blade.close()
        blade.transform(m)
        ring = skia.Path()
        ring.addOval(skia.Rect.MakeXYWH(-39, sgn * 4 - 10 + sgn * 3, 22, 20))
        hole = skia.Path()
        hole.addOval(skia.Rect.MakeXYWH(-34, sgn * 4 - 5.5 + sgn * 3, 12, 11))
        ring = skia.Op(ring, hole, skia.PathOp.kDifference_PathOp)
        neck = skia.Path()
        neck.moveTo(-19, sgn * 4)
        neck.lineTo(-4, sgn * -1)
        neck.lineTo(-4, sgn * 5)
        neck.lineTo(-19, sgn * 11)
        neck.close()
        handle = skia.Op(ring, neck, skia.PathOp.kUnion_PathOp)
        mh = skia.Matrix()
        mh.setRotate(-sgn * op, -2, 0)
        handle.transform(mh)
        parts.append((blade, handle))
    return parts


N_OPEN = 8
OPEN_MAX = 24.0


def scissors_sprite(k, silhouette=False):
    op = OPEN_MAX * k / (N_OPEN - 1)
    s, cv = _surface()
    parts = scissors_paths(op)
    if silhouette:
        for bl, ha in parts:
            for pth in (bl, ha):
                cv.drawPath(pth, P((0, 0, 0)))
                cv.drawPath(pth, P((0, 0, 0), stroke=9))
        return _finish(s)
    for bl, ha in parts:
        for pth in (bl, ha):
            cv.drawPath(pth, P(WHITE, stroke=9))
    for i, (bl, ha) in enumerate(parts):
        if i == 1:
            shadow(cv, bl, 1.2, 1.8, 1.2, 0.35)
            shadow(cv, ha, 1.2, 1.8, 1.2, 0.35)
        paper_fill(cv, ha, RED, 0.45)
        paper_fill(cv, bl, STEEL, 0.4)
        cv.drawPath(bl, P(STEEL_DK, 0.9, stroke=1.3))
    cv.drawCircle(-2, 0, 3.4, P((70, 74, 84)))
    cv.drawCircle(-2.6, -0.6, 1.2, P((200, 205, 212)))
    return _finish(s)


ROCKS = [rock_sprite(v) for v in range(3)]
ROCKS_SH = [rock_sprite(v, True) for v in range(3)]
PAPERS = [paper_sprite(v) for v in range(2)]
PAPERS_SH = [paper_sprite(v, True) for v in range(2)]
SCISS = [scissors_sprite(k) for k in range(N_OPEN)]
SCISS_SH = [scissors_sprite(k, True) for k in range(N_OPEN)]


def sprite_for(typ, j, t):
    if typ == ROCK:
        return ROCKS[j % 3], ROCKS_SH[j % 3]
    if typ == PAPER:
        return PAPERS[j % 2], PAPERS_SH[j % 2]
    k = snip_index(t)
    return SCISS[k], SCISS_SH[k]


def snip_index(t):
    """the scissors snip shut on every beat (and open between), all in time with the music."""
    ph = (t / BEAT) % 1.0
    o = 0.5 - 0.5 * math.cos(2 * math.pi * min(1.0, ph / 0.8)) if ph < 0.8 else 0.0
    o = min(1.0, o * 1.25)
    return int(round(o * (N_OPEN - 1)))


def draw_piece(cv, spr, sh, x, y, deg, sx=1.0, s=1.0, lift=0.0, a=1.0):
    """shadow (fixed light, offset grows with lift) + sprite."""
    w = SPR
    dst = skia.Rect.MakeXYWH(-w / 2, -w / 2, w, w)
    off = 1.0 + 1.6 * lift
    cv.save()
    cv.translate(x + 5 * off, y + 7 * off)
    cv.rotate(deg)
    cv.scale(sx * s, s)
    pa = skia.Paint(Alphaf=0.30 * a, AntiAlias=True)
    pa.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.5 + 3 * lift))
    pa.setColorFilter(skia.ColorFilters.Blend(skia.ColorBLACK, skia.BlendMode.kSrcIn))
    cv.drawImageRect(sh, dst, SAMP, pa)
    cv.restore()
    cv.save()
    cv.translate(x, y)
    cv.rotate(deg)
    cv.scale(sx * s, s)
    p = skia.Paint(Alphaf=a) if a < 1 else None
    cv.drawImageRect(spr, dst, SAMP, p)
    cv.restore()


# ---------------------------------------------------------------- static background
def base_image():
    rng = np.random.default_rng(67)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(BASE, np.float32)
    g = 1.0 + 0.16 * np.exp(-(((yy - 900) / 900) ** 2 + ((xx - 540) / 700) ** 2))
    vig = 1.0 - 0.35 * np.clip(np.hypot((xx - 540) / 640, (yy - 960) / 1100) - 0.55, 0, 1) ** 1.2
    img = base[None, None, :] * (g * vig)[..., None]
    img = np.clip(img, 0, 255).astype(np.uint8)
    rgba = np.concatenate([img, np.full((H, W, 1), 255, np.uint8)], -1)
    return img_from(rgba)


ARENA = torn_rect(AX0 - 14, AY0 - 14, AX1 + 14, AY1 + 14, seed=5, amp=3.5)
ARENA_CORE = torn_rect(AX0 - 18, AY0 - 18, AX1 + 18, AY1 + 18, seed=6, amp=4.5)


def back_layer():
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.drawImage(base_image(), 0, 0)
    cv.drawPaint(fibre_paint(0.30))
    # a second, lighter navy strip torn across behind the hook and the tags (layering)
    strip = torn_rect(-40, 186, W + 40, 640, seed=2, amp=5)
    m = skia.Matrix()
    m.setRotate(-2.0, 540, 410)
    strip.transform(m)
    shadow(cv, strip, 0, 8, 9, 0.35)
    paper_fill(cv, strip, BASE2, 0.35)
    # the arena: a teal sheet torn out by hand (white torn core under its edge), lying on the navy
    shadow(cv, ARENA_CORE, 7, 10, 10, 0.5)
    paper_fill(cv, ARENA_CORE, (236, 240, 236), 0.4)
    paper_fill(cv, ARENA, TEAL, 0.45)
    # three home corners: faint pencil rings where each team starts
    cx = (AX0 + AX1) / 2
    for (x, y) in ((AX0 + 175, AY0 + 175), (AX1 - 175, AY0 + 175), (cx, AY1 - 165)):
        cv.drawCircle(x, y, 150, P(TEAL_DK, 0.55, stroke=5))
    return surf.makeImageSnapshot()


BACK = back_layer()


# ---------------------------------------------------------------- hook letters (cut out of construction paper)
HOOK_SIZE = 138
HOOK = [("WHO", 96, 352), ("WINS?", 96, 500)]
LETTER_COLS = [YELLOW, CORAL, CREAM, SKY, YELLOW, CORAL, CREAM, RED]
HOOK_FONT = skia.Font(F_BLACK, HOOK_SIZE)


def make_letters():
    out = []
    rnd = random.Random(3)
    k = 0
    for word, x0, base in HOOK:
        glyphs = HOOK_FONT.textToGlyphs(word)
        widths = HOOK_FONT.getWidths(glyphs)
        x = x0
        for ch, g, w in zip(word, glyphs, widths):
            path = skia.Op(HOOK_FONT.getPath(g), skia.Path(), skia.PathOp.kUnion_PathOp)   # no inner overlaps
            b = path.getBounds()
            cx, cy = b.centerX(), b.centerY()
            m = skia.Matrix()
            m.setTranslate(-cx, -cy)
            path.transform(m)
            colr = LETTER_COLS[k % len(LETTER_COLS)]
            out.append(dict(ch=ch, path=path, x=x + cx, y=base + cy, rot=rnd.uniform(-6, 6), col=colr,
                            ph=rnd.uniform(0, 6.28), q=(ch == "?")))
            x += w - 6
            k += 1
    return out


LETTERS = make_letters()


def letter_sprite(L):
    b = L["path"].getBounds()
    pad = 30
    w, h = int(b.width() + 2 * pad), int(b.height() + 2 * pad)
    s = skia.Surface(int(w * SS), int(h * SS))
    cv = s.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    cv.scale(SS, SS)
    cv.translate(w / 2, h / 2)
    paper_fill(cv, L["path"], L["col"], 0.5)
    # the cut edge catches the light on one side
    cv.save()
    cv.clipPath(L["path"], skia.ClipOp.kIntersect, True)
    cv.translate(2.5, 3)
    cv.drawPath(L["path"], P((0, 0, 0), 0.16, stroke=4))
    cv.restore()
    sh = skia.Surface(int(w * SS), int(h * SS))
    c2 = sh.getCanvas()
    c2.clear(skia.ColorTRANSPARENT)
    c2.scale(SS, SS)
    c2.translate(w / 2, h / 2)
    c2.drawPath(L["path"], P((0, 0, 0)))
    return s.makeImageSnapshot(), sh.makeImageSnapshot(), w, h


for L in LETTERS:
    L["img"], L["sh"], L["w"], L["h"] = letter_sprite(L)


def draw_letter(cv, L, t, sx=1.0, alt=None):
    bob = 4 * math.sin(2 * math.pi * 2 * t / END + L["ph"])           # 2 bobs per loop (periodic)
    rot = L["rot"] + 1.5 * math.sin(2 * math.pi * 3 * t / END + L["ph"])
    x, y = L["x"], L["y"] + bob
    w, h = L["w"], L["h"]
    dst = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    cv.save()
    cv.translate(x + 7, y + 10)
    cv.rotate(rot)
    cv.scale(sx, 1)
    pa = skia.Paint(Alphaf=0.45, AntiAlias=True)
    pa.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5))
    cv.drawImageRect(L["sh"], dst, SAMP, pa)
    cv.restore()
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.scale(sx, 1)
    if alt is None:
        cv.drawImageRect(L["img"], dst, SAMP)
    else:
        alt(cv)
    cv.restore()


# ---------------------------------------------------------------- counter tags
TAG_W, TAG_H = 250, 112
TAG_Y = 582
TAG_X = [235.0, 510.0, 785.0]
TAG_ROT = [-2.2, 1.4, -1.2]
TEAM_ORDER = [ROCK, PAPER, SCIS]
NUM_FONT = skia.Font(F_BLACK, 74)


def tag_sprite(i):
    s = skia.Surface(int((TAG_W + 60) * SS), int((TAG_H + 60) * SS))
    cv = s.getCanvas()
    cv.clear(skia.ColorTRANSPARENT)
    cv.scale(SS, SS)
    cv.translate((TAG_W + 60) / 2, (TAG_H + 60) / 2)
    body = torn_rect(-TAG_W / 2, -TAG_H / 2, TAG_W / 2, TAG_H / 2, seed=20 + i, amp=2.6, step=8)
    paper_fill(cv, body, CREAM, 0.45)
    return s.makeImageSnapshot()


TAGS = [tag_sprite(i) for i in range(3)]


def draw_tag(cv, i, t, count, lead, dim, pulse, flip_sx=1.0, shown=None):
    team = TEAM_ORDER[i]
    x, y = TAG_X[i], TAG_Y - 10 * lead
    s = 1.0 + 0.07 * lead + pulse
    w, h = TAG_W + 60, TAG_H + 60
    dst = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    cv.save()
    cv.translate(x + 6 + 4 * lead, y + 9 + 5 * lead)
    cv.rotate(TAG_ROT[i])
    cv.scale(s * flip_sx, s)
    cv.drawRect(skia.Rect.MakeXYWH(-TAG_W / 2, -TAG_H / 2, TAG_W, TAG_H), P((0, 0, 0), 0.4, blur=6 + 3 * lead))
    cv.restore()
    cv.save()
    cv.translate(x, y)
    cv.rotate(TAG_ROT[i])
    cv.scale(s * flip_sx, s)
    cv.drawImageRect(TAGS[i], dst, SAMP, skia.Paint(Alphaf=1.0 - 0.0 * dim))
    spr, sh = sprite_for(team, i, t if team == SCIS else 0.0)
    ang = {ROCK: 0, PAPER: -6, SCIS: -30}[team]
    draw_piece(cv, spr, sh, -TAG_W / 2 + 62, 0, ang, s=1.05, a=1.0 - 0.55 * dim)
    txt = str(count if shown is None else shown)
    tw = NUM_FONT.measureText(txt)
    cv.drawString(txt, 46 - tw / 2 + 18, 27, NUM_FONT, P(INK, 1.0 - 0.55 * dim))
    cv.restore()


# ---------------------------------------------------------------- red pencil marks
def pencil_loop(cv, cx, cy, rx, ry, p, seed=0, w=5.0, a=1.0, rot=0.0):
    if p <= 0 or a <= 0:
        return
    rnd = random.Random(seed)
    ph = rnd.uniform(0, 6.28)
    pth = skia.Path()
    n = 80
    turns = 1.15
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(int(n * p) + 1):
        an = ph + 2 * math.pi * turns * i / n
        k = 1 + 0.06 * math.sin(an * 2 + seed) + 0.05 * i / n
        dx, dy = rx * k * math.cos(an), ry * k * math.sin(an)
        x, y = cx + dx * cr - dy * sr, cy + dx * sr + dy * cr
        (pth.moveTo if i == 0 else pth.lineTo)(x, y)
    cv.drawPath(pth, P(PENCIL, 0.95 * a, stroke=w))


def pencil_x(cv, cx, cy, r, p, seed=0, w=7.0, a=1.0):
    if p <= 0 or a <= 0:
        return
    rnd = random.Random(seed)
    for k, (sx, sy, ex, ey) in enumerate(((-1, -0.8, 1, 0.85), (1, -0.9, -1, 0.8))):
        q = clamp01(p * 2 - k)
        if q <= 0:
            continue
        pth = skia.Path()
        pth.moveTo(cx + sx * r + rnd.uniform(-4, 4), cy + sy * r)
        mx, my = cx + rnd.uniform(-6, 6), cy + rnd.uniform(-6, 6)
        x1 = cx + sx * r + (ex * r - sx * r) * q
        y1 = cy + sy * r + (ey * r - sy * r) * q
        pth.quadTo(mx, my, x1, y1)
        cv.drawPath(pth, P(PENCIL, 0.95 * a, stroke=w))


# ---------------------------------------------------------------- state at video time t
EV_BY = {}
for (st, j, old, new, att) in EVENTS:
    EV_BY.setdefault(j, []).append((vt(st), old, new, att))


def smooth_series(sig, tau_steps):
    out = np.empty_like(sig)
    a = 1.0 / tau_steps
    out[0] = sig[0]
    for i in range(1, len(sig)):
        out[i] = out[i - 1] + (sig[i] - out[i - 1]) * a
    return out


# headings (for the scissors) and tilt (rock, paper), smoothed over ~0.12 s
_hd = np.unwrap(np.arctan2(VEL[..., 1], VEL[..., 0]), axis=0)
HEAD = np.degrees(smooth_series(_hd, 7))
TILT = smooth_series(np.clip(VEL[..., 0] / 235.0, -1.2, 1.2), 9) * 13.0
ANG0 = np.array(PL["ang0"])


def style_angle(typ, j, si):
    if typ == SCIS:
        return HEAD[si, j]
    return ANG0[j] + TILT[si, j] + (0 if typ == ROCK else -4)


def sim_index(t):
    s = min(t, T_ANS) * RATE * HZ
    return min(s, S_LAST)


def raw_state(t):
    """positions, displayed types, angles, flip (sx, lift) for every piece at video time t <= T_FB0."""
    si = sim_index(t)
    i0 = int(math.floor(si + 1e-6))
    i1 = min(i0 + 1, S_LAST)
    f = si - i0
    pos = POS[i0] * (1 - f) + POS[i1] * f
    if t > T_ANS:                                   # after the last catch: glide to a stop
        tau = 0.16
        dt = t - T_ANS
        ia = int(round(sim_index(T_ANS)))
        pos = POS[ia] + VEL[ia] * tau * (1 - math.exp(-dt / tau)) * 0.6
    typ = TYP[i0].copy()
    sx = np.ones(N)
    lift = np.zeros(N)
    ang = np.zeros(N)
    for j in range(N):
        a_new = style_angle(typ[j], j, i0)
        ang[j] = a_new
        for (te, old, new, att) in EV_BY.get(j, ()):
            if te - 1e-6 <= t < te + FLIP:
                u = (t - te) / FLIP
                sx[j] = abs(math.cos(math.pi * u))
                lift[j] = math.sin(math.pi * u)
                if u < 0.5:
                    typ[j] = old
                a_old = style_angle(old, j, i0)
                d = (a_new - a_old + 180) % 360 - 180
                ang[j] = a_old + d * ease(u)
                break
    return pos, typ, ang, sx, lift


# fly-back assignment: where each piece goes for frame 0
_P_END = raw_state(T_FB0)[0]
_P0 = POS[0]
_cost = np.linalg.norm(_P_END[:, None, :] - _P0[None, :, :], axis=-1)
_rows, SLOT = linear_sum_assignment(_cost)
_ANG_END = raw_state(T_FB0)[2]
_ANG0 = np.array([style_angle(TYP[0, s], s, 0) for s in range(N)])
_V0 = VEL[0]
_STAG = np.random.default_rng(67).random(N)
PIECE_S = 1.1                                       # cut-outs drawn 10% larger than their collision disc


def state(t):
    if t < T_FB0:
        return raw_state(t)
    # Hermite flight from the stopped end state to the frame-0 state (arriving with frame 0's velocity)
    D = T_FB1 - T_FB0
    u = clamp01((t - T_FB0) / D)
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    p0 = _P_END
    p1 = _P0[SLOT]
    m1 = _V0[SLOT] * D
    pos = h00 * p0 + h01 * p1 + h11 * m1 + h10 * np.zeros_like(p0)
    typ = np.where(np.clip((u - 0.18 - 0.22 * _STAG) / 0.42, 0, 1) < 0.5, ROCK, TYP[0][SLOT])
    fu = np.clip((u - 0.18 - 0.22 * _STAG) / 0.42, 0, 1)            # staggered flips, like a hand shuffling cards
    sx = np.abs(np.cos(np.pi * fu))
    lift = np.sin(np.pi * fu) * 1.2
    a1 = _ANG0[SLOT]
    d = (a1 - _ANG_END + 180) % 360 - 180
    ang = _ANG_END + d * ease(u)
    return pos, typ, ang, sx, lift


def u_fb(t, j):
    u = clamp01((t - T_FB0) / (T_FB1 - T_FB0))
    return clamp01((u - 0.18 - 0.22 * _STAG[j]) / 0.42)


def counts_at(t):
    if t >= T_FB0 + 0.2:
        return np.array([16, 16, 16]), True
    si = int(math.floor(sim_index(t) + 1e-6))
    return CNT[si], False


# the lone rock: the only rock from 7.52 s to 9.62 s
ROCK1 = [i for i in range(len(CNT)) if vt(i) > 6.5 and CNT[i, 0] == 1]
T_LONE0, T_LONE1 = vt(ROCK1[0]), vt(ROCK1[-1] + 1)
T_PAPER0 = vt(next(i for i in range(len(CNT)) if CNT[i, 1] == 0))
LONE_J = int(np.where(TYP[ROCK1[0]] == ROCK)[0][0])


def lead_weights(t):
    """smoothed 'who is ahead' weight per team (lifts that team's tag)."""
    out = np.zeros(3)
    for k in range(10):
        tt = t - k * 0.03
        if tt < 0:
            tt += END
        c, _ = counts_at(tt)
        srt = np.sort(c)
        if srt[-1] - srt[-2] >= 2:
            out[int(np.argmax(c))] += 0.1
    return out


def pulse_at(t, team):
    """a short pulse on the team's number after its count changes."""
    if t >= T_FB0:
        return 0.0
    p = 0.0
    for (te, old, new, att) in RECENT:
        if 0 <= t - te < 0.18 and (old == team or new == team):
            p = max(p, 0.06 * (1 - (t - te) / 0.18))
    return p


RECENT = [(vt(st), old, new, att) for (st, j, old, new, att) in EVENTS]


def poof(cv, t):
    """paper bits that fly off at every catch, in the winner's colour."""
    for (st, j, old, new, att) in EVENTS:
        te = vt(st)
        s = t - te
        if not (0 <= s < 0.32):
            continue
        si = min(st, S_LAST)
        x, y = POS[si, j]
        rnd = random.Random(st * 131 + j)
        u = s / 0.32
        for k in range(5):
            an = rnd.uniform(0, 6.28)
            d = 26 + 34 * ease(u) + rnd.uniform(0, 8)
            px_, py_ = x + d * math.cos(an), y + d * math.sin(an)
            sz = 7 * (1 - u) + 2
            pth = skia.Path()
            r0 = an + u * 6
            for q in range(3):
                aa = r0 + q * 2.1
                (pth.moveTo if q == 0 else pth.lineTo)(px_ + sz * math.cos(aa), py_ + sz * math.sin(aa))
            pth.close()
            cv.drawPath(pth, P(TEAM_COL[new] if new != PAPER else WHITE, 0.95 * (1 - u ** 2)))


# ---------------------------------------------------------------- the hook's "?" and the answer
Q = [L for L in LETTERS if L["q"]][0]


def answer_rock(cv):
    """the winner sits in the '?' slot: a big rock cut-out on a yellow paper starburst."""
    star = skia.Path()
    n = 14
    for k in range(2 * n):
        rr = 74 if k % 2 == 0 else 54
        an = math.pi * k / n
        (star.moveTo if k == 0 else star.lineTo)(rr * math.cos(an), rr * math.sin(an))
    star.close()
    cv.save()
    cv.rotate(8)
    shadow(cv, star, 4, 6, 4, 0.4)
    paper_fill(cv, star, YELLOW, 0.5)
    cv.restore()
    cv.save()
    cv.scale(1.5, 1.5)
    draw_piece(cv, ROCKS[0], ROCKS_SH[0], 0, 0, -8)
    cv.restore()


def draw_hook(cv, t):
    for L in LETTERS:
        if not L["q"]:
            draw_letter(cv, L, t)
    # the "?" flips into the winner at the last catch and back to "?" in the fly-back
    t_in, t_out = T_ANS, T_FB0 + 0.12
    if t_in <= t < t_in + 0.2:
        u = (t - t_in) / 0.2
        draw_letter(cv, Q, t, sx=abs(math.cos(math.pi * u)), alt=None if u < 0.5 else answer_rock)
    elif t_in + 0.2 <= t < t_out:
        k = 1 + 0.12 * (1 - back_out((t - t_in - 0.2) / 0.25))
        draw_letter(cv, Q, t, sx=k, alt=answer_rock)
    elif t_out <= t < t_out + 0.2:
        u = (t - t_out) / 0.2
        draw_letter(cv, Q, t, sx=abs(math.cos(math.pi * u)), alt=answer_rock if u < 0.5 else None)
    else:
        ph = (t / BEAT) % 1.0
        draw_letter(cv, Q, t, sx=1 + 0.06 * math.exp(-ph * 6))


def frame(t):
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.drawImage(BACK, 0, 0)
    pos, typ, ang, sx, lift = state(t)
    # celebration: after the last catch every rock hops once, in a wave from the catch point
    hop = np.zeros(N)
    if T_ANS <= t < T_FB0:
        x0, y0 = POS[S_LAST, EVENTS[-1][1]]
        d = np.hypot(pos[:, 0] - x0, pos[:, 1] - y0)
        u = (t - T_ANS - d / 1600.0) / 0.26
        hop = np.where((u > 0) & (u < 1), np.sin(np.pi * np.clip(u, 0, 1)), 0.0)
    order = np.argsort(lift + hop)                      # lifted pieces on top
    for j in order:
        flipped = t >= T_FB0 and u_fb(t, j) >= 0.5                # past its flip: it is now slot SLOT[j]'s piece
        spr, sh = sprite_for(int(typ[j]), int(SLOT[j]) if flipped else j, t)
        draw_piece(cv, spr, sh, pos[j, 0], pos[j, 1], ang[j], sx=sx[j], s=PIECE_S * (1 + 0.22 * lift[j] + 0.2 * hop[j]),
                   lift=max(lift[j], hop[j]))
    if t < T_FB0:
        poof(cv, t)
    # the lone rock: a red pencil ring follows it while it is the last one
    fade_marks = 1 - ease((t - T_FB0) / 0.15) if t >= T_FB0 else 1.0
    if T_LONE0 <= t < T_LONE1 + 0.2:
        a = 1 - ease((t - T_LONE1) / 0.2) if t >= T_LONE1 else 1.0
        x, y = pos[LONE_J]
        pencil_loop(cv, x, y, 58, 54, ease((t - T_LONE0) / 0.3), seed=4, a=a, rot=(t - T_LONE0) * 40)
    # tags
    c, reset = counts_at(t)
    lw = lead_weights(t)
    for i, team in enumerate(TEAM_ORDER):
        dim = 0.0
        if team == PAPER and T_PAPER0 <= t < T_FB0 + 0.2:
            dim = ease((t - T_PAPER0) / 0.25)
        if team == SCIS and T_ANS <= t < T_FB0 + 0.2:
            dim = ease((t - T_ANS) / 0.25)
        fsx = 1.0
        if T_FB0 + 0.05 <= t < T_FB0 + 0.35:
            fsx = abs(math.cos(math.pi * (t - T_FB0 - 0.05) / 0.3))
        draw_tag(cv, i, t, int(c[team]), min(1.0, lw[team]), dim * (1 if fsx > 0 else 0), pulse_at(t, team), fsx)
    # pencil marks on the tags
    if T_LONE0 <= t < T_LONE1 + 0.2:
        a = 1 - ease((t - T_LONE1) / 0.2) if t >= T_LONE1 else 1.0
        pencil_loop(cv, TAG_X[0] + 62, TAG_Y, 52, 46, ease((t - T_LONE0) / 0.3), seed=9, w=4.5, a=a)
    if T_PAPER0 <= t:
        pencil_x(cv, TAG_X[1], TAG_Y - 2, 60, ease((t - T_PAPER0) / 0.3), seed=12, a=fade_marks)
    if T_ANS <= t:
        pencil_x(cv, TAG_X[2], TAG_Y - 2, 60, ease((t - T_ANS) / 0.3), seed=13, a=fade_marks)
        pencil_loop(cv, TAG_X[0], TAG_Y - 8, 150, 76, ease((t - T_ANS - 0.05) / 0.3), seed=15, w=5.5, a=fade_marks)
    draw_hook(cv, t)
    B.watermark(cv)
    return surf


def rgb_of(surf):
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


# ---------------------------------------------------------------- commands
def stills(ts, out):
    from PIL import Image, ImageDraw
    ims = [Image.fromarray(rgb_of(frame(t))) for t in ts]
    tw, th = 360, 640
    cols = min(len(ims), 6)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 6), rows * (th + 30)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(ts, ims)):
        x, y = (i % cols) * (tw + 6), (i // cols) * (th + 30)
        sheet.paste(im.resize((tw, th)), (x, y))
        d.text((x + 6, y + th + 8), f"{t:.2f}s", fill=(0, 0, 0))
    sheet.save(out, quality=90)
    return ims


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if cmd == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [0, 0.8, 2.0, 4.0, 6.0, 7.2, 8.0, 9.2, 11.5, 14.08, 14.4, 14.75]
        stills(ts, os.path.join(SCR, "stills.jpg"))
        print(os.path.join(SCR, "stills.jpg"))
    elif cmd == "big":
        from PIL import Image
        for x in sys.argv[2:]:
            t = float(x)
            Image.fromarray(rgb_of(frame(t))).save(os.path.join(SCR, f"big_{t:.2f}.png"))
            print(os.path.join(SCR, f"big_{t:.2f}.png"))
    elif cmd == "part":
        k, n = int(sys.argv[2]), int(sys.argv[3])
        from kit import Writer
        f0, f1 = NF * k // n, NF * (k + 1) // n
        wr = Writer(os.path.join(SCR, f"part{k}.mp4"), crf=16)
        for f in range(f0, f1):
            wr.write(rgb_of(frame(f / FPS)))
        wr.close()
        print("part", k, f0, f1)
    elif cmd == "concat":
        n = int(sys.argv[2])
        lst = os.path.join(SCR, "parts.txt")
        open(lst, "w").write("".join(f"file '{os.path.join(SCR, f'part{k}.mp4')}'\n" for k in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(SCR, "v067.silent.mp4")], check=True)
        print(os.path.join(SCR, "v067.silent.mp4"))
    elif cmd == "seam":
        a, b = rgb_of(frame(0.0)).astype(float), rgb_of(frame((NF - 1) / FPS)).astype(float)
        c = rgb_of(frame(1 / FPS)).astype(float)
        print("last vs first", np.abs(a - b).mean(), " frame0 vs frame1", np.abs(a - c).mean())
    elif cmd == "info":
        print(dict(RATE=RATE, T_ANS=T_ANS, T_LONE0=T_LONE0, T_LONE1=T_LONE1, T_PAPER0=T_PAPER0, LONE_J=LONE_J,
                   first=vt(EVENTS[0][0]), last=vt(EVENTS[-1][0]), n_events=len(EVENTS)))


if __name__ == "__main__":
    main()
