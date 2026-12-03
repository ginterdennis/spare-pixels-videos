"""061 score + sound design (no voice): 115.2 BPM, 8 bars of C - Am - F - G tile the 16.67 s loop, so the last G
resolves into the frame-0 hit. A pitched pop on every candy landing, a "nope" bonk on each 0, chimes for 2 and 3,
a ticking countdown with a lid rattle, a sparkle run on the reveal, a ripple of pops, the lid thud, the loop."""
import sys, os
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from kit import *
from hook import hook_sfx
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
END, BEAT, bt = R.END, R.BEAT, R.bt
m = Mix(END)


def mallet(f, d=0.45, tau=0.13):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / tau) + 0.28 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / 0.025)
    return s * np.minimum(1, t / 0.0015)


def bloop(f, d=0.16):
    """A candy pop: a sine that drops onto its note, with a short plastic click."""
    t = tt(d)
    fr = f * (1 + 0.9 * np.exp(-t / 0.012))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.05)
    return s * np.minimum(1, t / 0.001)


def wrap(t):
    return t + END if t < 0 else t


# ---------------------------------------------------------------- music
CH = [(48, 52, 55, 60), (45, 48, 52, 57), (41, 45, 48, 53), (43, 47, 50, 55)]       # C Am F G
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
for bar in range(8):
    t0 = bar * 4 * BEAT
    ch = CH[bar % 4]
    tense = R.LOCKB <= bar * 4 < R.REVEALB           # countdown bars: thinner, ticking
    m.add(t0, pad([mtof(n + 12) for n in ch], 4 * BEAT + 0.3, a=0.06, r=0.3, lp=2200, seed=bar),
          gain=0.16 if tense else 0.11)
    for b in range(4):
        tb = t0 + b * BEAT
        root = ch[0] - 12
        m.add(tb, tri(mtof(root if b % 2 == 0 else root + 7), BEAT * 0.7, rel=0.08), gain=0.13)
        if not tense:
            if b % 2 == 0:
                m.add(tb, kick(0.3), gain=0.17)
            else:
                m.add(tb, snare(), gain=0.045)
        else:
            m.add(tb, kick(0.22), gain=0.10)
        for e in range(2):
            m.add(tb + e * BEAT / 2, hat(0.035, seed=bar * 8 + b * 2 + e), gain=0.03 if e else 0.02, pan=0.35)
    if not tense:
        for k in range(8):
            n = ch[ARP[k] % 4] + 24
            m.add(t0 + k * BEAT / 2, mallet(mtof(n), 0.4), gain=0.045, pan=-0.25 if k % 2 else 0.25)

# ---------------------------------------------------------------- frame 0 hit
hook_sfx(m, gain=0.9)

# ---------------------------------------------------------------- candy landings: rising pops per row
SCALE = [72, 74, 76, 79, 81]
for r in range(4):
    for i in range(5):
        at = wrap(bt(R.DROPB[r][i]))
        m.add(at, bloop(mtof(SCALE[i] + (2 if r % 2 else 0))), gain=0.17, pan=-0.5 + 0.25 * i)
        m.add(at, click(3400, 0.012), gain=0.10, pan=-0.5 + 0.25 * i)
        m.add(wrap(bt(R.DROPB[r][i]) - R.FALL), whoosh(R.FALL, 2600, 700, seed=20 + r * 5 + i), gain=0.025)

# ---------------------------------------------------------------- clues
for k, (g, n) in enumerate(R.CLUES):
    at = R.F_T[k]
    m.add(at, click(1900, 0.02), gain=0.2)
    if n == 0:
        m.add(at, mallet(mtof(55), 0.5, 0.2), gain=0.22)            # "nope": G3 then C3
        m.add(at + 0.13, mallet(mtof(48), 0.6, 0.25), gain=0.24)
        m.add(at, sub_boom(0.6, 48), gain=0.35 if k == 0 else 0.2)
    else:
        for j in range(n):
            m.add(at + 0.085 * j, bell(mtof([84, 88, 91][j]), 0.9, 0.3), gain=0.10, verb=0.35, pan=-0.2 + 0.2 * j)
        m.add(at, sub_boom(0.5, 52), gain=0.18)
# the stakes beat: a riser into the first "0"
m.add(R.STAKES - 0.45, riser(0.45, 500, 2200), gain=0.2)
m.add(R.STAKES, snare(), gain=0.14)

# ---------------------------------------------------------------- countdown 5..1: ticks + lid rattle
for j, cb in enumerate(R.COUNTB):
    at = bt(cb)
    m.add(at, click(2300 + 150 * j, 0.025), gain=0.32)
    m.add(at, mallet(mtof(84 + j), 0.25, 0.06), gain=0.10)
    m.add(at, whoosh(0.18, 1800, 3600, seed=40 + j), gain=0.06)
    m.add(at + BEAT, click(1700, 0.02), gain=0.12)                   # tock
m.add(R.REVEAL - 1.2, riser(1.2, 300, 2600), gain=0.2)

# ---------------------------------------------------------------- the reveal
m.add(R.REVEAL, sub_boom(1.2, 44), gain=0.5)
m.add(R.REVEAL, whoosh(0.45, 600, 4200, seed=7), gain=0.14)
m.add(R.REVEAL, snare(), gain=0.12)
for n in (60, 64, 67, 72, 76):
    m.add(R.REVEAL + 0.02, pluck(mtof(n), 1.0, 0.6), gain=0.07)
for i in range(5):
    at = R.REVEAL + 0.16 + 0.09 * i
    m.add(at, bell(mtof([84, 88, 91, 96, 100][i]), 1.0, 0.35), gain=0.085, verb=0.4, pan=-0.5 + 0.25 * i)
    m.add(at, bloop(mtof(72 + [0, 4, 7, 12, 16][i])), gain=0.09)
m.add(R.REVEAL + 0.2, bell(mtof(96), 1.4, 0.5), gain=0.06, verb=0.5)

# ---------------------------------------------------------------- reset: a ripple of pops, the lid drops back
for j in range(20):
    at = bt(R.POPB) + 0.022 * j
    m.add(at, bloop(mtof(86 - j)), gain=0.06, pan=-0.6 + 0.06 * j)
m.add(bt(R.LIDB0), whoosh(bt(R.LIDB1) - bt(R.LIDB0), 3000, 500, seed=11), gain=0.12)
m.add(bt(R.LIDB1), kick(0.25), gain=0.25)
m.add(bt(R.LIDB1), click(1200, 0.03), gain=0.16)
m.add(END - 0.55, riser(0.55, 400, 2400), gain=0.13)

out = os.path.join(HERE, "v061.wav")
m.render(out, rt=1.2)
print(out)
