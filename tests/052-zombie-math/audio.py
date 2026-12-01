"""052 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v052.wav.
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
rng = np.random.default_rng(52)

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
    quiet = b < A["stakes"] or (T["why"] - 0.1 < b < A["adds"])
    if not quiet:
        m.add(b, kick(0.3), gain=0.11)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if T["rule"] <= b < T["five"] or A["combined"] <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.04, pan=0.3)

# ---------------------------------------------------------------- hook: hit at 0, the bite, the question
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(A["bite"], snare(), gain=0.25)
m.add(A["bite"] + 0.05, tri(mtof(40), 0.25, rel=0.1), gain=0.2)
m.add(A["stakes"], sub_boom(0.9, 46), gain=0.4)
# marker squeaks (the board): short high whooshes
for j, at in enumerate([0.15, 0.9, A["stakes"] + 0.05]):
    m.add(at, whoosh(0.18, 3000, 5200, seed=80 + j), gain=0.05)
# doubling rows: a pop per row, rising
span = max(0.3, A["doubles"] + 0.3 - A["every"])
for i in range(5):
    at = A["every"] + span * i / 5 - 0.3
    m.add(at, pluck(mtof(72 + 3 * i), 0.5, 0.6), gain=0.14, verb=0.3)
    m.add(at, click(1800 + 300 * i, 0.02), gain=0.08)
# 10 PM crowd: a murmur (filtered noise swell) + 1,024 ticks
m.add(T["ten"], whoosh(max(0.5, A["n1024"] + 0.6 - T["ten"]), 300, 1200, seed=91), gain=0.16)
m.add(A["n1024"], bell(mtof(84), 1.0, 0.4), gain=0.09, verb=0.4)
# breakfast: the sunrise chime, the city fills
for j, n in enumerate([72, 76, 79, 84]):
    m.add(T["million"] + 0.1 + 0.08 * j, bell(mtof(n), 1.2, 0.5), gain=0.06, verb=0.5)
m.add(A["mil"], sub_boom(0.7, 50), gain=0.3)
# 29 hours: the bars, the boom
m.add(T["five"], riser(max(0.5, A["more"] - T["five"]), 250, 2000), gain=0.12)
m.add(A["more"], sub_boom(1.0, 42), gain=0.5)
m.add(A["more"], snare(), gain=0.14)
# why: blocks drop in, the same-size sting
for i in range(7):
    m.add(T["why"] + 0.1 + (A["adds"] - T["why"]) * i / 7, click(1200 + 150 * i, 0.02), gain=0.08)
m.add(A["combined"] - 0.2, bell(mtof(88), 1.2, 0.5), gain=0.10, verb=0.5)
# into the frame-0 hit
m.add(END - 0.75, riser(0.75, 300, 2400), gain=0.22)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v052.wav")
m.render(out, rt=1.4)
print(out)
