"""060 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v060.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S1, S2, S3, S4, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)
rng = np.random.default_rng(60)

# ---------------------------------------------------------------- bed: Dm Bb F C, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(50, 57, 62, 65), (46, 53, 58, 62), (53, 57, 60, 65), (48, 55, 60, 64)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.2 if t < A["stakes"] else 0.25
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1700, seed=k), gain=g)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT):
    if not (b < A["stakes"] or S3 - 0.1 < b < A["half"]):
        m.add(b, kick(0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if S1 <= b < S3 or S4 <= b < END - 0.8:
        m.add(b, hat(0.04), gain=0.035, pan=0.3)
# space: soft periodic blips (tile the loop)
nb = max(1, round(END / 0.8))
for j in range(nb):
    tb = j * END / nb
    if tb < S1 or tb > T_BACK:
        m.add(tb, bell(mtof(93 - (j % 3) * 3), 0.12, 0.05), gain=0.018, pan=0.4 * math.sin(j))

# ---------------------------------------------------------------- hook: hit at 0; punch-in on the stakes beat
hook_sfx(m, reveal=A["stakes"], gain=0.85)
m.add(0.0, whoosh(0.5, 2400, 600, seed=1), gain=0.10)                 # the craft already racing out
m.add(A["stakes"] - 0.05, whoosh(0.3, 600, 3000, seed=2), gain=0.12)
m.add(A["stakes"], sub_boom(0.9, 46), gain=0.4)
m.add(A["stakes"], snare(), gain=0.1)
m.add(A["m2000"], pluck(mtof(76), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["gps"] - 0.25, whoosh(0.7, 3000, 400, seed=3), gain=0.12)     # pull out to the GPS ring
m.add(A["gps"] + 0.2, bell(mtof(86), 1.0, 0.4), gain=0.08, verb=0.4)
# scene 2: the truck rolls in, the throw, the bounce
m.add(S1, whoosh(0.4, 500, 2400, seed=4), gain=0.12)
m.add(A["truckw"], tri(mtof(38), 0.6, rel=0.3), gain=0.14)
m.add(A["throw"], whoosh(0.35, 800, 2600, seed=5), gain=0.10, pan=-0.4)
m.add(A["bounces"], snare(), gain=0.16)
m.add(A["bounces"], click(1800, 0.02), gain=0.12)
m.add(A["bounces"] + 0.02, whoosh(0.4, 3200, 700, seed=6), gain=0.14, pan=-0.6)
m.add(A["faster"], pluck(mtof(79), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["steals"], bell(mtof(84), 0.8, 0.3), gain=0.07, verb=0.3)
# scene 3: Earth around the Sun, 67,000 mph
m.add(S2, whoosh(0.5, 3000, 400, seed=7), gain=0.14)
m.add(A["etruck"], pluck(mtof(72), 0.6, 0.6), gain=0.12, verb=0.3)
m.add(A["m67"] - 0.5, riser(0.5, 400, 2400), gain=0.12)
m.add(A["m67"], sub_boom(0.7, 48), gain=0.32)
# scene 4: almost half fuel; braking at Jupiter
m.add(S3, whoosh(0.4, 500, 2400, seed=8), gain=0.12)
for j in range(6):
    m.add(A["half"] - 0.4 + j * 0.1, click(900 + 150 * j, 0.015), gain=0.05)
m.add(A["half"], pluck(mtof(69), 0.7, 0.6), gain=0.13, verb=0.3)
m.add(A["jupiter"], tri(mtof(41), 0.9, rel=0.4), gain=0.13)
# scene 5: the swing past Earth, steal, free
m.add(S4, whoosh(0.4, 500, 2400, seed=9), gain=0.12)
m.add(A["steal"] - 0.3, whoosh(0.8, 500, 3600, seed=10), gain=0.14, pan=0.3)
m.add(A["free"], bell(mtof(88), 0.9, 0.3), gain=0.08, verb=0.4)
# into the frame-0 hit
m.add(END - 0.7, riser(0.7, 300, 2400), gain=0.2)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v060.wav")
m.render(out, rt=1.4)
print(out)
