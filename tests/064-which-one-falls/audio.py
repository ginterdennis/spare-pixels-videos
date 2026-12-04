"""064 score + sound design (no voice). 128 BPM, 8 bars = 15.0 s, tiling the loop: Am - F - C - G - Am - F, then a
heartbeat bar while brick 10 hangs (E pedal), then the tip (creak, whoosh) and the crash, which runs into the frame-0
hit. Every brick lands on a beat with a woody clack and the next note of a rising A minor line; the readout ticks
down after each landing; creaks on the scary rocks (6 and 9); a red-pencil scribble and a sting on the answer."""
import sys, os
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from scipy import signal
from kit import *
from hook import hook_sfx
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
END, BEAT, bt = R.END, R.BEAT, R.bt
m = Mix(END)


def addw(t, sig, **kw):
    """add, wrapping anything that runs past the end to the start (seamless loop)."""
    m.add(t, sig, **kw)
    if t + len(sig) / SR > END:
        m.add(t - END, sig, **kw)


def mallet(f, d=0.5, tau=0.16):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / tau) + 0.3 * np.sin(2 * np.pi * 3.99 * f * t) * np.exp(-t / 0.03)
    return s * np.minimum(1, t / 0.0015)


def clack(seed=0, low=1.0, d=0.16):
    """brick on brick: a short band-passed knock with two body modes and a low thump."""
    t = tt(d)
    rng = np.random.default_rng(seed)
    n = signal.sosfilt(sos("bandpass", [900, 4200]), rng.standard_normal(len(t))) * np.exp(-t / 0.012)
    f1, f2 = 520 * (0.9 + 0.2 * rng.random()), 1330 * (0.9 + 0.2 * rng.random())
    body = (np.sin(2 * np.pi * f1 * t) * np.exp(-t / 0.035) + 0.5 * np.sin(2 * np.pi * f2 * t) * np.exp(-t / 0.02))
    thump = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.06)
    return (0.8 * n + 0.6 * body + low * thump) * np.minimum(1, t / 0.0008)


def creak(d=0.6, f0=9.0, f1=30.0, seed=1, fc=(700, 1600)):
    """wood creak: stick-slip clicks whose rate glides, through two resonances."""
    rng = np.random.default_rng(seed)
    n = int(d * SR)
    out = np.zeros(n)
    t = 0.0
    while t < d:
        u = t / d
        rate = f0 + (f1 - f0) * u + rng.normal(0, 2)
        i = int(t * SR)
        if i < n:
            out[i] += (0.6 + 0.4 * rng.random()) * np.sin(np.pi * u) ** 0.5
        t += 1.0 / max(rate, 3)
    res = np.zeros(n)
    for f in fc:
        res += signal.sosfilt(signal.butter(2, [f * 0.92, f * 1.08], "bandpass", fs=SR, output="sos"), out)
    return res * 6


def heartbeat():
    t = tt(0.5)
    def thump(t0, g):
        tt0 = np.clip(t - t0, 0, None)
        return g * np.sin(2 * np.pi * (48 + 30 * np.exp(-tt0 / 0.03)) * tt0) * np.exp(-tt0 / 0.07) * (t >= t0)
    return thump(0, 1.0) + thump(0.17, 0.7)


def scribble(d=0.3, seed=4):
    """pencil on paper: band-passed noise with a fast wobbling envelope."""
    t = tt(d)
    n = signal.sosfilt(sos("bandpass", [2500, 7000]), noise(d, seed))
    env = (0.55 + 0.45 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / d) ** 0.5
    return n * env


# ---------------------------------------------------------------- music
A, F_, C, G_, E = (45, 48, 52, 57), (41, 45, 48, 53), (48, 52, 55, 60), (43, 47, 50, 55), (40, 44, 47, 52)
BARS = [A, F_, C, G_, A, F_, E, E]
OST = [0, 2, 1, 3, 2, 1, 3, 2]
for bar in range(8):
    t0 = bar * 4 * BEAT
    ch = BARS[bar]
    hover = bar == 6
    tipbar = bar == 7
    if hover:
        m.add(t0, pad([mtof(n + 24) for n in (52, 56, 59)], 4 * BEAT + 0.2, a=0.4, r=0.2, lp=3200, seed=bar), gain=0.09)
        m.add(t0, tri(mtof(40), 4 * BEAT, rel=0.2), gain=0.06)
        for b in range(4):
            m.add(t0 + b * BEAT, heartbeat(), gain=0.55)
        continue
    if tipbar:
        m.add(t0, pad([mtof(n + 24) for n in (52, 56, 59, 62)], 4 * BEAT, a=0.05, r=0.3, lp=3600, seed=bar), gain=0.11)
        m.add(t0, heartbeat(), gain=0.5)
        m.add(t0 + 0.5 * BEAT, heartbeat(), gain=0.35)
        continue
    m.add(t0, pad([mtof(n + 12) for n in ch], 4 * BEAT + 0.3, a=0.08, r=0.3, lp=2000, seed=bar), gain=0.10)
    for b in range(4):
        tb = t0 + b * BEAT
        root = ch[0] - 12
        m.add(tb, tri(mtof(root if b % 2 == 0 else root + 7), BEAT * 0.65, rel=0.08), gain=0.13)
        if b % 2 == 0:
            m.add(tb, kick(0.3), gain=0.16)
        else:
            m.add(tb, snare(), gain=0.04)
        for e in range(2):
            m.add(tb + e * BEAT / 2, hat(0.035, seed=bar * 8 + b * 2 + e), gain=0.028 if e else 0.018, pan=0.35)
    if bar >= 4:        # brick 7-9 territory: a second, higher ostinato for urgency
        for k in range(8):
            n = ch[OST[k] % 4] + 24
            m.add(t0 + k * BEAT / 2, mallet(mtof(n), 0.35, 0.09), gain=0.035, pan=-0.3 if k % 2 else 0.3)

