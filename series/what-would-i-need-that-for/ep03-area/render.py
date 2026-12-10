"""Episode 3 "Why would I ever need to know area?" (series "What would I need that for?" #3, 10 Dec 2026).
Example 1: one 18-inch pizza (pi x 9^2 = ~254 sq in) beats two 12-inch pizzas (2 x pi x 6^2 = ~226 sq in), drawn to
scale. Example 2: a 65-inch TV has ~40% more screen than a 55-inch one (16:9, sizes are diagonals; 65^2/55^2 = 1.40).
Why: area multiplies the width by itself. Homework-notebook look; seamless loop.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import notebook as N
import epkit as E
from notebook import P, prog, pop, win, hand, hand_w, seg, line, box, circ, ring, highlight, stamp, arrow, \
    INK, PENCIL, RED, HILITE, GREEN, DARK, PAPER
from lines import LINES

T, DUR, END, wt, TEXT, VOICE = E.load_timing(HERE, LINES)
FPS = E.FPS
T_BACK = END - 0.8
EP = 3
A = dict(
    stamp=round(min(2.9, max(2.2, T["stakes"] + 0.15)), 3),
    two=wt("pizza1", "two"), one=wt("pizza1", "one"), p254=wt("pizza2", "254"), two2=wt("pizza2", "two"),
    p226=wt("pizza2", "226"), corner=wt("tv1", "corner"), p65=wt("tv2", "65"), p55=wt("tv2", "55"),
    screen=wt("tv2", "screen"), p40=wt("tv2", "40"), multiplies=wt("why", "multiplies"), itself=wt("why", "itself"),
    little=wt("why", "little"), lot=wt("why", "lot"), use=wt("verdict", "use"),
)
CFG = dict(title="Math homework: area", probs=["1)  3 x 3 = 9", "2)  4 x 5 = 20", "3)  π x 1² = 3.14",
                                              "4)  π x 9² = ?"],
           checks=3, hook1="WHY WOULD I", hook2="NEED AREA?", hl="AREA?")
CRUST = (232, 176, 96)
SAUCE = (226, 90, 60)
CHEESE = (255, 222, 130)


def pizza(cv, cx, cy, r, rot=0.0, a=1.0, seed=0, fill_k=0.0):
    if a <= 0:
        return
    circ(cv, cx, cy, r, DARK, 6, a, seed, fill=CRUST)
    circ(cv, cx, cy, r * 0.86, SAUCE, 3, a, seed + 1, fill=CHEESE)
    for k in range(6):                       # slice lines
        ang = rot + math.pi * k / 3
        seg(cv, cx, cy, cx + r * 0.86 * math.cos(ang), cy + r * 0.86 * math.sin(ang), (200, 150, 80), 3, a, seed + 2 + k, n=2)
    for k in range(7):                       # pepperoni
        ang = rot + 2 * math.pi * k / 7 + 0.4
        rr = r * (0.55 if k % 2 else 0.32)
        cv.drawCircle(cx + rr * math.cos(ang), cy + rr * math.sin(ang), r * 0.09, P(SAUCE, a))
    if fill_k > 0:
        p = P(HILITE, 0.45 * a * fill_k)
        p.setBlendMode(skia.BlendMode.kMultiply)
        cv.drawCircle(cx, cy, r, p)


def page_doodle(cv, t):
    seg(cv, 140, 1472, 1000, 1474, PENCIL, 4, 1, 701, n=8)
    pizza(cv, 330 + 170 * t, 1360, 110, rot=170 * t / 110, seed=700)   # rolls along the bottom (frame-0 motion)


# ---------------------------------------------------------------- pizzas to scale (22 px per inch)
PPI = 22
S1, S2, BIG = (300, 760), (300, 1100), (735, 930)


def scene_pizza(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    ks = prog(t, A["two"] - 0.1, 0.35)
    kb = prog(t, A["one"] - 0.1, 0.35)
    if t < T["pizza1"]:                      # during the stakes beat: the pizzas wait, already on the table
        ks = kb = 1.0
    rs, rb = 6 * PPI, 9 * PPI
    f_b = prog(t, A["p254"] - 0.1, 0.4)
    f_s = prog(t, A["p226"] - 0.1, 0.4)
    for i, (x, y) in enumerate((S1, S2)):
        pizza(cv, x, y, rs * (0.6 + 0.4 * ks), rot=0.2 * i, a=ks, seed=710 + 5 * i, fill_k=f_s)
        hand(cv, "12 IN", x, y + rs + 54, 44, INK, ks, align="c")
    pizza(cv, BIG[0], BIG[1], rb * (0.6 + 0.4 * kb), rot=0.5, a=kb, seed=730, fill_k=f_b)
    hand(cv, "18 IN", BIG[0], BIG[1] + rb + 86, 44, INK, kb, align="c")
    if f_b > 0:
        hand(cv, "254 SQ IN", BIG[0], BIG[1] - rb - 64, 60, RED, f_b, align="c")
    if f_s > 0:
        hand(cv, "226 SQ IN", 300, 520, 60, INK, f_s, align="c")
        hand(cv, "(BOTH)", 300, 566, 38, PENCIL, f_s, align="c")
    wk = prog(t, A["p226"] + 0.5, 0.3)
    if wk > 0:
        ring(cv, BIG[0], BIG[1], rb + 22, rb + 22, RED, 8, 1, 740, k=wk)
    cv.restore()


def pizza_stamp(cv, t, a=1.0):
    stamp(cv, ["MORE PIZZA?"], 540, 960, pop(t, A["stamp"], 0.3), size=100, a=a)


# ---------------------------------------------------------------- TVs (16:9, diagonal = size; 12 px per inch)
TPX = 12.5
TV_X, TV_B = 150, 1320                       # bottom-left corner shared by both screens


def tv_wh(d):
    return d * 16 / math.hypot(16, 9) * TPX, d * 9 / math.hypot(16, 9) * TPX


def scene_tv(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    w5, h5 = tv_wh(55)
    w6, h6 = tv_wh(65)
    k55 = prog(t, T["tv1"], 0.4)
    k65 = prog(t, A["p65"] - 0.1, 0.4)
    kd = prog(t, A["corner"] - 0.3, 0.6)
    kf = prog(t, A["p40"] - 0.1, 0.4)
    if k65 > 0:
        box(cv, TV_X, TV_B - h6, w6, h6, DARK, 8, k65, 800, fill=(222, 232, 240), fill_a=0.9)
        if kf > 0:
            highlight(cv, TV_X, TV_B - h6, w6, h6 - h5, kf)
            highlight(cv, TV_X + w5, TV_B - h5, w6 - w5, h5, kf)
        hand(cv, "65 IN", TV_X + w6 - 20, TV_B - h6 - 22, 52, INK, k65, align="r")
    box(cv, TV_X, TV_B - h5, w5, h5, INK, 7, k55, 801, fill=(206, 220, 236), fill_a=0.95)
    seg(cv, TV_X, TV_B, TV_X + w5 * kd, TV_B - h5 * kd, RED, 6, k55, 802, n=6)
    if kd > 0.9:
        hand(cv, "55 IN", TV_X + w5 * 0.55, TV_B - h5 * 0.5 - 20, 56, RED, k55, rot=-math.degrees(math.atan2(h5, w5)))
    seg(cv, TV_X + w5 * 0.5 - 60, TV_B, TV_X + w5 * 0.5 + 60, TV_B, DARK, 10, k55, 803, n=2)   # stand
    hand(cv, "CORNER TO CORNER", 540, 560, 52, PENCIL, prog(t, A["corner"] - 0.2, 0.3), align="c")
    if kf > 0:
        hand(cv, "+40% SCREEN", 540, 1480, 84, RED, kf, align="c")
    cv.restore()


# ---------------------------------------------------------------- why: width x width
def scene_why(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k = prog(t, T["why"], 0.3)
    hand(cv, "AREA = WIDTH x WIDTH", 540, 470, 72, INK, k, align="c")
    ring(cv, 540, 445, 400, 70, RED, 7, 1, 900, k=prog(t, A["itself"], 0.4))
    c = 72
    k3 = prog(t, A["little"] - 0.6, 0.4)
    for i in range(3):
        for j in range(3):
            box(cv, 170 + c * j, 640 + c * i, c, c, INK, 4, k3, 910 + 3 * i + j, fill=HILITE, fill_a=0.5)
    hand(cv, "3 x 3 = 9", 170, 920 + 40, 56, INK, k3)
    k4 = prog(t, A["little"] - 0.1, 0.4)
    for i in range(4):
        for j in range(4):
            new = i == 3 or j == 3
            box(cv, 560 + c * j, 640 + c * i, c, c, RED if new else INK, 4, k4, 930 + 4 * i + j,
                fill=(255, 214, 205) if new else HILITE, fill_a=0.6)
    hand(cv, "4 x 4 = 16", 560, 990 + 40, 56, RED, k4)
    k5 = prog(t, A["lot"] - 0.2, 0.3)
    hand(cv, "WIDTH +1,", 540, 1200, 72, INK, k5, align="c")
    hand(cv, "AREA +7", 540, 1290, 88, RED, k5, align="c")
    cv.restore()


def frame(t):
    N.set_boil(t)
    surf = skia.Surface(N.W, N.H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*PAPER))
    back = prog(t, T_BACK + 0.3, 0.45)
    tl = t if t < T_BACK else t - END
    a_a = max(win(t, -1, T["stakes"] + 0.1, 0, 0.2), win(t, T["verdict"], END + 1, 0.3, 0))
    hook_a = max(win(t, -1, A["stamp"] + 0.4, 0, 0.2), back)
    if a_a > 0:
        cv.saveLayer(None, P(PAPER, a_a))
        E.homework_page(cv, tl, CFG, hook_a, page_doodle)
        cv.restore()
    scene_pizza(cv, t, win(t, T["stakes"], T["tv1"] + 0.1, 0.12, 0.25))
    scene_tv(cv, t, win(t, T["tv1"], T["why"] + 0.1, 0.25, 0.25))
    scene_why(cv, t, win(t, T["why"], T["verdict"] + 0.3, 0.25, 0.3))
    pizza_stamp(cv, t, win(t, A["stamp"], T["pizza1"] + 0.1, 0, 0.25))
    E.verdict_stamp(cv, t, A["use"] - 0.15, ["YOU'LL USE IT:", "EVERY PIZZA NIGHT"],
                    win(t, A["use"] - 0.2, T_BACK + 0.32, 0, 0.3))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


if __name__ == "__main__":
    E.run(frame, END, HERE, "071", [0, A["stamp"] + 0.4, A["one"] + 0.4, A["p254"] + 0.5, A["p226"] + 0.9,
                                     A["corner"] + 0.6, A["p65"] + 0.5, A["p40"] + 0.5, A["itself"] + 0.4,
                                     A["lot"] + 0.4, A["use"] + 0.5, T_BACK + 0.4, END - 1 / FPS])
