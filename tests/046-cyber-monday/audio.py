"""046 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v046.wav.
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
rng = np.random.default_rng(46)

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
    quiet = b < A["stakes"] or (A["crossed"] - 0.1 < b < T["tracker"])
    if not quiet:
        m.add(b, kick(0.3), gain=0.11)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if T["spend"] <= b < T["tv"] or T["real"] <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.04, pan=0.3)

# ---------------------------------------------------------------- hook: hit at 0, the $15.1B slams in (stakes)
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(A["stakes"], sub_boom(0.9, 46), gain=0.4)
m.add(A["stakes"], snare(), gain=0.12)
for j, n in enumerate([74, 77, 81]):
    m.add(A["b15"] + 0.05 + j * 0.05, bell(mtof(n), 1.0, 0.4), gain=0.07, verb=0.4)
# $175,000 every second: a fast register ticker
tc = A["s175"]
while tc < T["tv"] - 0.3:
    m.add(tc, click(rng.uniform(2600, 3400), 0.008), gain=0.05, pan=rng.uniform(-0.5, 0.5))
    tc += 0.1
m.add(A["s175"], bell(mtof(86), 1.0, 0.4), gain=0.09, verb=0.4)
# the TV and its tag
m.add(T["tv"], whoosh(0.4, 500, 2400, seed=3), gain=0.14)
m.add(A["p899"], pluck(mtof(79), 0.6, 0.6), gain=0.13, verb=0.3)
m.add(A["p499"] - 0.25, whoosh(0.25, 2400, 900, seed=4), gain=0.10)
m.add(A["p499"], pluck(mtof(84), 0.6, 0.6), gain=0.13, verb=0.3)
m.add(A["d400"], kick(0.25), gain=0.3)
m.add(A["d44"], sub_boom(0.6, 50), gain=0.3)
for j, n in enumerate([81, 84, 88]):
    m.add(A["d44"] + j * 0.05, bell(mtof(n), 0.8, 0.3), gain=0.07, verb=0.4)
# the store picks the number: the old price lifts out, a low sting
m.add(A["crossed"] - 0.1, riser(0.5, 300, 1600), gain=0.12)
m.add(A["store"], tri(mtof(45), 0.7, rel=0.3), gain=0.14)
m.add(A["store"] + 0.18, tri(mtof(44), 0.9, rel=0.4), gain=0.14)
# 972 products, checked every day (three sweeps of clicks)
for j in range(36):
    m.add(T["tracker"] + 0.1 + 0.9 * j / 36, click(1400 + 40 * j, 0.01), gain=0.05, pan=-0.6 + j / 30)
m.add(A["n972"], sub_boom(0.8, 46), gain=0.38)
for j in range(24):
    m.add(A["daily"] + j * 0.12, click(rng.uniform(2200, 3600), 0.008), gain=0.045, pan=rng.uniform(-0.7, 0.7))
# two in three
m.add(A["two"], bell(mtof(76), 0.8, 0.3), gain=0.09, verb=0.4)
m.add(A["two"] + 0.15, bell(mtof(76), 0.8, 0.3), gain=0.09, verb=0.4)
m.add(A["two"] + 0.3, sub_boom(0.9, 44), gain=0.42)
# the chart draws, the lowest line, the answer
m.add(T["real"], riser(max(0.4, A["lowest"] - T["real"]), 300, 1800), gain=0.10)
m.add(A["lowest"], bell(mtof(88), 1.2, 0.5), gain=0.10, verb=0.5)
m.add(A["weeks"], sub_boom(0.9, 44), gain=0.45)
m.add(A["weeks"], snare(), gain=0.12)
# into the frame-0 hit
m.add(END - 0.75, riser(0.75, 300, 2400), gain=0.22)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v046.wav")
m.render(out, rt=1.4)
print(out)
