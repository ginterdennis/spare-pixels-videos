"""Episode 2 "Why would I ever need percentages?" (series "What would I need that for?" #2, 10 Dec 2026).
Example 1: a $100 jacket, 40% off and then another 20% off = you pay $48 (52% off, not 60%), drawn as a 10 x 10
grid of $1 squares. Example 2: $1,000 drops 50% to $500, then climbs 50% to $750 (not back to $1,000), drawn as a
bar. Why: a percent is a slice of whatever number you start from. Homework-notebook look; seamless loop.
    python3 render.py stills | part K N | concat N
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skia
import notebook as N
import epkit as E
from notebook import P, prog, pop, win, hand, hand_w, seg, line, box, ring, highlight, stamp, arrow, \
    INK, PENCIL, RED, HILITE, GREEN, DARK, PAPER
from lines import LINES

T, DUR, END, wt, TEXT, VOICE = E.load_timing(HERE, LINES)
FPS = E.FPS
T_BACK = END - 0.8
EP = 2
A = dict(
    stamp=round(min(2.9, max(2.2, T["stakes"] + 0.15)), 3),
    t40=wt("tag", "40"), another=wt("tag", "another"), t20=wt("tag", "20"),
    sixty=wt("tag2", "60"), second=wt("tag2", "second"), left=wt("tag2", "left"), p48=wt("tag2", "48"),
    p52=wt("tag2", "52"), drops=wt("drop", "drops"), p500=wt("drop", "500"), climbs=wt("climb", "climbs"),
    think=wt("climb", "think"), p750=wt("climb", "750"), slice=wt("why", "slice"), start=wt("why", "start"),
    changing=wt("why", "changing"), use=wt("verdict", "use"),
)
CFG = dict(title="Math homework: percents", probs=["1)  10% of 50 = 5", "2)  25% of 80 = 20",
                                                    "3)  50% of 30 = 15", "4)  40% of 60 = ?"],
           checks=3, hook1="WHY WOULD I NEED", hook2="PERCENTAGES?", hl="PERCENTAGES?", size1=90, size2=110)


# ---------------------------------------------------------------- doodles
def price_tag(cv, cx, cy, s, ang, label, a=1.0, seed=0, sub=None):
    """A swinging paper price tag hanging from a string at (cx, cy)."""
    if a <= 0:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(ang)
    seg(cv, 0, 0, 0, 70 * s, PENCIL, 4, a, seed, n=2)
    w, h = 220 * s, 130 * s
    pts = [(-w / 2 + 30 * s, 70 * s), (w / 2 - 30 * s, 70 * s), (w / 2, 100 * s), (w / 2, 70 * s + h),
           (-w / 2, 70 * s + h), (-w / 2, 100 * s)]
    p = skia.Path()
    q = N.wob(pts, 1.4, seed + 1)
    p.moveTo(*q[0])
    for r in q[1:]:
        p.lineTo(*r)
    p.close()
    cv.drawPath(p, P(HILITE, 0.8 * a))
    cv.drawPath(p, P(INK, a, stroke=6))
    cv.drawCircle(0, 92 * s, 9 * s, P(PAPER, a))
    cv.drawCircle(0, 92 * s, 9 * s, P(INK, a, stroke=4))
    hand(cv, label, 0, 70 * s + h * 0.78, 64 * s, INK, a, align="c")
    if sub:
        hand(cv, sub, 0, 70 * s + h + 50 * s, 44 * s, RED, a, align="c")
    cv.restore()


def page_doodle(cv, t):
    ang = 22 * math.sin(3.0 * t)                    # the tag slides along its wire and swings (frame-0 motion)
    seg(cv, 140, 1250, 1000, 1250, PENCIL, 4, 1, 701, n=8)
    price_tag(cv, 330 + 170 * t, 1250, 1.0, ang, "$100", 1, 700)


# ---------------------------------------------------------------- scene B: the jacket (10 x 10 grid of $1 squares)
GX, GY, CELL = 170, 640, 62


def cell_xy(i):
    """Squares are numbered column by column (left to right), so "40% off" removes the first 4 columns."""
    c, r = divmod(i, 10)
    return GX + c * CELL, GY + r * CELL


def scene_jacket(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    price_tag(cv, 300, 300, 0.8, 8 * math.sin(2.2 * t), "$100", 1, 710, sub="JACKET")
    gk = prog(t, T["stakes"] + 0.1, 0.5)
    k40 = prog(t, A["t40"], 0.6)
    k20 = prog(t, A["second"], 0.7)
    k48 = prog(t, A["p48"] - 0.1, 0.4)
    for i in range(100):
        x, y = cell_xy(i)
        ki = gk
        if ki <= 0:
            continue
        cut40 = i < 40 and k40 > i / 40.0 * 0.9
        cut20 = 40 <= i < 52 and k20 > (i - 40) / 12.0 * 0.9
        fill = (255, 214, 205) if cut40 else (232, 228, 214) if cut20 else HILITE
        fa = 0.35 if (cut40 or cut20) else (0.45 + 0.35 * k48)
        box(cv, x + 3, y + 3, CELL - 6, CELL - 6, INK if not (cut40 or cut20) else PENCIL, 3, ki, 800 + i,
            fill=fill, fill_a=fa)
        if cut40:
            seg(cv, x + 8, y + 8, x + CELL - 8, y + CELL - 8, RED, 4, 1, 900 + i, n=2)
        if cut20:
            seg(cv, x + 8, y + CELL - 8, x + CELL - 8, y + 8, PENCIL, 4, 1, 1000 + i, n=2)
    hand(cv, "1 SQUARE = $1", GX, GY + 10 * CELL + 56, 40, PENCIL, gk)
    # labels
    l40 = prog(t, A["t40"] + 0.3, 0.3)
    hand(cv, "-40%", GX + 2 * CELL, GY - 24, 56, RED, l40, align="c")
    l20 = prog(t, A["t20"] - 0.1, 0.3)
    hand(cv, "-20% MORE", GX + 5.4 * CELL, GY - 24, 44, PENCIL, l20)
    q = win(t, A["sixty"] - 0.1, A["second"] + 0.4, 0.2, 0.3)
    hand(cv, "60% OFF?", 540, 1460, 72, PENCIL, q, align="c")
    k52 = prog(t, A["p52"] - 0.1, 0.35)
    if k52 > 0:
        hand(cv, "52% OFF,", 330, 1440, 72, RED, k52)
        hand(cv, "NOT 60%", 330, 1515, 72, RED, k52)
    # counter
    pay = 100 - 40 * k40 - 12 * k20
    bump = max(0.0, 1 - abs(t - A["p48"]) / 0.2)
    E.counter(cv, "YOU PAY", E.money(pay), x=640, y=330, a=gk, bump=bump)
    cv.restore()


def deal_stamp(cv, t, a=1.0):
    stamp(cv, ["IS IT A DEAL?"], 560, 960, pop(t, A["stamp"], 0.3), size=96, a=a)


# ---------------------------------------------------------------- scene C: $1,000 drops 50%, climbs 50%
BX, BW, BASE, PX = 330, 260, 1400, 0.85      # bar: 1,000 dollars = 850 px


def scene_money(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    kd = prog(t, A["drops"], 0.7)
    kc = prog(t, A["climbs"], 0.9)
    val = 1000 - 500 * kd + 250 * kc
    h = val * PX
    seg(cv, 160, BASE, 940, BASE, DARK, 6, 1, 1100, n=8)
    box(cv, BX, BASE - h, BW, h, INK, 6, 1, 1101, fill=(204, 230, 206), fill_a=0.9)
    for k in range(int(val // 100)):          # $100 bill marks inside the bar
        yy = BASE - (k + 1) * 100 * PX
        seg(cv, BX + 18, yy, BX + BW - 18, yy, GREEN, 3, 0.6, 1110 + k, n=3)
    hand(cv, "YOUR MONEY", BX + BW / 2, BASE + 70, 44, INK, 1, align="c")
    # the start level, dashed, and the drop arrow
    top0 = BASE - 1000 * PX
    sl = prog(t, A["drops"] - 0.2, 0.3)
    seg(cv, BX - 40, top0, BX + BW + 260, top0, PENCIL, 4, sl, 1120, n=8, dash=[16, 12])
    hand(cv, "$1,000", BX + BW + 40, top0 - 14, 48, PENCIL, sl)
    da = prog(t, A["drops"] + 0.2, 0.3) * (1 - prog(t, A["climbs"] - 0.3, 0.3))
    arrow(cv, BX + BW + 120, top0 + 60, BX + BW + 120, top0 + 380, RED, 7, da, 1130)
    hand(cv, "-50%", BX + BW + 150, top0 + 240, 64, RED, da)
    ca = prog(t, A["climbs"] + 0.2, 0.3)
    mid = BASE - 500 * PX
    arrow(cv, BX + BW + 120, mid - 20, BX + BW + 120, mid - 200, GREEN, 7, ca, 1140)
    hand(cv, "+50%", BX + BW + 150, mid - 90, 64, GREEN, ca)
    hk = prog(t, A["think"] - 0.1, 0.3)
    if hk > 0:
        hand(cv, "YOU'D THINK", BX + BW + 40, top0 + 46, 40, PENCIL, hk * (1 - prog(t, A["p750"], 0.3)))
    gk = prog(t, A["p750"] - 0.05, 0.35)
    if gk > 0:
        highlight(cv, BX, top0, BW, 250 * PX, gk)
        hand(cv, "-$250", BX + BW / 2, top0 + 140, 64, RED, gk, align="c")
    bump = max(0.0, max(1 - abs(t - A["p500"]) / 0.2, 1 - abs(t - A["p750"]) / 0.2))
    E.counter(cv, "YOUR MONEY", E.money(val), x=640, y=330, a=1, bump=bump)
    cv.restore()


# ---------------------------------------------------------------- scene D: why (a slice of what?)
def scene_why(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k = prog(t, T["why"], 0.3)
    hand(cv, "% OF WHAT?", 540, 640, 150, INK, k, align="c")
    w = hand_w("% OF WHAT?", 150)
    ring(cv, 540, 590, w / 2 + 40, 110, RED, 8, 1, 1200, k=prog(t, A["slice"], 0.4))
    k1 = prog(t, A["start"] - 0.2, 0.3)
    hand(cv, "20% of $60,", 200, 900, 64, INK, k1)
    hand(cv, "not of $100", 200, 970, 64, RED, k1)
    k2 = prog(t, A["start"] + 0.2, 0.3)
    hand(cv, "50% of $500,", 200, 1130, 64, INK, k2)
    hand(cv, "not of $1,000", 200, 1200, 64, RED, k2)
    k3 = prog(t, A["changing"] - 0.1, 0.3)
    hand(cv, "THE STARTING NUMBER CHANGES", 540, 1380, 46, PENCIL, k3, align="c")
    cv.restore()


# ---------------------------------------------------------------- frame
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
    scene_jacket(cv, t, win(t, T["stakes"], T["drop"] + 0.1, 0.12, 0.25))
    scene_money(cv, t, win(t, T["drop"], T["why"] + 0.1, 0.25, 0.25))
    scene_why(cv, t, win(t, T["why"], T["verdict"] + 0.3, 0.25, 0.3))
    deal_stamp(cv, t, win(t, A["stamp"], T["tag"] + 0.1, 0, 0.25))
    E.verdict_stamp(cv, t, A["use"] - 0.15, ["YOU'LL USE IT:", "EVERY TIME YOU SHOP"],
                    win(t, A["use"] - 0.2, T_BACK + 0.32, 0, 0.3))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


if __name__ == "__main__":
    E.run(frame, END, HERE, "070", [0, A["stamp"] + 0.4, A["t40"] + 0.7, A["second"] + 0.8, A["p52"] + 0.5,
                                     A["drops"] + 0.8, A["climbs"] + 0.6, A["p750"] + 0.5, A["slice"] + 0.5,
                                     A["changing"] + 0.4, A["use"] + 0.5, T_BACK + 0.4, END - 1 / FPS])