# ---------------------------------------------------------------- frame 0 hit (the crash lands here)
hook_sfx(m, gain=0.9)

# ---------------------------------------------------------------- the bricks
LINE = [69, 72, 74, 76, 79, 81, 84, 86, 88, 89]          # rising A minor line; brick 10 = F6 (the wrong note)
for k in range(1, R.NFALL + 1):
    tl = R.T_LAND[k - 1]
    pan = -0.25 + 0.05 * k
    m.add(tl, clack(seed=k, low=1.0 if k < 10 else 1.6), gain=0.42 if k < 10 else 0.55, pan=pan)
    m.add(tl, mallet(mtof(LINE[k - 1]), 0.7, 0.22), gain=0.15, verb=0.3, pan=pan)
    if k >= 2:              # the readout counts down: a quick run of counter ticks
        for j in range(4):
            m.add(tl + 0.05 + 0.065 * j, click(3200 - 200 * j, 0.012), gain=0.07, pan=-0.5)
    if k < 10:              # the drop: a short air whoosh before the landing
        m.add(tl - 0.34, whoosh(0.34, 900, 2600, seed=30 + k), gain=0.05)
    else:
        m.add(tl - 0.2, whoosh(0.2, 700, 2200, seed=40), gain=0.07)
# brick 1 of the next loop drops in at the end (its landing is the frame-0 hit)
m.add(END - R.FALL1, whoosh(R.FALL1, 900, 2600, seed=31), gain=0.05)
m.add(-0.001, clack(seed=1), gain=0.42, pan=-0.2)

# scary rocks
m.add(R.T_LAND[5] + 0.06, creak(0.42, 12, 26, seed=6), gain=0.10)
m.add(R.T_LAND[8] + 0.05, creak(0.85, 8, 22, seed=9), gain=0.16)
m.add(R.T_LAND[8], sub_boom(0.8, 41), gain=0.25)

# the detail bubble opens (a lens click and a soft zoom)
m.add(R.T_DETAIL, whoosh(0.28, 2500, 600, seed=12), gain=0.08)
m.add(R.T_DETAIL + 0.2, click(1500, 0.03), gain=0.18)
m.add(R.T_DETAIL + 0.2, bell(mtof(88), 0.8, 0.25), gain=0.04, verb=0.4)

# brick 10 hangs: it appears, then creeps down a notch per beat
m.add(R.T_HOVER, whoosh(0.3, 600, 2400, seed=13), gain=0.06)
for j, b in enumerate((25, 26, 27, 28)):
    m.add(bt(b), click(1100 + 80 * j, 0.02), gain=0.14)
    m.add(bt(b), mallet(mtof(76 + j), 0.3, 0.07), gain=0.05)

# ---------------------------------------------------------------- the tip and the answer
T10 = R.T10
m.add(T10 + 0.12, creak(0.55, 6, 34, seed=21, fc=(520, 1250)), gain=0.20)
m.add(T10 + 0.42, riser(0.52, 300, 2600), gain=0.16)
m.add(R.T_ANSWER, sub_boom(0.9, 44), gain=0.45)
m.add(R.T_ANSWER, snare(), gain=0.14)
for j, n in enumerate((76, 81, 84, 89)):
    m.add(R.T_ANSWER + 0.025 * j, bell(mtof(n), 1.0, 0.35), gain=0.09, verb=0.4, pan=-0.3 + 0.2 * j)
m.add(R.T_ANSWER + 0.05, scribble(0.32), gain=0.10, pan=0.25)
m.add(T10 + 0.8, scribble(0.25, seed=8), gain=0.06, pan=0.1)
m.add(T10 + 0.75, whoosh(0.55, 2600, 350, seed=14), gain=0.20)
# the crash: bricks hit the floor below the frame, running into the frame-0 hit
rng = np.random.default_rng(64)
for j in range(16):
    at = END - 0.16 + 0.03 * j + rng.uniform(-0.01, 0.015)
    addw(at, clack(seed=100 + j, low=0.6), gain=0.30 * (1 - j / 22), pan=0.6 - 0.04 * j)
addw(END - 0.05, sub_boom(0.6, 38), gain=0.3)

out = os.path.join(HERE, "v064.wav")
m.render(out, rt=1.2)
# gentle soft limiter so the clacks don't hold the loudness down (-14 LUFS at -1.5 dBTP after mux)
from scipy.io import wavfile
sr, x = wavfile.read(out)
x = x.astype(np.float64) / 32767
x = np.tanh(2.2 * x) / np.tanh(2.2)
x = x / np.max(np.abs(x)) * 0.89
wavfile.write(out, sr, (x * 32767).astype(np.int16))
print(out)
