"""050 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v050.wav.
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
rng = np.random.default_rng(50)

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
    quiet = b < A["stakes"] or (T["eat"] - 0.1 < b < T["back"])
    if not quiet:
        m.add(b, kick(0.3), gain=0.11)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if T["second"] <= b < T["thu"] or T["back"] <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.04, pan=0.3)

# ---------------------------------------------------------------- hook: hit at 0, 3,043,874 slams in (stakes)
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(A["stakes"], sub_boom(0.9, 46), gain=0.4)
m.add(A["stakes"], snare(), gain=0.12)
# the gate beeps softly as people pass (periodic, so the loop lands clean)
nb = max(1, round(END / 0.55))
for j in range(nb):
    tb = j * END / nb
    if tb < T["thu"] or tb > END - 0.8:
        m.add(tb, bell(mtof(93), 0.15, 0.05), gain=0.025, pan=0.1)
# 35 every second: a fast ticker
tc = A["n35"]
while tc < T["thu"] - 0.3:
    m.add(tc, click(rng.uniform(2600, 3400), 0.008), gain=0.05, pan=rng.uniform(-0.5, 0.5))
    tc += 1 / 8
m.add(A["n35"], bell(mtof(86), 1.0, 0.4), gain=0.09, verb=0.4)
# Sunday vs Thursday bars
m.add(T["thu"] - 0.1, whoosh(0.4, 500, 2400, seed=3), gain=0.14)
m.add(A["thu"], pluck(mtof(72), 0.6, 0.6), gain=0.13, verb=0.3)
m.add(A["half"], tri(mtof(45), 0.7, rel=0.3), gain=0.14)
m.add(A["half"] + 0.18, tri(mtof(44), 0.9, rel=0.4), gain=0.14)
# out: Tue, Wed rise (planes taking off)
for j, at in enumerate([A["tue"], A["wed"]]):
    m.add(at - 0.1, riser(0.4, 400, 1800), gain=0.08)
    m.add(at, pluck(mtof(79 + 3 * j), 0.6, 0.6), gain=0.13, verb=0.3)
# eat: a soft table chime
m.add(A["table"], bell(mtof(76), 1.2, 0.5), gain=0.08, verb=0.5)
# back: Fri, Sat rise; Monday sting
m.add(A["monday"], kick(0.25), gain=0.3)
for j, at in enumerate([A["monday"] + 0.1, A["home"] - 0.05]):
    m.add(at, pluck(mtof(81 + 3 * j), 0.6, 0.6), gain=0.13, verb=0.3)
# last chance: the Sunday bar, the ring
m.add(A["lastw"] - 0.1, bell(mtof(88), 1.2, 0.5), gain=0.10, verb=0.5)
m.add(A["same"], sub_boom(0.9, 44), gain=0.45)
m.add(A["same"], snare(), gain=0.12)
# into the frame-0 hit
m.add(END - 0.75, riser(0.75, 300, 2400), gain=0.22)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v050.wav")
m.render(out, rt=1.4)
print(out)
