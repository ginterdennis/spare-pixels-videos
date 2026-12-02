"""057 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v057.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S1, S2, S3, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)
rng = np.random.default_rng(57)

# ---------------------------------------------------------------- bed: Em C G D, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(52, 59, 64, 67), (48, 55, 60, 64), (55, 59, 62, 67), (50, 57, 62, 66)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.2 if t < A["stakes"] else 0.25
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1700, seed=k), gain=g)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT):
    if not (b < A["stakes"] or S1 - 0.1 < b < T["old"]):
        m.add(b, kick(0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if T["num"] <= b < S1 or S2 <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.035, pan=0.3)
# satellites: soft periodic blips (tile the loop)
nb = max(1, round(END / 0.6))
for j in range(nb):
    tb = j * END / nb
    if tb < S1 or tb > T_BACK:
        m.add(tb, bell(mtof(96 - (j % 3) * 2), 0.12, 0.05), gain=0.02, pan=0.4 * math.sin(j))

# ---------------------------------------------------------------- hook: hit at 0; 2 of 3 turn cyan (stakes)
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(A["stakes"], sub_boom(0.9, 46), gain=0.4)
m.add(A["stakes"], snare(), gain=0.1)
m.add(A["sl"], pluck(mtof(76), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["n11"], bell(mtof(86), 1.0, 0.4), gain=0.09, verb=0.4)
# scene 2: the big satellite drops in, the coverage cone, the slow ping up and down
m.add(S1, whoosh(0.4, 500, 2400, seed=3), gain=0.12)
m.add(A["old"] - 0.1, whoosh(0.5, 2400, 300, seed=4), gain=0.12)
m.add(A["old"] + 0.25, tri(mtof(40), 0.5, rel=0.3), gain=0.16)
m.add(A["third"], pluck(mtof(72), 0.6, 0.6), gain=0.12, verb=0.3)
tp = A["lags"] - 0.2
while tp < S2 - 0.2:
    m.add(tp, bell(mtof(91), 0.3, 0.1), gain=0.05)
    m.add(tp + 0.7, bell(mtof(84), 0.3, 0.1), gain=0.05)
    tp += 1.4
m.add(A["half"], tri(mtof(45), 0.7, rel=0.3), gain=0.12)
m.add(A["half"] + 0.18, tri(mtof(44), 0.9, rel=0.4), gain=0.12)
# scene 3: 60x lower (a riser down), lag disappears (quick blips), races past (whooshes)
m.add(S2, whoosh(0.5, 3000, 400, seed=5), gain=0.14)
m.add(A["lower"], pluck(mtof(79), 0.6, 0.6), gain=0.12, verb=0.3)
for j in range(6):
    m.add(A["lag2"] + j * 0.09, click(3200 + 200 * j, 0.01), gain=0.06)
m.add(A["circle"], bell(mtof(88), 0.8, 0.3), gain=0.07, verb=0.3)
for j in range(6):
    m.add(A["races"] + j * 0.35, whoosh(0.3, 600, 3200, seed=20 + j), gain=0.07, pan=-0.6 + 0.24 * j)
m.add(A["mph"], sub_boom(0.6, 50), gain=0.3)
# scene 4: thousands
m.add(S3, whoosh(0.4, 500, 2400, seed=6), gain=0.12)
m.add(A["thousands"] - 0.6, riser(0.6, 400, 2400), gain=0.12)
m.add(A["thousands"], sub_boom(0.9, 44), gain=0.42)
m.add(A["thousands"], snare(), gain=0.12)
# into the frame-0 hit
m.add(END - 0.7, riser(0.7, 300, 2400), gain=0.2)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v057.wav")
m.render(out, rt=1.4)
print(out)
