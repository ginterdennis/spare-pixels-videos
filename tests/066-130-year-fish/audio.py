"""066 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v066.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S2, S3, S4, S5, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)

# ---------------------------------------------------------------- bed: Dm Bb F C, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(50, 57, 62, 65), (46, 58, 62, 65), (41, 57, 60, 65), (48, 55, 60, 64)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.2 if t < A["stakes"] else 0.25
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1500, seed=k), gain=g)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT):
    if not (b < A["stakes"] or A["nuclear"] - 0.1 < b < A["fifties"] + 0.3):
        m.add(b, kick(0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if S2 <= b < S3 or S4 + 0.5 <= b < S5 - 0.2 or A["most"] <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.03, pan=0.3)
# the river: soft periodic swells and bubble blips (tile the loop)
nw = max(1, round(END / 2.2))
for j in range(nw):
    tw = j * END / nw
    if tw < S2 or tw >= S5 or S3 <= tw < S4:
        m.add(tw, whoosh(1.6, 700, 260, seed=30 + j), gain=0.035, pan=0.3 * math.sin(j))
nb = max(1, round(END / 0.7))
for j in range(nb):
    tb = j * END / nb
    if tb < S2 or tb > S5:
        m.add(tb, bell(mtof(91 + (j * 5) % 7), 0.10, 0.04), gain=0.014, pan=0.5 * math.sin(j * 2.1))

# ---------------------------------------------------------------- hook: hit at 0; the counter races to 40
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(0.0, whoosh(0.6, 900, 300, seed=1), gain=0.10)                 # the current already flowing
for j in range(14):
    tc = A["stakes"] * (j / 14) ** 0.8
    m.add(tc, click(2000 + 70 * j, 0.012), gain=0.05)
m.add(A["stakes"] - 0.06, whoosh(0.3, 600, 3000, seed=2), gain=0.12)
m.add(A["not"], whoosh(0.35, 2600, 400, seed=3), gain=0.14)          # the strike-through
m.add(A["not"] + 0.05, snare(), gain=0.10)
m.add(A["close"], tri(mtof(38), 0.8, rel=0.4), gain=0.10)
# scene 2: a tree's rings
m.add(S2, whoosh(0.5, 3000, 400, seed=4), gain=0.14)
m.add(A["tree"], pluck(mtof(74), 0.7, 0.6), gain=0.11, verb=0.3)
for j in range(16):
    tr = A["grows"] + j * (S3 - A["grows"]) / 16
    m.add(tr, click(1200 + 60 * j, 0.015), gain=0.05, pan=0.4 * math.sin(j))
m.add(A["ring"], bell(mtof(86), 0.8, 0.3), gain=0.06, verb=0.4)
m.add(A["year"], pluck(mtof(81), 0.6, 0.6), gain=0.08, verb=0.3)
# scene 3: the head, x-ray, the ear stone
m.add(S3, whoosh(0.55, 400, 2800, seed=5), gain=0.14)
m.add(A["too"], riser(0.5, 300, 1600), gain=0.08)
m.add(A["stone"], bell(mtof(88), 1.0, 0.35), gain=0.09, verb=0.4)
m.add(A["stone"], sub_boom(0.6, 50), gain=0.18)
m.add(A["ear"], pluck(mtof(76), 0.6, 0.6), gain=0.09, verb=0.3)
# scene 4: the slice grows out of the stone; the count; the carbon spike; the marked rings
m.add(S4 - 0.1, whoosh(0.6, 500, 3200, seed=6), gain=0.16)
for j in range(24):
    m.add(S4 + 0.3 + 0.09 * j, click(2400 + 40 * j, 0.01), gain=0.035, pan=0.3)
m.add(A["count"], pluck(mtof(79), 0.5, 0.7), gain=0.08)
m.add(A["nuclear"], sub_boom(1.4, 38), gain=0.30)
m.add(A["nuclear"], whoosh(1.2, 200, 900, seed=7), gain=0.10)
m.add(A["fifties"] + 0.35 - 0.5, riser(0.5, 400, 2600), gain=0.12)
m.add(A["fifties"] + 0.35, bell(mtof(84), 0.9, 0.35), gain=0.08, verb=0.4)
m.add(A["marked"], bell(mtof(81), 1.0, 0.4), gain=0.08, verb=0.4)
m.add(A["marked"] + 0.08, bell(mtof(88), 1.0, 0.4), gain=0.06, verb=0.4)
m.add(A["rings"], pluck(mtof(79), 0.5, 0.7), gain=0.10, verb=0.3)
m.add(A["rings"] + 0.12, pluck(mtof(86), 0.7, 0.7), gain=0.10, verb=0.3)
# scene 5: back to the fish, 130, the Titanic, most over 90
m.add(S5, whoosh(0.6, 3200, 400, seed=8), gain=0.14)
m.add(A["n130"] - 0.4, riser(0.4, 500, 2400), gain=0.12)
m.add(A["n130"], sub_boom(1.0, 42), gain=0.34)
m.add(A["n130"], snare(), gain=0.12)
for j, nn in enumerate([81, 84, 88]):
    m.add(A["n130"] + 0.05 * j, bell(mtof(nn), 1.1, 0.4), gain=0.07, verb=0.4)
m.add(A["titanic"], tri(mtof(41), 0.9, rel=0.4), gain=0.10)
m.add(A["most"], whoosh(0.5, 500, 1800, seed=9), gain=0.10)
m.add(A["n90"], bell(mtof(86), 0.9, 0.35), gain=0.07, verb=0.4)
for j in range(8):                                                      # the counter rewinding to 0
    m.add(T_BACK + 0.09 * j, click(3000 - 150 * j, 0.01), gain=0.04)
m.add(END - 0.7, riser(0.7, 300, 2400), gain=0.2)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, gap=0.02, max_late=0.08)
spans = narrate(m, cues, gap=0.02)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v066.wav")
m.render(out, rt=1.4)
print(out)
