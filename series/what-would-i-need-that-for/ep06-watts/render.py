"""Episode 6 "What would I ever need watts for?" (series "What would I need that for?" #6, made 11 Dec 2026 as 080).
The 10 Dec formula: hook + red stamp "EVERY TIME YOU PLUG SOMETHING IN", two teen examples (a 1,500 W space heater
+ a 1,800 W hair dryer on one 15-amp bedroom circuit = 27.5 amps, the breaker trips to protect the wires; one night
of the heater = 12 kWh = $2.18 at the US average price), the decision (heat one room with the thermostat down =
saves; the house stays warm too = +$65 a month), the adult beat (your first apartment's electric bill), the takeaway
(check the watts), seamless loop. Facts and sources: lines.py.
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

# Kalam's "1" looks like an "I" ("15 A" reads "IS A"): every "1" gets a small hand-drawn foot, like a written 1.
_hand0 = N.hand


def hand(cv, s, x, y, size, rgb=INK, a=1.0, align="l", rot=0.0, bold=True):
    w = _hand0(cv, s, x, y, size, rgb, a, align, rot, bold)
    if a <= 0 or "1" not in s:
        return w
    f = skia.Font(N.HAND if bold else N.HAND_R, size)
    x0 = x - w / 2 if align == "c" else x - w if align == "r" else x
    cv.save()
    cv.translate(x, y)
    cv.rotate(rot)
    cv.translate(-x, -y)
    p = P(rgb, a, stroke=max(2.0, size * 0.085))
    for i, ch in enumerate(s):
        if ch == "1":
            xi = x0 + f.measureText(s[:i])
            cx = xi + size * 0.113          # the stem's center (measured on Kalam Bold and Regular)
            cv.drawLine(cx - size * 0.11, y - size * 0.03, cx + size * 0.11, y - size * 0.03, p)
    cv.restore()
    return w


N.hand = hand
E.hand = hand

FPS = E.FPS
T_BACK = END - 0.8
EP = 6
A = dict(
    every=wt("answer", "every"), plug0=wt("answer", "plug"),
    h_watts=wt("heater", "watts"), h_amps=wt("heater", "amps"), h_1500=wt("heater", "1"), h_space=wt("heater", "space"),
    h_120=wt("heater", "120"), h_pulls=wt("heater", "pulls"), h_12=wt("heater", "12"),
    d_plug=wt("dryer", "plug"), d_1800=wt("dryer", "1"), d_dryer=wt("dryer", "hairdryer"), d_same=wt("dryer", "same"),
    d_tog=wt("dryer", "together"), d_27=wt("dryer", "27"),
    t_15=wt("trip", "15"), t_breaker=wt("trip", "breaker"), t_trips=wt("trip", "trips"), t_wires=wt("trip", "wires"),
    t_over=wt("trip", "overheating"),
    c_hours=wt("cost", "hours"), c_8=wt("cost", "eight"), c_12=wt("cost", "12"), c_kwh=wt("cost", "kilowatt"),
    p_18=wt("price", "18"), p_avg=wt("price", "average"), p_2=wt("price", "2"), p_night=wt("price", "night"),
    p_65=wt("price", "65"), p_month=wt("price", "month"),
    s_saves=wt("save", "saves"), s_thermo=wt("save", "thermostat"), s_down=wt("save", "down"), s_only=wt("save", "only"),
    s_room=wt("save", "room"),
    w_whole=wt("waste", "whole"), w_warm=wt("waste", "warm"), w_adds=wt("waste", "adds"), w_65=wt("waste", "65"),
    a_first=wt("adult", "first"), a_bill=wt("adult", "bill"), a_every=wt("adult", "everything"), a_name=wt("adult", "name"),
    k_heat=wt("close", "heat"), k_check=wt("close", "check"), k_watts=wt("close", "watts"), k_plug=wt("close", "plug"),
)
A["stamp"] = A["every"] - 0.05
CFG = dict(title="Physics homework: P = V x I",
           probs=["1)  60 W / 120 V = 0.5 A", "2)  1,200 W / 120 V = 10 A", "3)  100 W x 10 h = 1 kWh",
                  "4)  P = V x I"],
           checks=3, hook1="WHAT WOULD I EVER NEED", hook2="WATTS FOR?", hl="WATTS", size1=76, size2=120)
BLUE = (60, 110, 200)
WARM = (255, 196, 120)
COOL = (196, 220, 246)
ORANGE = (236, 120, 40)
PRICE = 0.1817   # EIA Electric Power Monthly, US residential, Sep 2026, $/kWh


# ---------------------------------------------------------------- doodles
def outlet(cv, cx, cy, s=1.0, a=1.0, seed=0):
    """A US duplex wall outlet (two sockets: two slots + a round ground hole each)."""
    if a <= 0:
        return
    box(cv, cx - 60 * s, cy - 95 * s, 120 * s, 190 * s, INK, 6, a, seed, fill=(244, 240, 228), fill_a=0.95)
    for dy in (-45, 45):
        y = cy + dy * s
        seg(cv, cx - 18 * s, y - 22 * s, cx - 18 * s, y + 2 * s, INK, 7, a, seed + 1 + dy, n=1)
        seg(cv, cx + 18 * s, y - 22 * s, cx + 18 * s, y + 2 * s, INK, 7, a, seed + 2 + dy, n=1)
        circ(cv, cx, y + 22 * s, 8 * s, INK, 5, a, seed + 3 + dy, n=10)


def heat_waves(cv, x, y, w, t, a=1.0, seed=0, n=3, h=120, rgb=ORANGE):
    """Wavy heat lines rising above a heater; periodic in t (1 s), so the loop never jumps."""
    if a <= 0:
        return
    for i in range(n):
        xx = x + w * (i + 0.5) / n
        ph = (t * 1.0 + i / n) % 1.0
        yy = y - ph * 40
        aa = a * (1 - ph) * 0.9 + a * 0.1
        pts = [(xx + 12 * math.sin(2 * math.pi * (k / 6 + ph)), yy - h * k / 6) for k in range(7)]
        line(cv, pts, rgb, 5, aa, seed + i, amp=0.8)


def heater(cv, cx, cy, s=1.0, a=1.0, seed=0, on=1.0, t=0.0):
    """A plug-in space heater (cx, cy = bottom center), grille glowing when on."""
    if a <= 0:
        return
    w, h = 190 * s, 230 * s
    box(cv, cx - w / 2, cy - h, w, h, INK, 6, a, seed, fill=(226, 226, 232), fill_a=0.9)
    gx, gy, gw, gh = cx - w / 2 + 20 * s, cy - h + 24 * s, w - 40 * s, h - 80 * s
    if on > 0:
        cv.drawRect(skia.Rect.MakeXYWH(gx, gy, gw, gh), P(WARM, a * on * 0.85))
    for k in range(5):
        yy = gy + gh * (k + 0.5) / 5
        seg(cv, gx + 6 * s, yy, gx + gw - 6 * s, yy, RED if on > 0.5 else INK, 4, a, seed + 1 + k, n=4)
    circ(cv, cx - 40 * s, cy - 30 * s, 12 * s, INK, 4, a, seed + 8, n=12)
    circ(cv, cx + 40 * s, cy - 30 * s, 12 * s, INK, 4, a, seed + 9, n=12)
    if on > 0:
        heat_waves(cv, cx - w / 2, cy - h - 10 * s, w, t, a * on, seed + 20, h=90 * s)


def cord(cv, x0, y0, x1, y1, a=1.0, seed=0, sag=60):
    pts = []
    for k in range(9):
        u = k / 8
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * math.sin(math.pi * u)))
    line(cv, pts, DARK, 5, a, seed, amp=1.0)


def plug(cv, x, y, s=1.0, a=1.0, seed=0):
    """A plug head pointing right, prongs at x (right edge)."""
    box(cv, x - 60 * s, y - 24 * s, 44 * s, 48 * s, DARK, 5, a, seed, fill=(80, 80, 90), fill_a=0.9)
    seg(cv, x - 16 * s, y - 12 * s, x, y - 12 * s, DARK, 5, a, seed + 1, n=1)
    seg(cv, x - 16 * s, y + 12 * s, x, y + 12 * s, DARK, 5, a, seed + 2, n=1)


def hair_dryer(cv, cx, cy, s=1.0, a=1.0, seed=0, blow=0.0, t=0.0):
    """A hair dryer seen from the side (cx, cy = where the handle meets the body)."""
    if a <= 0:
        return
    box(cv, cx - 90 * s, cy - 70 * s, 160 * s, 70 * s, INK, 6, a, seed, fill=(250, 200, 210), fill_a=0.9)
    line(cv, [(cx + 70 * s, cy - 70 * s), (cx + 110 * s, cy - 60 * s), (cx + 110 * s, cy - 10 * s),
              (cx + 70 * s, cy)], INK, 6, a, seed + 1, close=True)
    circ(cv, cx - 90 * s, cy - 35 * s, 35 * s, INK, 6, a, seed + 2, fill=(250, 200, 210), n=16)
    line(cv, [(cx - 40 * s, cy), (cx - 10 * s, cy), (cx - 20 * s, cy + 100 * s), (cx - 50 * s, cy + 100 * s)],
         INK, 6, a, seed + 3, close=True)
    if blow > 0:
        for i in range(3):
            ph = (t * 2.0 + i / 3) % 1.0
            x = cx + 125 * s + 70 * ph * s
            yy = cy - 55 * s + 22 * i * s
            seg(cv, x, yy, x + 40 * s, yy, ORANGE, 5, a * blow * (1 - ph), seed + 10 + i, n=2)


def breaker_panel(cv, x, y, s=1.0, a=1.0, seed=0, flip=0.0):
    """A breaker panel with 6 switches; the third (BEDROOM 15) flips to OFF with flip 0..1."""
    if a <= 0:
        return
    w, h = 390 * s, 520 * s
    box(cv, x, y, w, h, INK, 7, a, seed, fill=(222, 224, 230), fill_a=0.9)
    labels = ["KITCHEN 20", "BATH 20", "BEDROOM 15", "LIVING 15", "LAUNDRY 20", "HALL 15"]
    for i, lab in enumerate(labels):
        yy = y + 50 * s + 76 * i * s
        bx = x + 26 * s
        box(cv, bx, yy, 80 * s, 50 * s, INK, 5, a, seed + 1 + i, fill=(245, 245, 248), fill_a=1)
        off = flip if i == 2 else 0.0
        hx = bx + 50 * s - 30 * s * off
        cv.drawRect(skia.Rect.MakeXYWH(hx - 2 * s, yy + 8 * s, 24 * s, 34 * s),
                    P(RED if (i == 2 and off > 0.5) else DARK, a))
        hand(cv, lab, bx + 100 * s, yy + 38 * s, 30 * s, RED if (i == 2 and flip > 0) else INK, a)


def clock(cv, cx, cy, r, a=1.0, seed=0, hours=0.0):
    """A wall clock whose hour hand starts at 10 and sweeps `hours` hours."""
    if a <= 0:
        return
    circ(cv, cx, cy, r, INK, 7, a, seed, fill=(250, 250, 252), n=28)
    for k in range(12):
        ang = 2 * math.pi * k / 12
        seg(cv, cx + 0.82 * r * math.sin(ang), cy - 0.82 * r * math.cos(ang),
            cx + 0.95 * r * math.sin(ang), cy - 0.95 * r * math.cos(ang), INK, 4, a, seed + 1 + k, n=1)
    ha = 2 * math.pi * (10 + hours) / 12
    ma = 2 * math.pi * hours
    # the swept night (a pale wedge from 10 o'clock)
    if hours > 0:
        p = skia.Path()
        p.moveTo(cx, cy)
        p.arcTo(skia.Rect.MakeLTRB(cx - 0.8 * r, cy - 0.8 * r, cx + 0.8 * r, cy + 0.8 * r),
                (10 / 12) * 360 - 90, hours / 12 * 360, False)
        p.close()
        cv.drawPath(p, P(HILITE, 0.5 * a))
    seg(cv, cx, cy, cx + 0.5 * r * math.sin(ha), cy - 0.5 * r * math.cos(ha), INK, 9, a, seed + 20, n=2)
    seg(cv, cx, cy, cx + 0.75 * r * math.sin(ma), cy - 0.75 * r * math.cos(ma), INK, 5, a, seed + 21, n=2)


def house(cv, x, y, s=1.0, a=1.0, seed=0, warm=(1, 1, 1, 1), heater_room=None, t=0.0):
    """A house cut open: 4 rooms (2 up, 2 down); warm[i] 0..1 colours room i warm (else cool)."""
    if a <= 0:
        return
    w, h = 560 * s, 400 * s
    rooms = [(x, y, w / 2, h / 2), (x + w / 2, y, w / 2, h / 2), (x, y + h / 2, w / 2, h / 2),
             (x + w / 2, y + h / 2, w / 2, h / 2)]
    for i, (rx, ry, rw, rh) in enumerate(rooms):
        k = warm[i]
        c = tuple(int(COOL[j] + (WARM[j] - COOL[j]) * k) for j in range(3))
        cv.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, rh), P(c, a * 0.85))
    line(cv, [(x - 30 * s, y), (x + w / 2, y - 170 * s), (x + w + 30 * s, y)], INK, 7, a, seed)
    box(cv, x, y, w, h, INK, 7, a, seed + 1)
    seg(cv, x + w / 2, y, x + w / 2, y + h, INK, 5, a, seed + 2)
    seg(cv, x, y + h / 2, x + w, y + h / 2, INK, 5, a, seed + 3)
    if heater_room is not None:
        rx, ry, rw, rh = rooms[heater_room]
        heater(cv, rx + rw * 0.3, ry + rh - 12 * s, 0.42 * s, a, seed + 10, on=1.0, t=t)
        # a bed
        box(cv, rx + rw * 0.55, ry + rh - 60 * s, rw * 0.38, 46 * s, INK, 5, a, seed + 11, fill=(255, 255, 255),
            fill_a=0.9)


def thermostat(cv, cx, cy, temp, a=1.0, seed=0, rgb=INK):
    if a <= 0:
        return
    circ(cv, cx, cy, 80, INK, 7, a, seed, fill=(250, 250, 252), n=24)
    hand(cv, temp, cx, cy + 20, 50, rgb, a, align="c")


def check(cv, x, y, s, a, seed):
    line(cv, [(x, y), (x + 18 * s, y + 18 * s), (x + 54 * s, y - 30 * s)], GREEN, 9, a, seed)


def cross(cv, x, y, s, a, seed, rgb=RED, w=9):
    seg(cv, x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s, rgb, w, a, seed, n=2)
    seg(cv, x + 22 * s, y - 22 * s, x - 22 * s, y + 22 * s, rgb, w, a, seed + 1, n=2)


def page_doodle(cv, t):
    """Frame-0 motion: a plug slides into the outlet and the heater starts glowing (continuous over the loop)."""
    seg(cv, 140, 1450, 1000, 1452, PENCIL, 4, 1, 701, n=8)
    heater(cv, 300, 1448, 0.8, 1, 700, on=prog(t, 1.75, 0.3), t=t)
    outlet(cv, 820, 1330, 0.75, 1, 710)
    px = 790 - max(0.0, 1.8 - t) * 110          # slides right, reaches the socket at t = 1.8 s
    cord(cv, 380, 1420, px - 60, 1300 + 18, 1, 711, sag=50)
    plug(cv, px, 1300 + 6, 0.75, 1, 712)


# ---------------------------------------------------------------- example 1: amps on one circuit
def amp_counter(t):
    if t < A["h_12"] - 0.6:
        return 0.0
    if t < A["d_27"] - 0.9:
        return 12.5 * prog(t, A["h_12"] - 0.6, 0.6)
    return 12.5 + 15.0 * prog(t, A["d_27"] - 0.9, 0.9)


def scene_amps(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k0 = prog(t, A["h_watts"] - 0.2, 0.35)
    highlight(cv, 150, 318, hand_w("WATTS = VOLTS x AMPS", 60) + 24, 70, k0)
    hand(cv, "WATTS = VOLTS x AMPS", 160, 370, 60, INK, k0)
    hand(cv, "P = V x I", 160, 440, 44, PENCIL, prog(t, A["h_amps"], 0.3))
    # outlet + heater, then the hair dryer on the same outlet
    kh = prog(t, A["h_1500"] - 0.2, 0.35)
    ko = prog(t, A["h_1500"] - 0.3, 0.3)
    outlet(cv, 300, 650, 1.2, ko, 600)
    hand(cv, "120 V", 390, 640, 44, INK, prog(t, A["h_120"] - 0.15, 0.3))
    hand(cv, "OUTLET", 390, 690, 36, PENCIL, prog(t, A["h_120"] - 0.15, 0.3))
    if kh > 0:
        heater(cv, 250, 1150, 1.0, kh, 610, on=prog(t, A["h_pulls"] - 0.1, 0.3), t=t)
        cord(cv, 345, 1100, 322, 704, kh, 612, sag=-40)
        hand(cv, "1,500 W", 250, 1205, 44, INK, kh, align="c")
    kd = prog(t, A["d_1800"] - 0.2, 0.35)
    if kd > 0:
        hair_dryer(cv, 600, 1060, 1.0, kd, 620, blow=prog(t, A["d_dryer"], 0.3), t=t)
        cord(cv, 565, 1160, 322, 596, kd, 622, sag=-70)
        hand(cv, "1,800 W", 600, 1205, 44, INK, kd, align="c")
    # running number: AMPS ON THIS CIRCUIT
    kc = prog(t, A["h_pulls"] - 0.5, 0.3)
    v = amp_counter(t)
    over = v > 15.0
    bump = max(0.0, 1 - abs(t - A["h_12"]) / 0.2) + max(0.0, 1 - abs(t - A["d_27"]) / 0.2)
    E.counter(cv, "AMPS ON", "{:.1f} A".format(v), x=640, y=520, rgb=RED if over else INK, a=kc, size=92, bump=bump,
              label2="THIS CIRCUIT")
    # the calculations
    hand(cv, "1,500 W / 120 V = 12.5 A", 160, 1282, 46, INK, prog(t, A["h_12"] - 0.3, 0.3))
    hand(cv, "1,800 W / 120 V = 15 A", 160, 1344, 46, INK, prog(t, A["d_same"] - 0.3, 0.3))
    k27 = prog(t, A["d_27"] - 0.3, 0.3)
    hand(cv, "12.5 A + 15 A = 27.5 A", 160, 1406, 46, RED, k27)
    underline(cv, 160, 160 + hand_w("12.5 A + 15 A = 27.5 A", 46), 1422, RED, 6, 1, 640,
              k=prog(t, A["d_27"], 0.35))
    # the bar: 0-30 A, limit at 15 A
    kb = prog(t, A["h_pulls"] - 0.4, 0.3)
    if kb > 0:
        x0, x1, y0, h = 600, 920, 760, 60
        box(cv, x0, y0, (x1 - x0) * kb, h, INK, 5, 1, 650)
        fx = (x1 - x0) * min(v, 30) / 30
        if fx > 4:
            cv.drawRect(skia.Rect.MakeXYWH(x0 + 3, y0 + 3, min(fx, (x1 - x0) / 2) - 3, h - 6), P(COOL, 0.95 * kb))
            if fx > (x1 - x0) / 2:
                cv.drawRect(skia.Rect.MakeXYWH(x0 + (x1 - x0) / 2, y0 + 3, fx - (x1 - x0) / 2 - 3, h - 6),
                            P((240, 140, 130), 0.95 * kb))
        xm = (x0 + x1) / 2
        seg(cv, xm, y0 - 24, xm, y0 + h + 24, RED, 5, kb, 651, n=3, dash=[12, 8])
        hand(cv, "LIMIT 15 A", xm, y0 + h + 66, 38, RED, kb, align="c")
    if over and t > A["d_27"] - 0.1:
        hand(cv, "OVER!", 790, 975, 70, RED, prog(t, A["d_27"], 0.25), align="c", rot=-6)
    cv.restore()


# ---------------------------------------------------------------- example 1, why: the breaker protects the wires
def scene_trip(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["trip"] - 0.2, 0.3)
    hand(cv, "BEDROOM CIRCUIT:", 160, 400, 58, INK, k0)
    hand(cv, "15 A", 160 + hand_w("BEDROOM CIRCUIT: ", 58), 400, 58, RED, prog(t, A["t_15"] - 0.15, 0.3))
    hand(cv, "27.5 A IS WAY OVER", 160, 466, 44, PENCIL, prog(t, A["t_15"] + 0.2, 0.3))
    flip = prog(t, A["t_trips"] - 0.05, 0.15)
    breaker_panel(cv, 170, 560, 1.0, prog(t, T["trip"] + 0.2, 0.3), 660, flip=flip)
    if flip > 0:
        hand(cv, "CLICK!", 300, 1150, 84, RED, pop(t, A["t_trips"], 0.3), align="c", rot=-8)
    # the wire inside the wall: hot before the trip, cool after
    kw = prog(t, T["trip"] + 0.5, 0.3)
    if kw > 0:
        wx, wy, ww, wh = 600, 600, 320, 420
        cv.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), P((236, 226, 206), 0.9 * kw))
        box(cv, wx, wy, ww, wh, INK, 5, kw, 670)
        hand(cv, "INSIDE THE WALL", wx + ww / 2, wy - 20, 34, PENCIL, kw, align="c")
        hot = 1 - flip
        pts = [(wx + 40, wy + 60), (wx + 120, wy + 140), (wx + 60, wy + 230), (wx + 180, wy + 300),
               (wx + 120, wy + 380)]
        c = tuple(int(DARK[j] + (ORANGE[j] - DARK[j]) * hot) for j in range(3))
        line(cv, pts, c, 12, kw, 671, amp=1.0)
        if hot > 0.05:
            heat_waves(cv, wx + 150, wy + 260, 150, t, kw * hot, 672, n=3, h=100, rgb=RED)
    kp = prog(t, A["t_wires"] - 0.5, 0.3)
    if kp > 0:
        highlight(cv, 150, 1225, 790, 160, kp)
        hand(cv, "A SAFETY SWITCH:", 540, 1290, 62, INK, kp, align="c")
        hand(cv, "NO OVERHEATED WIRES", 540, 1362, 62, INK, prog(t, A["t_over"] - 0.15, 0.3), align="c")
    cv.restore()


# ---------------------------------------------------------------- example 2: what one night of the heater costs
def scene_cost(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv, grid=True)
    k0 = prog(t, T["cost"] - 0.2, 0.35)
    highlight(cv, 150, 322, hand_w("WATTS x HOURS = ENERGY", 52) + 24, 64, k0)
    hand(cv, "WATTS x HOURS = ENERGY", 160, 370, 52, INK, k0)
    hand(cv, "(WHAT YOU PAY FOR)", 160, 430, 40, PENCIL, prog(t, A["c_hours"] + 0.6, 0.3))
    # the clock sweeps 10 PM to 6 AM while the cost counter climbs
    kcl = prog(t, A["c_8"] - 0.6, 0.3)
    hrs = 8 * prog(t, A["c_8"] - 0.1, max(0.8, A["c_kwh"] - A["c_8"] + 0.3))
    clock(cv, 330, 680, 150, kcl, 680, hours=hrs)
    hand(cv, "10 PM - 6 AM", 330, 885, 40, PENCIL, kcl, align="c")
    heater(cv, 780, 1080, 0.7, kcl, 685, on=1.0, t=t)
    kwh = 1.5 * hrs
    cost = kwh * PRICE
    bump = max(0.0, 1 - abs(t - A["c_12"]) / 0.2) + max(0.0, 1 - abs(t - A["p_2"]) / 0.2)
    E.counter(cv, "HEATER COST", "${:.2f}".format(cost), x=600, y=520, rgb=RED, a=kcl, size=100, bump=bump,
              label2="TONIGHT")
    hand(cv, "{:.1f} kWh".format(kwh), 600, 750, 52, INK, kcl)
    # the calculation
    hand(cv, "1,500 W x 8 h = 12,000 Wh", 160, 1212, 46, INK, prog(t, A["c_8"] - 0.2, 0.3))
    hand(cv, "= 12 kWh", 160, 1274, 46, INK, prog(t, A["c_12"] - 0.2, 0.3))
    kp = prog(t, A["p_18"] - 0.3, 0.3)
    hand(cv, "x 18¢ PER kWh", 420, 1274, 46, INK, kp)
    hand(cv, "US AVERAGE, EIA, SEP 2026: 18.17¢", 160, 1150, 34, PENCIL, prog(t, A["p_avg"] - 0.2, 0.3))
    kn = prog(t, A["p_2"] - 0.2, 0.3)
    hand(cv, "= $2.18 A NIGHT", 160, 1344, 56, RED, kn)
    km = prog(t, A["p_65"] - 0.3, 0.3)
    if km > 0:
        hand(cv, "x 30 NIGHTS", 160, 1428, 46, INK, km)
        wm = hand_w("= $65 A MONTH", 56)
        hand(cv, "= $65 A MONTH", 480, 1428, 56, RED, km)
        ring(cv, 480 + wm / 2, 1410, wm / 2 + 28, 44, RED, 7, 1, 690, k=prog(t, A["p_month"] - 0.2, 0.4))
    cv.restore()


# ---------------------------------------------------------------- the decision, part 1: it saves money
def scene_save(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["save"] - 0.2, 0.3)
    check(cv, 170, 410, 1.4, k0, 700)
    hand(cv, "SAVES MONEY IF...", 270, 420, 64, GREEN, k0)
    kd = prog(t, A["s_down"] - 0.2, 0.3)
    warm_rest = 1 - kd
    ko = prog(t, A["s_only"] - 0.2, 0.4)
    house(cv, 260, 760, 1.0, k0, 705, warm=(max(warm_rest, ko), warm_rest, warm_rest, warm_rest),
          heater_room=0 if ko > 0 else None, t=t)
    kt = prog(t, A["s_thermo"] - 0.3, 0.3)
    thermostat(cv, 200, 1330, "68°F" if kd < 0.5 else "62°F", kt, 706, rgb=INK if kd < 0.5 else BLUE)
    hand(cv, "THERMOSTAT DOWN", 310, 1320, 46, INK, kt)
    hand(cv, "HEAT ONLY YOUR ROOM", 310, 1390, 46, RED, ko)
    cv.restore()


# ---------------------------------------------------------------- the decision, part 2: it only adds
def scene_waste(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["waste"] - 0.2, 0.3)
    cross(cv, 200, 405, 1.2, k0, 720)
    hand(cv, "JUST ADDS IF...", 270, 420, 64, RED, k0)
    kw = prog(t, A["w_warm"] - 0.3, 0.4)
    house(cv, 260, 760, 1.0, k0, 725, warm=(1, kw, kw, kw), heater_room=0, t=t)
    thermostat(cv, 200, 1330, "68°F", k0, 726)
    hand(cv, "WHOLE HOUSE STAYS WARM", 310, 1320, 46, INK, prog(t, A["w_whole"] - 0.2, 0.3))
    ka = prog(t, A["w_65"] - 0.2, 0.3)
    if ka > 0:
        hand(cv, "+$65 A MONTH", 540, 1430, 84, RED, pop(t, A["w_65"] - 0.2, 0.3), align="c", rot=-4)
    cv.restore()


# ---------------------------------------------------------------- adult life: your first apartment's bill
def scene_adult(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, T["adult"] - 0.2, 0.3)
    hand(cv, "YOUR FIRST APARTMENT", 160, 420, 62, INK, k0)
    kb = prog(t, A["a_bill"] - 0.4, 0.35)
    if kb > 0:
        x, y, w, h = 170, 520, 740, 820
        box(cv, x, y, w, h, INK, 7, kb, 740, fill=(255, 255, 255), fill_a=0.95)
        hand(cv, "ELECTRIC BILL", x + 40, y + 90, 60, INK, kb)
        seg(cv, x + 40, y + 120, x + w - 40, y + 120, INK, 4, kb, 741, n=5)
        rows = [("SPACE HEATER", "1,500 W"), ("FRIDGE", "150 W"), ("LAPTOP", "60 W"), ("LIGHTS", "10 W")]
        for i, (nm, wv) in enumerate(rows):
            ki = prog(t, A["a_every"] - 0.3 + 0.18 * i, 0.25)
            yy = y + 200 + 74 * i
            hand(cv, nm, x + 40, yy, 46, INK, ki)
            hand(cv, wv, x + w - 40, yy, 46, PENCIL, ki, align="r")
        kf = prog(t, A["a_every"] + 0.6, 0.3)
        seg(cv, x + 40, y + 520, x + w - 40, y + 520, INK, 4, kf, 742, n=5)
        hand(cv, "WATTS x HOURS x PRICE", x + 40, y + 590, 46, RED, kf)
        kn = prog(t, A["a_name"] - 0.3, 0.3)
        hand(cv, "TO: YOU", x + 40, y + 730, 72, INK, kn)
        ring(cv, x + 40 + hand_w("TO: YOU", 72) / 2, y + 705, hand_w("TO: YOU", 72) / 2 + 40, 56, RED, 7, 1, 743,
             k=prog(t, A["a_name"], 0.4))
    cv.restore()


# ---------------------------------------------------------------- the takeaway
def scene_close(cv, t, a=1.0):
    if a <= 0:
        return
    cv.saveLayer(None, P(PAPER, a))
    N.paper(cv)
    k0 = prog(t, A["k_heat"] - 0.5, 0.35)
    hand(cv, "IT MAKES HEAT?", 540, 470, 76, INK, k0, align="c")
    kc = prog(t, A["k_check"] - 0.2, 0.35)
    highlight(cv, 140, 525, 800, 110, kc)
    hand(cv, "CHECK THE WATTS", 540, 610, 88, RED, kc, align="c")
    # an appliance rating label
    kl = prog(t, A["k_check"] - 0.1, 0.35)
    if kl > 0:
        x, y, w, h = 230, 720, 620, 400
        box(cv, x, y, w, h, DARK, 6, kl, 750, fill=(236, 238, 242), fill_a=0.95)
        hand(cv, "SPACE HEATER", x + w / 2, y + 80, 52, DARK, kl, align="c")
        hand(cv, "120 V   60 Hz", x + w / 2, y + 170, 50, DARK, kl, align="c")
        hand(cv, "12.5 A", x + w / 2, y + 250, 50, DARK, kl, align="c")
        hand(cv, "1500 W", x + w / 2, y + 350, 80, DARK, kl, align="c")
        ring(cv, x + w / 2, y + 322, 170, 62, RED, 8, 1, 751, k=prog(t, A["k_watts"] - 0.1, 0.4))
    hand(cv, "BEFORE YOU PLUG IT IN", 540, 1260, 56, INK, prog(t, A["k_plug"] - 0.5, 0.3), align="c")
    cv.restore()


def hook_stamp(cv, t, a=1.0):
    lines = ["EVERY TIME YOU", "PLUG SOMETHING IN"]
    size = min(88, 88 * 760 / (max(hand_w(l, 88) for l in lines) + 72))
    stamp(cv, lines, 540, 1080, pop(t, A["stamp"], 0.3), size=size, a=a)


def frame(t):
    N.set_boil(t)
    surf = skia.Surface(N.W, N.H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(*PAPER))
    back = prog(t, T_BACK + 0.3, 0.45)
    tl = t if t < T_BACK else t - END
    a_a = max(win(t, -1, T["heater"] + 0.1, 0, 0.2), back)
    hook_a = max(win(t, -1, A["stamp"] + 0.4, 0, 0.2), back)
    if a_a > 0:
        cv.saveLayer(None, P(PAPER, a_a))
        E.homework_page(cv, tl, CFG, hook_a, page_doodle)
        cv.restore()
    scene_amps(cv, t, win(t, T["heater"] - 0.1, T["trip"] - 0.1, 0.25, 0.25))
    scene_trip(cv, t, win(t, T["trip"] - 0.3, T["cost"] - 0.1, 0.25, 0.25))
    scene_cost(cv, t, win(t, T["cost"] - 0.3, T["save"] - 0.1, 0.25, 0.25))
    scene_save(cv, t, win(t, T["save"] - 0.3, T["waste"] - 0.1, 0.25, 0.25))
    scene_waste(cv, t, win(t, T["waste"] - 0.3, T["adult"] - 0.1, 0.25, 0.25))
    scene_adult(cv, t, win(t, T["adult"] - 0.3, T["close"] - 0.1, 0.25, 0.25))
    scene_close(cv, t, win(t, T["close"] - 0.3, T_BACK + 0.75, 0.25, 0.3))
    hook_stamp(cv, t, win(t, A["stamp"], T["heater"] + 0.1, 0, 0.25))
    N.series_tag(cv, EP)
    N.B.watermark(cv)
    return surf


if __name__ == "__main__":
    E.run(frame, END, HERE, "080", [0, 1.9, A["stamp"] + 0.4, A["h_12"] + 0.4, A["d_27"] + 0.6, A["t_trips"] + 0.4,
                                     A["t_over"] + 0.5, A["c_12"] + 0.3, A["p_month"] + 0.5, A["s_room"] + 0.5,
                                     A["w_65"] + 0.5, A["a_name"] + 0.5, A["k_plug"] + 0.4, T_BACK + 0.4,
                                     END - 1 / FPS])
