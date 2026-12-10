"""Episode 4 "Why would I ever need exponents?" (series "What would I need that for?" #4, 10 Dec 2026).
Example 1: $1,000 left on a credit card at ~22% APR (Fed G.19, accounts assessed interest, Q3 2026 22.36%), interest
added every month: the balance doubles in ~38 months (a little over 3 years). Example 2: $1,000 at age 16 at ~10% a
year (S&P 500 average since 1957, before inflation) doubles about every 7.3 years: ~$106,700 at 65 (1.1^49).
Why: each year's growth is added to the pile and the next year grows the bigger pile. Homework-notebook look; loop.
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
EP = 4
A = dict(
    stamp=round(min(2.9, max(2.2, T["stakes"] + 0.15)), 3),
    p22=wt("card1", "22"), every=wt("card1", "every"), added=wt("card1", "added"), owe=wt("card1", "owe"),
    interest2=wt("card2", "interest", occ=1), so=wt("card2", "so"), doubled=wt("card2", "doubled"),
    p2000=wt("card2", "2"), flip=wt("invest1", "flip"), p16=wt("invest1", "16"), p10=wt("invest1", "10"),
    average=wt("invest1", "average"), doubles=wt("invest2", "doubles"), p65=wt("invest2", "65"),
    p100k=wt("invest2", "100"), cent=wt("invest2", "cent"), pile=wt("why", "pile"), bigger=wt("why", "bigger"),
    use=wt("verdict", "use"),
)
CFG = dict(title="Math homework: exponents", probs=["1)  2² = 4", "2)  2³ = 8", "3)  10² = 100",
                                                   "4)  1.1 x 1.1 x 1.1 = ?"],
           checks=3, hook1="WHY WOULD I NEED", hook2="EXPONENTS?", hl="EXPONENTS?", size1=90, size2=124)
CARD = (120, 150, 210)


def credit_card(cv, cx, cy, s=1.0, ang=0.0, a=1.0, seed=0):
    if a <= 0:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(ang)
    w, h = 250 * s, 156 * s
    box(cv, -w / 2, -h / 2, w, h, INK, 6, a, seed, fill=CARD, fill_a=0.85)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2 + 24 * s, w, 26 * s), P(DARK, 0.8 * a))
    box(cv, -w / 2 + 22 * s, -h / 2 + 66 * s, 44 * s, 32 * s, (150, 120, 40), 3, a, seed + 1, fill=(236, 200, 90))
    hand(cv, "1234 5678 9012", -w / 2 + 22 * s, h / 2 - 22 * s, 30 * s, PAPER, a)
    cv.restore()


def page_doodle(cv, t):
    seg(cv, 140, 1450, 1000, 1452, PENCIL, 4, 1, 701, n=8)
    credit_card(cv, 330 + 170 * t, 1350, 0.85, 14 * math.sin(3.0 * t), 1, 700)   # slides along (frame-0 motion)


# ---------------------------------------------------------------- a graph on graph paper
class Graph:
    def __init__(self, x0, y0, w, h, xmax, ymax):
        self.x0, self.y0, self.w, self.h, self.xmax, self.ymax = x0, y0, w, h, xmax, ymax

    def px(self, x, y):
        return self.x0 + self.w * x / self.xmax, self.y0 - self.h * y / self.ymax

    def axes(self, cv, a, xlab, ylab, seed):
        seg(cv, self.x0, self.y0, self.x0 + self.w, self.y0, DARK, 6, a, seed, n=8)
        seg(cv, self.x0, self.y0, self.x0, self.y0 - self.h, DARK, 6, a, seed + 1, n=8)
        hand(cv, xlab, self.x0 + self.w / 2, self.y0 + 104, 40, PENCIL, a, align="c")
        hand(cv, ylab, self.x0 + 12, self.y0 - self.h - 20, 40, PENCIL, a)

    def curve(self, cv, f, x1, a, rgb=RED, seed=0, n=60, x_start=0.0):
        if a <= 0 or x1 <= x_start:
            return
        pts = [self.px(x_start + (x1 - x_start) * i / n, f(x_start + (x1 - x_start) * i / n)) for i in range(n + 1)]
        line(cv, pts, rgb, 8, a, seed, amp=1.0)


# ---------------------------------------------------------------- example 1: the credit card
GC = Graph(200, 1380, 700, 760, 40, 2200)
APR = 0.22


def bal(month):
    return 1000 * (1 + APR / 12) ** month


def scene_card(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    credit_card(cv, 290, 410, 0.7, -6, 1, 710)
    hand(cv, "22% A YEAR", 290, 540, 44, RED, prog(t, A["p22"] - 0.1, 0.3), align="c")
    ka = prog(t, T["card1"] + 0.2, 0.4)
    GC.axes(cv, ka, "MONTHS", "WHAT YOU OWE", 720)
    for m in (12, 24, 36):  # tick per year
        x, y = GC.px(m, 0)
        seg(cv, x, y, x, y + 16, DARK, 4, ka, 730 + m, n=1)
        hand(cv, f"{m // 12} YR", x, y + 56, 34, PENCIL, ka, align="c")
    x, y = GC.px(0, 2000)
    seg(cv, GC.x0, y, GC.x0 + GC.w, y, PENCIL, 3, ka, 740, n=8, dash=[14, 10])
    hand(cv, "$2,000", GC.x0 + 14, y - 12, 36, PENCIL, ka)
    # months tick by: slow during card1, then fast to month 38 during card2
    m1 = 3 * prog(t, A["every"], 1.6)
    m2 = 36 * prog(t, A["so"] - 0.6, max(0.8, A["p2000"] - A["so"] + 0.4))   # to month 39 (doubling at ~38.2)
    mon = m1 + m2
    if mon > 0:
        # staircase: the balance jumps once a month (interest added)
        pts = []
        for k in range(int(mon) + 1):
            x0, y0 = GC.px(k, bal(k))
            x1, _ = GC.px(min(k + 1, mon), bal(k))
            pts += [(x0, y0), (x1, y0)]
        line(cv, pts, RED, 7, 1, 750, amp=0.8)
    else:
        cv.drawCircle(*GC.px(0, 1000), 9, P(RED, ka))
    k2 = prog(t, A["doubled"] - 0.1, 0.35)
    if k2 > 0:
        x, y = GC.px(38.15, 2000)
        ring(cv, x, y, 60, 60, RED, 7, 1, 760, k=k2)
        hand(cv, "x2", x - 70, y - 40, 72, RED, k2, align="r")
    bump = max(0.0, 1 - abs(t - A["p2000"]) / 0.2)
    E.counter(cv, "WHAT YOU OWE", E.money(bal(int(mon))), x=600, y=330, a=ka, bump=bump)
    hand(cv, f"MONTH {int(mon)}", 600, 520, 44, PENCIL, ka * (1 if mon > 0 else 0))
    cv.restore()


def eat_stamp(cv, t, a=1.0):
    stamp(cv, ["GROW IT OR EAT IT?"], 540, 960, pop(t, A["stamp"], 0.3), size=92, a=a)


# ---------------------------------------------------------------- example 2: the fund from 16 to 65
GI = Graph(200, 1380, 700, 800, 49, 110000)


def fund(years):
    return 1000 * 1.1 ** years


def scene_fund(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    ka = prog(t, T["invest1"] + 0.2, 0.4)
    GI.axes(cv, ka, "AGE", "YOUR FUND", 800)
    for age in (16, 30, 40, 50, 65):
        x, y = GI.px(age - 16, 0)
        seg(cv, x, y, x, y + 16, DARK, 4, ka, 810 + age, n=1)
        hand(cv, f"{age}", x, y + 56, 36, PENCIL, ka, align="c")
    hand(cv, "10% A YEAR", 240, 700, 44, GREEN, prog(t, A["p10"] - 0.1, 0.3))
    hand(cv, "(STOCK MARKET AVERAGE)", 240, 744, 30, PENCIL, prog(t, A["average"] - 0.2, 0.3))
    yrs = 49 * prog(t, A["doubles"] - 0.2, max(1.0, A["p65"] - A["doubles"] + 0.5))
    if yrs > 0:
        GI.curve(cv, fund, yrs, 1, GREEN, 820, n=80)
    else:
        cv.drawCircle(*GI.px(0, 1000), 9, P(GREEN, ka))
    for d in range(1, 7):                    # a dot at every doubling (~7.3 years)
        yd = d * math.log(2) / math.log(1.1)
        if yrs >= yd:
            x, y = GI.px(yd, fund(yd))
            cv.drawCircle(x, y, 9, P(GREEN, 1))
            if d >= 4:
                hand(cv, E.money(2 ** d * 1000).replace(",000", "k"), x - 14, y - 18, 34, GREEN, 1, align="r")
    kk = prog(t, A["p100k"] - 0.1, 0.35)
    if kk > 0:
        x, y = GI.px(49, fund(49))
        ring(cv, x - 10, y, 56, 56, RED, 7, 1, 830, k=kk)
        hand(cv, "BEFORE INFLATION, NOT GUARANTEED", 240, 790, 30, PENCIL, kk)
    bump = max(0.0, 1 - abs(t - A["p100k"]) / 0.2)
    E.counter(cv, "YOUR FUND", E.money(fund(yrs)), x=600, y=330, rgb=GREEN, a=ka, bump=bump)
    hand(cv, f"AGE {16 + int(yrs)}", 160, 330 + 40, 56, INK, ka)
    cv.restore()


# ---------------------------------------------------------------- why: the pile grows the bigger pile
def scene_why(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k0 = prog(t, T["why"], 0.3)
    hand(cv, "GROWTH ON GROWTH", 540, 470, 80, INK, k0, align="c")
    vals = [1000, 1100, 1210, 1331, 1464]
    for i, v in enumerate(vals):
        ki = prog(t, A["pile"] - 0.8 + 0.35 * i, 0.3)
        x = 170 + 150 * i
        h = v * 0.5
        base = 1300
        prev = vals[i - 1] if i else v
        box(cv, x, base - prev * 0.5, 110, prev * 0.5, INK, 5, ki, 900 + i, fill=(204, 230, 206), fill_a=0.85)
        if i:
            box(cv, x, base - h, 110, h - prev * 0.5, RED, 5, ki, 920 + i, fill=(255, 214, 205), fill_a=0.95)
            hand(cv, f"+{v - prev}", x + 55, base - h - 18, 40, RED, ki, align="c")
        hand(cv, f"YR {i}", x + 55, base + 50, 34, PENCIL, ki, align="c")
    kb = prog(t, A["bigger"] - 0.1, 0.3)
    hand(cv, "THE SLICE GROWS EVERY YEAR", 540, 1440, 48, RED, kb, align="c")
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
    scene_card(cv, t, win(t, T["stakes"], T["invest1"] + 0.1, 0.12, 0.25))
    scene_fund(cv, t, win(t, T["invest1"], T["why"] + 0.1, 0.25, 0.25))
    scene_why(cv, t, win(t, T["why"], T["verdict"] + 0.3, 0.25, 0.3))
    eat_stamp(cv, t, win(t, A["stamp"], T["card1"] + 0.1, 0, 0.25))
    E.verdict_stamp(cv, t, A["use"] - 0.15, ["YOU'LL USE IT:", "EVERY TIME YOU BORROW"],
                    win(t, A["use"] - 0.2, T_BACK + 0.32, 0, 0.3))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


if __name__ == "__main__":
    E.run(frame, END, HERE, "072", [0, A["stamp"] + 0.4, A["owe"], A["interest2"] + 0.5, A["p2000"] + 0.5,
                                     A["p10"] + 0.5, A["doubles"] + 2.0, A["p100k"] + 0.5, A["pile"] + 0.5,
                                     A["bigger"] + 0.5, A["use"] + 0.5, T_BACK + 0.4, END - 1 / FPS])
