"""044 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v044.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)
rng = np.random.default_rng(44)

# ---------------------------------------------------------------- bed: Dm Bb F C, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(50, 57, 62, 65), (46, 53, 58, 62), (53, 57, 60, 65), (48, 55, 60, 64)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.2 if t < A["stakes"] else 0.26
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1500, seed=k), gain=g)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT):
    quiet = b < A["stakes"] or (A["noon"] - 0.2 < b < A["year"])
    if not quiet:
        m.add(b, kick(0.3), gain=0.11)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if T["count"] <= b < T["ninth"] or T["plants"] <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.04, pan=0.3)

# ---------------------------------------------------------------- hook: hit at 0, the bars slam in (stakes)
hook_sfx(m, reveal=A["stakes"], gain=0.85)
for j in range(2):
    m.add(A["stakes"] + 0.18 * j, whoosh(0.3, 600, 2600, seed=3 + j), gain=0.14)
# the count: 1.33 TW stamps in
m.add(A["tw"] - 0.3, riser(0.3, 400, 2400), gain=0.14)
m.add(A["tw"], sub_boom(0.9, 46), gain=0.45)
m.add(A["tw"], snare(), gain=0.14)
for j, n in enumerate([74, 77, 81]):
    m.add(A["tw"] + 0.05 + j * 0.05, bell(mtof(n), 1.0, 0.4), gain=0.08, verb=0.4)
# 700 W, 1.9 vs 1.4 billion
m.add(A["w700"], pluck(mtof(79), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["bn19"], pluck(mtof(84), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["bn14"], pluck(mtof(77), 0.6, 0.6), gain=0.12, verb=0.3)
# one in nine
for j in range(9):
    m.add(T["ninth"] + 0.05 * j, click(1600 + 120 * j, 0.012), gain=0.08, pan=-0.6 + 0.15 * j)
m.add(A["ninth"], sub_boom(0.8, 44), gain=0.4)
m.add(A["ninth"], tri(mtof(45), 0.7, rel=0.3), gain=0.12)
# the day: sunrise shimmer, noon bell, night drop, cloud whoosh, winter
m.add(T["noon"], riser(max(0.3, A["noon"] - T["noon"]), 300, 1800), gain=0.10)
m.add(A["noon"], bell(mtof(88), 1.4, 0.5), gain=0.10, verb=0.5)
xd = tt(0.6)
m.add(A["nightw"], np.sin(2 * np.pi * np.cumsum(900 * (80 / 900) ** (xd / 0.6)) / SR) * (1 - xd / 0.6) * 0.4, gain=0.18)
m.add(A["clouds"], whoosh(0.9, 1800, 400, seed=7), gain=0.16)
m.add(A["winter"], bell(mtof(69), 1.2, 0.5), gain=0.07, verb=0.5)
m.add(A["year"], whoosh(0.6, 400, 2400, seed=9), gain=0.14)
m.add(A["eighthw"], sub_boom(0.9, 46), gain=0.45)
for j, n in enumerate([81, 84, 88, 93]):
    m.add(A["eighthw"] + j * 0.04, bell(mtof(n), 1.1, 0.4), gain=0.09, verb=0.4)
# 170 power stations light up
for j in range(34):
    m.add(T["plants"] + 0.15 + 1.4 * j / 34, click(rng.uniform(2200, 3600), 0.008), gain=0.06, pan=rng.uniform(-0.7, 0.7))
m.add(A["p170"], sub_boom(0.9, 44), gain=0.42)
m.add(A["p170"], snare(), gain=0.12)
# 5 million a week, then the riser into the frame-0 hit
m.add(A["million"], bell(mtof(86), 1.0, 0.4), gain=0.09, verb=0.4)
tc = A["million"]
while tc < END - 0.8:
    m.add(tc, click(rng.uniform(2600, 3400), 0.008), gain=0.05, pan=rng.uniform(-0.5, 0.5))
    tc += 0.12
m.add(END - 0.75, riser(0.75, 300, 2400), gain=0.22)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v044.wav")
m.render(out, rt=1.4)
print(out)
