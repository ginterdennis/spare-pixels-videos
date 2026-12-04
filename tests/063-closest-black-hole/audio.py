"""063 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v063.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S1, S2, S3, S4, S5, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)

# ---------------------------------------------------------------- bed: Am F C G, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(45, 57, 60, 64), (41, 53, 57, 60), (48, 55, 60, 64), (43, 55, 59, 62)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.2 if t < A["stakes"] else 0.25
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1600, seed=k), gain=g)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT):
    if not (b < A["stakes"] or A["dark"] - 0.1 < b < A["hand"]):
        m.add(b, kick(0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if S1 <= b < A["dark"] or S3 <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.032, pan=0.3)
# space: soft periodic blips (tile the loop)
nb = max(1, round(END / 0.8))
for j in range(nb):
    tb = j * END / nb
    if tb < S1 or tb > T_BACK:
        m.add(tb, bell(mtof(93 - (j % 3) * 3), 0.12, 0.05), gain=0.016, pan=0.4 * math.sin(j))

# ---------------------------------------------------------------- hook: hit at 0; punch-in on the stakes beat
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(0.0, whoosh(0.6, 2600, 500, seed=1), gain=0.08)                 # the scan already sweeping
m.add(A["stakes"] - 0.06, whoosh(0.3, 600, 3000, seed=2), gain=0.12)
m.add(A["nolight"], tri(mtof(40), 0.8, rel=0.4), gain=0.10)
# scene 2: the galaxy, Gaia, 23 new black holes
m.add(S1, whoosh(0.5, 3000, 400, seed=3), gain=0.14)
m.add(A["week"], click(2200, 0.02), gain=0.10)
m.add(A["gaia"], bell(mtof(86), 0.8, 0.3), gain=0.06, verb=0.4)
m.add(A["n23"] - 0.4, riser(0.4, 500, 2400), gain=0.10)
m.add(A["n23"], sub_boom(0.7, 48), gain=0.28)
for j in range(23):
    m.add(A["n23"] + 0.9 * j / 23, click(1600 + 60 * j, 0.012), gain=0.06, pan=0.6 * math.sin(j * 1.7))
# scene 3: the glow stick: a whirr each turn, then the light switch
m.add(S2, whoosh(0.4, 500, 2400, seed=4), gain=0.12)
for j in range(12):
    tw = A["spin"] + j * 0.95
    if tw > S3 - 0.3:
        break
    m.add(tw, whoosh(0.5, 900, 2200, seed=10 + j), gain=0.07 if tw < A["dark"] else 0.05, pan=0.5 * math.sin(j * 1.3))
m.add(A["trick"], pluck(mtof(76), 0.6, 0.6), gain=0.11, verb=0.3)
m.add(A["dark"] - 0.08, click(900, 0.03), gain=0.3)
m.add(A["dark"] - 0.06, click(600, 0.04), gain=0.2)
m.add(A["hand"], tri(mtof(45), 0.7, rel=0.3), gain=0.10)
m.add(A["circling"], bell(mtof(88), 0.9, 0.3), gain=0.07, verb=0.4)
# scene 4: 2 billion stars, a few circling nothing
m.add(S3, whoosh(0.5, 3000, 400, seed=5), gain=0.14)
for j in range(8):
    m.add(A["tracked"] + 0.12 * j, click(2400 + 120 * j, 0.01), gain=0.04)
m.add(A["billion"], pluck(mtof(79), 0.7, 0.6), gain=0.12, verb=0.3)
m.add(A["nothing"], sub_boom(0.6, 44), gain=0.22)
# scene 5: the black hole, 10 Suns crushed, 37 miles
m.add(A["closest"] - 0.05, whoosh(0.5, 400, 2800, seed=6), gain=0.12)
m.add(A["closest"], sub_boom(1.0, 40), gain=0.34)
m.add(A["suns"], bell(mtof(84), 0.7, 0.3), gain=0.07, verb=0.3)
m.add(A["crushed"] - 0.35, riser(0.35, 300, 2600), gain=0.12)
m.add(A["crushed"] + 0.25, sub_boom(0.8, 38), gain=0.32)
m.add(A["crushed"] + 0.25, snare(), gain=0.10)
m.add(A["m37"], pluck(mtof(72), 0.6, 0.6), gain=0.12, verb=0.3)
# scene 6: back to the lens, the answer, into the frame-0 hit
m.add(S5, whoosh(0.6, 3200, 400, seed=7), gain=0.14)
m.add(A["ly650"], bell(mtof(88), 1.0, 0.35), gain=0.08, verb=0.4)
m.add(A["ly650"], sub_boom(0.7, 46), gain=0.22)
m.add(END - 0.7, riser(0.7, 300, 2400), gain=0.2)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v063.wav")
m.render(out, rt=1.4)
print(out)
