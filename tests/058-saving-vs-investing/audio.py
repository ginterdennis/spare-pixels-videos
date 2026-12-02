"""058 score + sound design (no voice): 128 BPM, 8 bars tile the 15 s loop, so the end lands on the frame-0 hit.
Coin clinks when coins land, a rising pluck on every beat of the 40-year race, a sting on the gap, an eraser swipe."""
import sys, os
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from kit import *
from hook import hook_sfx
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
END, BEAT = R.END, R.BEAT
m = Mix(END)
rng = np.random.default_rng(58)

CH = [(48, 55, 60, 64), (43, 50, 55, 59), (45, 52, 57, 60), (41, 48, 53, 57)]      # C G Am F
for k in range(8):
    t = k * 4 * BEAT
    ch = CH[k % 4]
    race = R.REVEAL <= t < R.ERASE0
    m.add(t, pad([mtof(n + 12) for n in ch], 4 * BEAT + 0.4, a=0.08, r=0.4, lp=2400, seed=k), gain=0.16 if race else 0.12)
    for b in range(4):
        tb = t + b * BEAT
        m.add(tb, tri(mtof(ch[0] - 12), BEAT * 0.8, rel=0.1), gain=0.12)
        m.add(tb + BEAT / 2, pluck(mtof(ch[(b + 1) % 4] + 12), 0.3, 0.7), gain=0.05)
for i in range(32):
    tb = i * BEAT
    if tb >= R.REVEAL - 1e-6 and tb < R.ERASE1:
        m.add(tb, kick(0.3), gain=0.16)
        if i % 2 == 1:
            m.add(tb, snare(), gain=0.06)
    m.add(tb + BEAT / 2, hat(0.04, seed=i), gain=0.035, pan=0.3)

hook_sfx(m, reveal=R.REVEAL, gain=0.85)

# coins land (same timing as render.py: period 4 beats, landing at 55 %, the two columns offset by half a period)
per = 4 * BEAT
for j in range(2):
    k = -1
    while True:
        k += 1
        at = k * per + 0.55 * per - j * per / 2
        if at < 0:
            continue
        if at >= END:
            break
        if R.ANSWER - 0.1 <= at < R.ERASE1:
            continue
        m.add(at, bell(mtof(96 + 3 * j), 0.25, 0.08), gain=0.06, pan=-0.4 if j == 0 else 0.4)
        m.add(at, click(5200, 0.01), gain=0.05)

# the race: a pluck on every beat, rising; bells at year 10, 20, 30
for i in range(5, 25):
    tb = i * BEAT
    m.add(tb, pluck(mtof(67 + (i - 5)), 0.25, 0.8), gain=0.07)
ts = np.arange(R.REVEAL, R.RACE1, 0.01)
ys = np.array([R.years_at(x) for x in ts])
for yr in (10, 20, 30):
    at = float(ts[np.argmax(ys >= yr)])
    m.add(at, bell(mtof(88), 0.9, 0.35), gain=0.07, verb=0.4)
m.add(R.RACE1, bell(mtof(91), 1.2, 0.5), gain=0.09, verb=0.4)

# the gap
m.add(R.ANSWER, sub_boom(0.9, 44), gain=0.45)
m.add(R.ANSWER, snare(), gain=0.12)
for n in (72, 76, 79, 84):
    m.add(R.ANSWER + 0.02, pluck(mtof(n), 0.9, 0.6), gain=0.06)
m.add(R.SAME, pluck(mtof(64), 0.4, 0.6), gain=0.06)

# eraser swipe, then into the frame-0 hit
m.add(R.ERASE0, whoosh(R.ERASE1 - R.ERASE0 + 0.1, 900, 2600, seed=7), gain=0.16)
m.add(END - 0.6, riser(0.6, 300, 2400), gain=0.16)

out = os.path.join(HERE, "v058.wav")
m.render(out, rt=1.0)
print(out)
