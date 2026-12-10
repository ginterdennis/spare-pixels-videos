"""Episode 5 "What would I ever need expected value for?" (series "What would I need that for?" #5, 10 Dec 2026).
The first episode on the 10 Dec formula (user): hook "What would I ever need X for?" + red stamp "EVERY TIME YOU CHECK
OUT", two teen examples (a $2 Powerball ticket; an insurance plan on a $1,000 laptop), the laptop example taken
further into BUY IT (you couldn't replace it) vs SKIP IT (cheap things: you come out ahead over time), one adult-life
beat (car warranty, rental-car counter, insurance deductible), a clear takeaway, seamless loop. Facts: lines.py.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import skia
import notebook as N
import epkit as E
from notebook import P, prog, pop, win, hand, hand_w, seg, line, box, circ, ring, highlight, stamp, arrow, \
    underline, INK, PENCIL, RED, HILITE, GREEN, DARK, PAPER
from lines import LINES

T, DUR, END, wt, TEXT, VOICE = E.load_timing(HERE, LINES)
FPS = E.FPS
T_BACK = END - 0.8
EP = 5
A = dict(
    every=wt("answer", "every"),
    multiply=wt("lotto", "times"), add=wt("lotto", "add"), p32=wt("lotto", "32"),
    jackpot=wt("lotto", "jackpot"), p292=wt("lotto", "292"),
    laptop=wt("plan1", "laptop"), p25=wt("plan1", "25"), p250=wt("plan1", "250"),
    chance=wt("plan2", "chance"), half=wt("plan2", "half"), p125=wt("plan2", "125"),
    pay2=wt("plan2", "pay", occ=1), avg2=wt("plan2", "average"), bexp=wt("buy", "expected"), bad=wt("buy", "bad"),
    trust=wt("skip", "trust"),
    breaks=wt("buy", "breaks"), afford=wt("buy", "afford"), worth=wt("buy", "worth"), average=wt("buy", "average"),
    disaster=wt("buy", "disaster"),
    p10=wt("skip", "10"), earbuds=wt("skip", "earbuds"), skipit=wt("skip", "skip"), ten=wt("skip", "plans"),
    p100=wt("skip", "100"), breaks2=wt("skip", "breaks"), p40b=wt("skip", "40", occ=1), p60=wt("skip", "60"),
    own=wt("skip", "own"),
    car=wt("adult", "car"), rental=wt("adult", "rental"), deductible=wt("adult", "deductible"),
    replace=wt("close", "replace"), can=wt("close", "can"), cant=wt("close", "can't"),
)
A["stamp"] = A["every"] - 0.05
CFG = dict(title="AP Stats homework: expected value",
           probs=["1)  1/2 x $10 = $5", "2)  1/6 x $6 = $1", "3)  1/10 x $300 = $30", "4)  E = sum of (p x payout)"],
           checks=3, hook1="WHAT WOULD I EVER NEED", hook2="EXPECTED VALUE FOR?", hl="EXPECTED VALUE", size1=70, size2=80)
BLUE = (60, 110, 200)


# ---------------------------------------------------------------- doodles
def cart(cv, x, y, s=1.0, a=1.0, seed=0, t=0.0):
    """A shopping cart (x, y = bottom left of the basket line)."""
    if a <= 0:
        return
    line(cv, [(x - 60 * s, y - 150 * s), (x - 20 * s, y - 150 * s), (x, y - 100 * s)], INK, 7, a, seed)
    line(cv, [(x, y - 100 * s), (x + 210 * s, y - 100 * s), (x + 185 * s, y - 20 * s), (x + 25 * s, y - 20 * s)],
         INK, 7, a, seed + 1, close=True)
    for k in range(1, 4):
        xx = x + 52 * k * s
        seg(cv, xx, y - 100 * s, xx - 5 * s, y - 20 * s, INK, 4, a, seed + 2 + k, n=2)
    seg(cv, x + 25 * s, y - 20 * s, x + 20 * s, y + 10 * s, INK, 5, a, seed + 7, n=2)
    seg(cv, x + 20 * s, y + 10 * s, x + 185 * s, y + 10 * s, INK, 5, a, seed + 8, n=3)
    for wx in (x + 45 * s, x + 165 * s):
        circ(cv, wx, y + 30 * s, 18 * s, INK, 6, a, seed + 9)
        ang = -t * 6
        seg(cv, wx, y + 30 * s, wx + 14 * s * math.cos(ang), y + 30 * s + 14 * s * math.sin(ang), INK, 4, a,
            seed + 11, n=1)
    # a box and a laptop poking out of the basket
    box(cv, x + 40 * s, y - 145 * s, 70 * s, 45 * s, INK, 5, a, seed + 12, fill=(214, 186, 140), fill_a=0.8)
    box(cv, x + 120 * s, y - 160 * s, 66 * s, 60 * s, INK, 5, a, seed + 13, fill=(205, 212, 226), fill_a=0.8)


def page_doodle(cv, t):
    seg(cv, 140, 1450, 1000, 1452, PENCIL, 4, 1, 701, n=8)
    cart(cv, 250 + 150 * t, 1410, 0.9, 1, 700, t)   # rolls along (frame-0 motion)


def ticket(cv, cx, cy, s=1.0, ang=0.0, a=1.0, seed=0):
    if a <= 0:
        return
    cv.save()
    cv.translate(cx, cy)
    cv.rotate(ang)
    w, h = 300 * s, 160 * s
    box(cv, -w / 2, -h / 2, w, h, INK, 6, a, seed, fill=(255, 240, 200), fill_a=0.9)
    hand(cv, "LOTTO", -w / 2 + 20 * s, -h / 2 + 50 * s, 40 * s, RED, a)
    hand(cv, "$2", w / 2 - 20 * s, -h / 2 + 50 * s, 40 * s, INK, a, align="r")
    for i, n in enumerate(["07", "19", "33", "48", "61"]):
        x = -w / 2 + 38 * s + 52 * i * s
        circ(cv, x, 30 * s, 22 * s, INK, 4, a, seed + 1 + i)
        hand(cv, n, x, 42 * s, 26 * s, INK, a, align="c")
    circ(cv, w / 2 - 22 * s, 30 * s, 22 * s, RED, 4, a, seed + 9, fill=(250, 200, 200))
    hand(cv, "12", w / 2 - 22 * s, 42 * s, 26 * s, RED, a, align="c")
    cv.restore()


def laptop(cv, cx, cy, s=1.0, a=1.0, seed=0, crack=0.0):
    if a <= 0:
        return
    w, h = 300 * s, 190 * s
    box(cv, cx - w / 2, cy - h, w, h, INK, 7, a, seed, fill=(205, 212, 226), fill_a=0.85)
    box(cv, cx - w / 2 + 16 * s, cy - h + 16 * s, w - 32 * s, h - 32 * s, INK, 4, a, seed + 1, fill=(150, 175, 215),
        fill_a=0.6)
    line(cv, [(cx - w / 2 - 30 * s, cy + 26 * s), (cx + w / 2 + 30 * s, cy + 26 * s), (cx + w / 2, cy),
              (cx - w / 2, cy)], INK, 7, a, seed + 2, close=True)
    if crack > 0:
        pts = [(cx - 40 * s, cy - h + 20 * s), (cx - 10 * s, cy - h + 70 * s), (cx - 35 * s, cy - h + 100 * s),
               (cx + 10 * s, cy - h + 150 * s), (cx - 5 * s, cy - 20 * s)]
        n = max(2, int(len(pts) * crack + 0.999))
        line(cv, pts[:n], DARK, 6, a, seed + 3)
        line(cv, [(cx - 10 * s, cy - h + 70 * s), (cx + 40 * s, cy - h + 80 * s)], DARK, 5, a * crack, seed + 4)


def earbuds(cv, cx, cy, s=1.0, a=1.0, seed=0):
    if a <= 0:
        return
    for d in (-1, 1):
        x = cx + d * 50 * s
        circ(cv, x, cy, 32 * s, INK, 6, a, seed + d, fill=(245, 245, 250))
        seg(cv, x + d * 8 * s, cy + 26 * s, x + d * 14 * s, cy + 100 * s, INK, 14 * s, a, seed + 3 + d, n=2)


def car(cv, cx, cy, s=1.0, a=1.0, seed=0):
    line(cv, [(cx - 120 * s, cy), (cx - 120 * s, cy - 50 * s), (cx - 70 * s, cy - 55 * s), (cx - 40 * s, cy - 100 * s),
              (cx + 50 * s, cy - 100 * s), (cx + 85 * s, cy - 55 * s), (cx + 120 * s, cy - 50 * s),
              (cx + 120 * s, cy)], INK, 6, a, seed, close=True)
    for wx in (cx - 65 * s, cx + 65 * s):
        circ(cv, wx, cy, 24 * s, INK, 6, a, seed + 2, fill=PAPER)


def key(cv, cx, cy, s=1.0, a=1.0, seed=0):
    circ(cv, cx - 70 * s, cy - 40 * s, 34 * s, INK, 6, a, seed)
    seg(cv, cx - 36 * s, cy - 40 * s, cx + 90 * s, cy - 40 * s, INK, 6, a, seed + 1, n=4)
    for k in (40, 70):
        seg(cv, cx + k * s, cy - 40 * s, cx + k * s, cy - 15 * s, INK, 6, a, seed + 2 + k, n=1)
    box(cv, cx - 120 * s, cy - 10 * s, 90 * s, 46 * s, RED, 4, a, seed + 5, fill=(255, 225, 215), fill_a=0.8)
    hand(cv, "RENT", cx - 75 * s, cy + 26 * s, 28 * s, RED, a, align="c")


def card(cv, cx, cy, s=1.0, a=1.0, seed=0):
    box(cv, cx - 110 * s, cy - 95 * s, 220 * s, 130 * s, INK, 6, a, seed, fill=(220, 236, 222), fill_a=0.85)
    hand(cv, "INSURANCE", cx, cy - 50 * s, 34 * s, INK, a, align="c")
    seg(cv, cx - 80 * s, cy - 20 * s, cx + 80 * s, cy - 20 * s, PENCIL, 4, a, seed + 1, n=3)
    seg(cv, cx - 80 * s, cy + 5 * s, cx + 40 * s, cy + 5 * s, PENCIL, 4, a, seed + 2, n=3)


def check(cv, x, y, s, a, seed):
    line(cv, [(x, y), (x + 18 * s, y + 18 * s), (x + 54 * s, y - 30 * s)], GREEN, 9, a, seed)


def cross(cv, x, y, s, a, seed, rgb=RED, w=9):
    seg(cv, x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s, rgb, w, a, seed, n=2)
    seg(cv, x + 22 * s, y - 22 * s, x - 22 * s, y + 22 * s, rgb, w, a, seed + 1, n=2)


# ---------------------------------------------------------------- example 1: the Powerball ticket
PRIZES = [(4, 38.32), (4, 91.98), (7, 701.33), (7, 579.76), (100, 14494.11), (100, 36525.17),
          (50000, 913129.18), (1000000, 11688053.52)]   # powerball.com prize chart, odds "1 in N"


def odds_s(n):
    return "{:,.0f}".format(n) if n >= 1000 else "{:.0f}".format(n)


def scene_lotto(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k0 = prog(t, T["lotto"], 0.35)
    ticket(cv, 330, 470, 1.0, -5 + 3 * math.sin(2 * t), k0, 600)
    hand(cv, "YOU PAY", 620, 380, 36, PENCIL, k0)
    hand(cv, "$2.00", 620, 460, 80, INK, k0)
    # rows: prize x odds = cents, written in one after another between "multiply" and "32"
    t0, t1 = A["multiply"] - 0.1, A["p32"] - 0.35
    step = max(0.2, (t1 - t0) / len(PRIZES))
    total = 0.0
    hand(cv, "PRIZE", 170, 660, 34, PENCIL, prog(t, t0 - 0.3, 0.3))
    hand(cv, "ODDS", 430, 660, 34, PENCIL, prog(t, t0 - 0.3, 0.3))
    hand(cv, "WORTH", 900, 660, 34, PENCIL, prog(t, t0 - 0.3, 0.3), align="r")
    for i, (pz, n) in enumerate(PRIZES):
        ki = prog(t, t0 + step * i, 0.25)
        if ki <= 0:
            continue
        c = 100 * pz / n
        total += c * min(1.0, ki * 1.5)
        y = 720 + 58 * i
        hand(cv, "${:,}".format(pz), 170, y, 42, INK, ki)
        hand(cv, "x  1 in " + odds_s(n), 400, y, 42, INK, ki)
        hand(cv, "{:.1f}¢".format(c), 900, y, 42, RED, ki, align="r")
    kt = prog(t, A["p32"] - 0.3, 0.3)
    seg(cv, 700, 1200, 910, 1202, RED, 5, kt, 610, n=3)
    hand(cv, "SMALL PRIZES", 620, 520, 36, PENCIL, prog(t, t0, 0.3))
    bump = max(0.0, 1 - abs(t - A["p32"]) / 0.2)
    sz = 80 * (1 + 0.08 * bump)
    shown = 32 if t >= A["p32"] else int(total)
    hand(cv, "{}¢".format(shown), 620, 520 + sz + 2, sz, RED, prog(t, t0, 0.3))
    hand(cv, "= 32¢", 900, 1262, 56, RED, kt, align="r")
    kj = prog(t, A["jackpot"] - 0.1, 0.3)
    if kj > 0:
        highlight(cv, 150, 1330, 780, 80, kj)
        hand(cv, "JACKPOT: 1 IN 292,201,338", 540, 1392, 52, INK, kj, align="c")
        ring(cv, 540, 1372, 420, 66, RED, 7, 1, 620, k=prog(t, A["p292"], 0.4))
    cv.restore()


# ---------------------------------------------------------------- example 2: the insurance plan on a laptop
def scene_plan(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k0 = prog(t, A["laptop"] - 0.3, 0.35)
    laptop(cv, 330, 600, 1.0, k0, 630)
    box(cv, 200, 650, 150, 60, RED, 4, k0, 631, fill=(255, 235, 225), fill_a=0.9)
    hand(cv, "$1,000", 275, 694, 40, RED, k0, align="c")
    kp = prog(t, A["laptop"] + 0.1, 0.3)
    hand(cv, "INSURANCE", 600, 380, 36, PENCIL, kp)
    hand(cv, "PLAN", 600, 418, 36, PENCIL, kp)
    v = 250 * prog(t, A["p25"] - 0.1, max(0.4, A["p250"] - A["p25"] + 0.2))
    bump = max(0.0, 1 - abs(t - A["p250"]) / 0.2)
    sz = 96 * (1 + 0.08 * bump)
    hand(cv, E.money(v), 600, 418 + sz + 4, sz, RED, kp)
    hand(cv, "= 25% OF THE PRICE", 600, 590, 38, PENCIL, prog(t, A["p25"] - 0.1, 0.3))
    # the formula, then the $250 bar splits: the store keeps at least half, the expected value is $125 or less
    kf = prog(t, A["chance"] - 0.5, 0.35)
    if kf > 0:
        highlight(cv, 150, 735, hand_w("EXPECTED VALUE =", 54) + 20, 60, kf)
        hand(cv, "EXPECTED VALUE =", 160, 780, 54, INK, kf)
        hand(cv, "CHANCE IT BREAKS  x  REPAIR COST", 160, 850, 46, INK, prog(t, A["chance"] - 0.1, 0.4))
    kb = prog(t, A["half"] - 0.6, 0.35)
    x0, x1, y0, h = 160, 920, 960, 110
    if kb > 0:
        hand(cv, "YOU PAY $250", 160, 940, 40, INK, kb)
        box(cv, x0, y0, (x1 - x0) * kb, h, INK, 6, 1, 640)
    ks = prog(t, A["half"] - 0.1, 0.5)
    if ks > 0:
        xm = (x0 + x1) / 2
        cv.drawRect(skia.Rect.MakeXYWH(x0 + 3, y0 + 3, (xm - x0) * ks - 3, h - 6), P((240, 140, 130), 0.8))
        hand(cv, "STORE KEEPS", x0 + 20, y0 + 72, 40, DARK, ks)
        seg(cv, xm, y0 - 20, xm, y0 + h + 20, RED, 5, ks, 641, n=3, dash=[12, 8])
        hand(cv, "AT LEAST $125", x0, y0 + h + 64, 42, RED, ks)
    kr = prog(t, A["p125"] - 0.1, 0.4)
    if kr > 0:
        xm = (x0 + x1) / 2
        cv.drawRect(skia.Rect.MakeXYWH(xm + 3, y0 + 3, (x1 - xm - 6) * kr, h - 6), P((150, 185, 235), 0.8))
        hand(cv, "EXPECTED VALUE", xm + 16, y0 + 72, 40, DARK, kr)
        hand(cv, "$125 OR LESS", x1, y0 + h + 64, 42, BLUE, kr, align="r")
    kc = prog(t, A["pay2"] - 0.1, 0.3)
    if kc > 0:
        hand(cv, "PAY $250", 160, 1290, 58, INK, kc)
        hand(cv, "FOR $125", 600, 1290, 58, BLUE, prog(t, A["avg2"] - 0.6, 0.3))
        ring(cv, 720, 1270, 150, 52, RED, 7, 1, 642, k=prog(t, A["avg2"] - 0.2, 0.4))
        hand(cv, "ON AVERAGE", 600, 1350, 38, PENCIL, prog(t, A["avg2"] - 0.2, 0.3))
    kn = prog(t, T["never"], 0.3)
    if kn > 0:
        hand(cv, "NEVER BUY ONE?", 540, 1480, 76, RED, kn, align="c", rot=-3)
    cv.restore()


# ---------------------------------------------------------------- the decision, part 1: BUY IT
def scene_buy(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["buy"] - 0.2, 0.3)
    check(cv, 170, 430, 1.4, k0, 650)
    hand(cv, "BUY THE PLAN IF...", 270, 440, 64, GREEN, k0)
    laptop(cv, 330, 760, 0.95, k0, 655, crack=prog(t, A["breaks"] - 0.05, 0.4))
    hand(cv, "MID-SEMESTER", 330, 860, 38, PENCIL, prog(t, A["breaks"] + 0.2, 0.3), align="c")
    ka = prog(t, A["afford"] - 0.15, 0.3)
    hand(cv, "NO $1,000", 600, 620, 52, INK, ka)
    hand(cv, "FOR A NEW ONE", 600, 680, 52, INK, ka)
    kd = prog(t, A["disaster"] - 0.15, 0.3)
    hand(cv, "EXPECTED VALUE =", 170, 1040, 52, INK, prog(t, A["bexp"] - 0.15, 0.3))
    hand(cv, "ONLY THE AVERAGE", 170, 1104, 52, INK, prog(t, A["average"] - 0.15, 0.3))
    hand(cv, "ONE BAD BREAK", 170, 1230, 72, RED, prog(t, A["bad"] - 0.15, 0.3))
    hand(cv, "= DISASTER", 170, 1310, 72, RED, kd)
    underline(cv, 170, 170 + hand_w("= DISASTER", 72), 1332, RED, 7, 1, 656, k=prog(t, A["disaster"], 0.35))
    cv.restore()


# ---------------------------------------------------------------- the decision, part 2: SKIP IT (you come out ahead)
def scene_skip(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["skip"] - 0.2, 0.3)
    cross(cv, 200, 420, 1.2, k0, 660)
    hand(cv, "SKIP THE PLAN IF...", 270, 440, 64, RED, k0)
    hand(cv, "TRUST THE EXPECTED VALUE", 170, 520, 42, GREEN, prog(t, A["trust"] - 0.15, 0.3))
    earbuds(cv, 290, 600, 1.1, prog(t, A["earbuds"] - 0.2, 0.3), 661)
    ke = prog(t, A["p10"] - 0.15, 0.3)
    hand(cv, "$10 PLAN", 520, 590, 52, INK, ke)
    hand(cv, "$40 EARBUDS", 520, 650, 52, INK, prog(t, A["earbuds"] - 0.15, 0.3))
    # ten skipped plans: each $10 box is crossed out and goes to YOU KEEP
    tk0 = A["ten"] - 0.2
    tk1 = A["p100"] - 0.1
    step = max(0.08, (tk1 - tk0) / 10)
    kept = 0
    for i in range(10):
        ki = prog(t, tk0 + step * i, 0.2)
        if ki <= 0:
            continue
        kept += 10
        x = 170 + 76 * (i % 5) + (0 if i < 5 else 0)
        y = 790 + (0 if i < 5 else 96)
        broken = i == 6 and t >= A["breaks2"] - 0.1
        box(cv, x, y, 64, 70, RED if broken else INK, 4, ki, 670 + i,
            fill=(255, 220, 210) if broken else (235, 240, 250), fill_a=0.85)
        hand(cv, "$10", x + 32, y + 46, 28, INK, ki, align="c")
        cross(cv, x + 32, y + 35, 0.9, ki * 0.8, 690 + i, rgb=PENCIL, w=4)
    if prog(t, tk0, 0.2) > 0:
        hand(cv, "10 PLANS SKIPPED", 170, 1030, 38, PENCIL, prog(t, tk0, 0.3))
    # YOU KEEP counter: +$100, then -$40 for the one broken thing, = $60 ahead
    kc = prog(t, tk0, 0.3)
    hand(cv, "YOU KEEP", 600, 790, 36, PENCIL, kc)
    v = kept
    kb = prog(t, A["p40b"] - 0.1, 0.35)
    if t >= A["breaks2"] - 0.1:
        hand(cv, "ONE BREAKS:", 600, 1010, 40, PENCIL, prog(t, A["breaks2"] - 0.1, 0.3))
        hand(cv, "- $40", 600, 1066, 56, RED, kb)
    if t >= A["p60"] - 0.15:
        v = 60
    bump = max(0.0, 1 - abs(t - A["p100"]) / 0.2) + max(0.0, 1 - abs(t - A["p60"]) / 0.2)
    sz = 96 * (1 + 0.08 * bump)
    hand(cv, "${}".format(v), 600, 790 + sz + 4, sz, GREEN if v else INK, kc)
    k60 = prog(t, A["p60"] - 0.1, 0.3)
    if k60 > 0:
        hand(cv, "STILL AHEAD", 600, 1130, 46, GREEN, k60)
        ring(cv, 665, 870, 105, 56, GREEN, 6, 1, 699, k=prog(t, A["p60"], 0.4))
    ko = prog(t, A["own"] - 0.2, 0.3)
    if ko > 0:
        highlight(cv, 150, 1225, 790, 150, ko)
        hand(cv, "BE YOUR OWN", 540, 1285, 62, INK, ko, align="c")
        hand(cv, "INSURANCE COMPANY", 540, 1355, 62, INK, ko, align="c")
    cv.restore()


# ---------------------------------------------------------------- adult life: same math, bigger numbers
def scene_adult(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["adult"] - 0.2, 0.3)
    hand(cv, "AS AN ADULT:", 170, 440, 64, INK, k0)
    hand(cv, "SAME MATH, BIGGER NUMBERS", 170, 510, 44, RED, prog(t, T["adult"] + 0.6, 0.3))
    rows = [("car", car, "CAR WARRANTY"), ("rental", key, "RENTAL CAR COUNTER"),
            ("deductible", card, "INSURANCE DEDUCTIBLE")]
    for i, (k, fn, lab) in enumerate(rows):
        ki = prog(t, A[k] - 0.25, 0.3)
        if ki <= 0:
            continue
        y = 720 + 260 * i
        fn(cv, 300, y, 1.0, ki, 710 + 10 * i)
        hand(cv, lab, 470, y - 40, 48, INK, ki)
        hand(cv, "BUY THE PLAN?", 470, y + 14, 38, PENCIL, ki)
    cv.restore()


# ---------------------------------------------------------------- the takeaway
def scene_close(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, A["replace"] - 0.6, 0.35)
    highlight(cv, 140, 430, 800, 190, k0)
    hand(cv, "COULD I REPLACE IT", 540, 505, 74, INK, k0, align="c")
    hand(cv, "TOMORROW?", 540, 590, 74, INK, k0, align="c")
    ky = prog(t, A["can"] - 0.1, 0.3)
    arrow(cv, 330, 680, 260, 820, GREEN, 7, ky, 720)
    hand(cv, "YES:", 250, 900, 64, GREEN, ky, align="c")
    hand(cv, "SKIP IT", 250, 975, 64, GREEN, ky, align="c")
    kn = prog(t, A["cant"] - 0.1, 0.3)
    arrow(cv, 750, 680, 820, 820, RED, 7, kn, 721)
    hand(cv, "NO:", 830, 900, 64, RED, kn, align="c")
    hand(cv, "BUY IT", 830, 975, 64, RED, kn, align="c")
    kr = prog(t, A["cant"] + 0.6, 0.4)
    hand(cv, "Insure what you", 540, 1180, 62, INK, kr, align="c")
    hand(cv, "can't afford to lose.", 540, 1250, 62, INK, kr, align="c")
    underline(cv, 230, 850, 1270, RED, 6, 1, 722, k=prog(t, A["cant"] + 0.9, 0.4))
    cv.restore()


def hook_stamp(cv, t, a=1.0):
    stamp(cv, ["EVERY TIME YOU", "CHECK OUT"], 540, 1080, pop(t, A["stamp"], 0.3), size=88, a=a)


def frame(t):
    N.set_boil(t)
    surf = skia.Surface(N.W, N.H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*PAPER))
    back = prog(t, T_BACK + 0.3, 0.45)
    tl = t if t < T_BACK else t - END
    a_a = max(win(t, -1, T["lotto"] + 0.1, 0, 0.2), back)
    hook_a = max(win(t, -1, A["stamp"] + 0.4, 0, 0.2), back)
    if a_a > 0:
        cv.saveLayer(None, P(PAPER, a_a))
        E.homework_page(cv, tl, CFG, hook_a, page_doodle)
        cv.restore()
    scene_lotto(cv, t, win(t, T["lotto"] - 0.1, T["plan1"] + 0.1, 0.25, 0.25))
    scene_plan(cv, t, win(t, T["plan1"], T["buy"] - 0.15, 0.25, 0.25))
    scene_buy(cv, t, win(t, T["buy"] - 0.3, T["skip"] - 0.1, 0.25, 0.25))
    scene_skip(cv, t, win(t, T["skip"] - 0.3, T["adult"] - 0.1, 0.25, 0.25))
    scene_adult(cv, t, win(t, T["adult"] - 0.3, T["close"] - 0.1, 0.25, 0.25))
    scene_close(cv, t, win(t, T["close"] - 0.3, T_BACK + 0.75, 0.25, 0.3))
    hook_stamp(cv, t, win(t, A["stamp"], T["lotto"] + 0.1, 0, 0.25))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


if __name__ == "__main__":
    E.run(frame, END, HERE, "073", [0, A["stamp"] + 0.4, A["add"], A["p32"] + 0.4, A["p292"] + 0.5,
                                     A["p250"] + 0.4, A["p125"] + 0.5, A["avg2"] + 0.5, T["never"] + 0.8, A["afford"] + 0.4,
                                     A["disaster"] + 0.6, A["p100"] + 0.3, A["p60"] + 0.6, A["own"] + 0.6,
                                     A["deductible"] + 0.6, A["cant"] + 1.2, T_BACK + 0.4, END - 1 / FPS])
