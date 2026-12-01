"""055 score + sound design + narrator (voice A+, tightened and 10 % faster via vo.py) -> v055.wav.
The 4-chord bed tiles the whole length, so the loop lands back on the frame-0 hit."""
import sys, os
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
T_BACK = END - 0.8

# ---------------------------------------------------------------- bed: C Am F G, bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(48, 55, 60, 64), (45, 52, 57, 60), (41, 48, 57, 60), (43, 50, 55, 59)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.3, r=0.5, lp=1600, seed=k), gain=0.2)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.09)
    # a little music-box line on top (original)
    for j, n in enumerate([72, 76, 79, 76] if k % 2 == 0 else [74, 77, 81, 79]):
        m.add(t + j * BEAT, bell(mtof(n + (0 if k % 4 < 2 else -2)), 0.8, 0.35), gain=0.035, verb=0.4)
for b in np.arange(0, END - 1e-6, BEAT):
    if A["stakes"] <= b < T_BACK - 0.1:
        m.add(b, kick(0.3), gain=0.09)
for b in np.arange(0, END - 1e-6, BEAT / 2):          # sleigh-bell-ish shaker
    if A["stakes"] <= b < T_BACK - 0.1:
        m.add(b, hat(0.05, seed=int(b * 100) % 7), gain=0.035, pan=0.35)

# ---------------------------------------------------------------- hits
hook_sfx(m, gain=0.85)
m.add(0.05, click(3000, 0.02), gain=0.2)                       # the light switch
m.add(A["stakes"], snare(), gain=0.25)
m.add(A["stakes"], sub_boom(0.8, 48), gain=0.4)
m.add(max(0, A["stakes"] - 0.4), riser(0.4, 500, 2200), gain=0.15)
# nights ticking (31 ticks between the stakes beat and 744 kWh)
for i in range(8):
    at = A["stakes"] + (T["kwh"] - A["stakes"]) * i / 8
    m.add(at, click(2200 + 20 * i, 0.012), gain=0.05, pan=0.2)
for i in range(23):
    at = T["kwh"] + 0.1 + (A["k744"] - T["kwh"] - 0.1) * i / 23
    m.add(at, click(2400 + 20 * i, 0.012), gain=0.06, pan=0.2)
# one string: bulbs pop on
for i in range(12):
    at = A["cut_str"] + 0.05 + 0.6 * i / 12
    m.add(at, pluck(mtof(76 + (i % 5) * 2), 0.35, 0.7), gain=0.07, pan=-0.5 + i / 12)
m.add(A["w40"], bell(mtof(84), 0.9, 0.4), gain=0.12, verb=0.3)
# grid + 4,000 W + the 40 old bulbs
m.add(T["pull"], whoosh(0.4, 600, 3000, seed=3), gain=0.12)
m.add(A["w4000"], sub_boom(0.9, 46), gain=0.45)
for i in range(5):
    m.add(A["old40"] + 0.1 * i, click(1500 + 100 * i, 0.02), gain=0.1)
m.add(A["old40"], tri(mtof(43), 1.0, rel=0.4), gain=0.10)           # the hum of 4 kW
# kWh
m.add(A["k744"], bell(mtof(88), 1.0, 0.4), gain=0.12, verb=0.3)
m.add(A["k744"], sub_boom(0.6, 52), gain=0.25)
# the bill: ka-ching
m.add(T["bill"], whoosh(0.35, 3000, 600, seed=9), gain=0.1)
m.add(A["d135"], sub_boom(1.0, 44), gain=0.55)
for j, n in enumerate([88, 91, 96]):
    m.add(A["d135"] + 0.04 * j, bell(mtof(n), 1.0, 0.3), gain=0.12, verb=0.3)
m.add(A["d135"], click(4200, 0.03), gain=0.2)
# LED swap
m.add(A["swap"], whoosh(0.6, 4000, 700, seed=12), gain=0.12)
for j, n in enumerate([84, 88, 91, 96]):
    m.add(A["d25"] + 0.05 * j, bell(mtof(n), 1.2, 0.5), gain=0.09, verb=0.5)
# lights off, then the riser into the frame-0 hit
m.add(T_BACK, tri(mtof(40), 0.3, rel=0.2), gain=0.25)
m.add(T_BACK, click(900, 0.03), gain=0.2)
m.add(END - 0.75, riser(0.75, 300, 2400), gain=0.2)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v055.wav")
m.render(out, rt=1.4)
print(out)
