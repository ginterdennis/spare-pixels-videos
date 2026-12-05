"""067 score + sound design (no voice). 128 BPM, 8 bars = 15.0 s, tiling the loop, key of D minor.

Bars 1-4 (0-7.5 s) the battle: Dm - Bb - F - C, plucked bass on eighths, kick/clap, hats, a pizzicato ostinato.
Bar 5 (7.5-9.4 s) the lone rock: the band drops out, a heartbeat and a ticking clock over an A pedal.
Bar 6 (9.4-11.25 s) the comeback starts: bass and a half-time kick come back. Bars 7-8 (11.25-15.0 s) full groove,
rising; the last catch lands on beat 30 (14.06 s) with an A major sting (the dominant), and a riser carries it into
the downbeat = the frame-0 hit, where it resolves to D minor.
Every catch has its own sound by winner: rock = a stone knock, paper = a paper slap/whoosh, scissors = a snip. In the
comeback every rock catch also plays the next note of a rising D minor pentatonic line (the snowball). Red-pencil
scribbles under the pencil marks. Original, synthesized here."""
import sys, os
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from scipy import signal
from kit import *
from hook import hook_sfx
import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
END, BEAT = R.END, R.BEAT
bt = lambda b: b * BEAT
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


def pizz(f, d=0.28):
    t = tt(d)
    s = sum((0.55 ** (h - 1)) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (14 + 9 * h)) for h in range(1, 6))
    return s * np.minimum(1, t / 0.0015)


def stone(seed=0, low=1.0):
    """rock wins: a dry stone knock (band-passed crack + two body modes + low thump)."""
    t = tt(0.16)
    rng = np.random.default_rng(seed)
    n = signal.sosfilt(sos("bandpass", [600, 3000]), rng.standard_normal(len(t))) * np.exp(-t / 0.010)
    f1 = 380 * (0.85 + 0.3 * rng.random())
    body = np.sin(2 * np.pi * f1 * t) * np.exp(-t / 0.03) + 0.4 * np.sin(2 * np.pi * 2.3 * f1 * t) * np.exp(-t / 0.015)
    thump = np.sin(2 * np.pi * (65 + 50 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.05)
    return (0.9 * n + 0.6 * body + low * thump) * np.minimum(1, t / 0.0008)


def slap(seed=0):
    """paper wins: a sheet slapped over something (a soft broadband slap + a short rustle)."""
    t = tt(0.14)
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(len(t))
    slap_ = signal.sosfilt(sos("bandpass", [900, 5200]), n) * np.exp(-t / 0.018)
    rust = signal.sosfilt(sos("bandpass", [3000, 9000]), rng.standard_normal(len(t)))
    rust *= np.exp(-t / 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 60 * t))
    return (slap_ + 0.35 * rust) * np.minimum(1, t / 0.002)


def snip(seed=0):
    """scissors win: two quick metallic clicks (the blades closing) with a ring."""
    t = tt(0.12)
    rng = np.random.default_rng(seed)
    out = np.zeros(len(t))
    for k, t0 in enumerate((0.0, 0.032 + 0.008 * rng.random())):
        i0 = int(t0 * SR)
        tk = t[: len(t) - i0]
        n = signal.sosfilt(sos("highpass", 4500), rng.standard_normal(len(tk))) * np.exp(-tk / 0.004)
        f = 3100 * (0.9 + 0.2 * rng.random()) * (1.12 if k else 1.0)
        ring = np.sin(2 * np.pi * f * tk) * np.exp(-tk / 0.018) * 0.5
        out[i0:] += (n + ring) * (0.75 if k else 1.0)
    return out


def heartbeat():
    t = tt(0.5)

    def thump(t0, g):
        tt0 = np.clip(t - t0, 0, None)
        return g * np.sin(2 * np.pi * (48 + 30 * np.exp(-tt0 / 0.03)) * tt0) * np.exp(-tt0 / 0.07) * (t >= t0)
    return thump(0, 1.0) + thump(0.17, 0.7)


def scribble(d=0.3, seed=4):
    t = tt(d)
    n = signal.sosfilt(sos("bandpass", [2500, 7000]), noise(d, seed))
    env = (0.55 + 0.45 * np.sin(2 * np.pi * 17 * t)) * np.sin(np.pi * t / d) ** 0.5
    return n * env


def clap(seed=0):
    t = tt(0.18)
    n = signal.sosfilt(sos("bandpass", [900, 4000]), noise(0.18, seed))
    env = np.zeros(len(t))
    for k, t0 in enumerate((0, 0.011, 0.022)):
        env += (t >= t0) * np.exp(-np.clip(t - t0, 0, None) / (0.006 if k < 2 else 0.05))
    return n * env


# ---------------------------------------------------------------- music
Dm, Bb, F, C, A_ = (38, 41, 45, 50), (34, 38, 41, 46), (41, 45, 48, 53), (36, 40, 43, 48), (33, 37, 40, 45)
BARS = [Dm, Bb, F, C, A_, Dm, Bb, A_]
OST = [0, 2, 3, 2, 1, 3, 2, 3]
for bar in range(8):
    t0 = bar * 4 * BEAT
    ch = BARS[bar]
    if bar == 4:                                    # the lone rock: everything drops out
        m.add(t0, pad([mtof(n + 24) for n in (45, 49, 52)], 4 * BEAT + 0.3, a=0.3, r=0.3, lp=2600, seed=bar), gain=0.10)
        m.add(t0, tri(mtof(33), 4 * BEAT, rel=0.2), gain=0.07)
        for b in range(4):
            m.add(t0 + b * BEAT, heartbeat(), gain=0.30)
            m.add(t0 + b * BEAT, click(900, 0.03), gain=0.10)
        for e in range(8):
            m.add(t0 + e * BEAT / 2, click(2400 if e % 2 else 1900, 0.02), gain=0.16, pan=0.4)
        for e in range(16):                         # a tense high tremolo on the A (strings-like)
            m.add(t0 + e * BEAT / 4, pizz(mtof(81 if e % 2 else 76), 0.12), gain=0.035, pan=-0.35 if e % 2 else 0.35)
        continue
    m.add(t0, pad([mtof(n + 12) for n in ch[1:]], 4 * BEAT + 0.3, a=0.06, r=0.3, lp=2200, seed=bar), gain=0.085)
    half = bar == 5
    for b in range(4):
        tb = t0 + b * BEAT
        if half:
            if b % 2 == 0:
                m.add(tb, kick(0.35), gain=0.15)
            m.add(tb, pizz(mtof(ch[0] + 12)), gain=0.20)
            continue
        if b % 2 == 0:
            m.add(tb, kick(0.32), gain=0.14)
            m.add(tb, click(3000, 0.012), gain=0.05)
        else:
            m.add(tb, clap(seed=bar * 4 + b), gain=0.09)
        for e in range(2):
            m.add(tb + e * BEAT / 2, pizz(mtof(ch[0] + 12 if e == 0 else ch[0] + 24), 0.22), gain=0.16)
            m.add(tb + e * BEAT / 2, hat(0.035, seed=bar * 8 + b * 2 + e), gain=0.03 if e else 0.02, pan=0.35)
    if bar in (0, 1, 2, 3, 6, 7):                   # pizzicato ostinato on 16ths, brighter in the finale
        for k in range(16 if bar >= 6 else 8):
            step = BEAT / 4 if bar >= 6 else BEAT / 2
            n = ch[OST[k % 8] % 4] + 24 + (12 if (bar >= 6 and k % 4 == 3) else 0)
            m.add(t0 + k * step, pizz(mtof(n), 0.2), gain=0.065, pan=-0.3 if k % 2 else 0.3)
# finale riser into the last catch, then the A major sting and a riser into the downbeat (loop)
m.add(bt(28), riser(2 * BEAT, 300, 2400), gain=0.10)

# ---------------------------------------------------------------- frame 0: the cut-outs land in their corners
hook_sfx(m, gain=0.75)
for k in range(10):
    m.add(0.004 * k, slap(seed=200 + k), gain=0.05)

# ---------------------------------------------------------------- every catch
SNOW = [62, 65, 67, 69, 72, 74, 77, 79, 81, 84, 86, 89, 91, 93, 96]       # D minor pentatonic, rising
last_t = -1
dens = []
rock_n = 0
for (st, j, old, new, att) in R.EVENTS:
    te = R.vt(st)
    x = R.POS[min(st, R.S_LAST), j, 0]
    pan = float(np.clip((x - 510) / 430 * 0.6, -0.6, 0.6))
    recent = sum(1 for d in dens if te - d < 0.08)
    dens.append(te)
    g = 1.0 / (1 + 0.6 * recent)
    if new == R.ROCK:
        m.add(te, stone(seed=st + j, low=0.45), gain=0.22 * g, pan=pan)
    elif new == R.PAPER:
        m.add(te, slap(seed=st + j), gain=0.18 * g, pan=pan)
    else:
        m.add(te, snip(seed=st + j), gain=0.15 * g, pan=pan)
    if new == R.ROCK and te > R.T_PAPER0:          # the snowball
        rock_n += 1
        n = SNOW[min(len(SNOW) - 1, rock_n // 3)]
        m.add(te, mallet(mtof(n), 0.4, 0.12), gain=0.07 * g, verb=0.25, pan=pan)

# ---------------------------------------------------------------- story beats
# the rock team collapses (6.8-7.5 s): a falling pizzicato run
for k, n in enumerate((74, 72, 69, 67, 65, 62, 60, 57)):
    m.add(6.83 + 0.085 * k, pizz(mtof(n), 0.25), gain=0.08)
# the lone rock gets circled (pencil) + a low hit
m.add(R.T_LONE0, sub_boom(0.9, 44), gain=0.18)
m.add(R.T_LONE0, bell(mtof(57), 1.2, 0.5), gain=0.06, verb=0.4)
m.add(R.T_LONE0 + 0.02, scribble(0.32, seed=5), gain=0.11, pan=-0.2)
m.add(R.T_LONE0 + 0.02, scribble(0.3, seed=6), gain=0.08, pan=-0.5)
# paper is out: a paper rip + the pencil X
rip = signal.sosfilt(sos("bandpass", [1500, 8000]), noise(0.35, 11)) * np.exp(-tt(0.35) / 0.12)
rip *= 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * tt(0.35)))
m.add(R.T_PAPER0, rip, gain=0.14)
m.add(R.T_PAPER0, sub_boom(0.7, 40), gain=0.14)
m.add(R.T_PAPER0 + 0.04, scribble(0.3, seed=8), gain=0.11, pan=0.0)
# rock takes the lead again (12.3 s): a small lift
m.add(12.33, bell(mtof(86), 0.9, 0.3), gain=0.05, verb=0.4)

# ---------------------------------------------------------------- the answer (beat 30) and the loop
T = R.T_ANS
m.add(T, sub_boom(1.0, 45), gain=0.30)
m.add(T, stone(seed=999, low=0.8), gain=0.45)
m.add(T, snare(), gain=0.16)
for k, n in enumerate((57, 61, 64, 69, 73, 76)):            # A major sting
    m.add(T + 0.02 * k, bell(mtof(n + 12), 1.2, 0.4), gain=0.09, verb=0.45, pan=-0.3 + 0.12 * k)
m.add(T, pad([mtof(n) for n in (57, 61, 64, 69)], 2 * BEAT + 0.1, a=0.02, r=0.25, lp=3400, seed=77), gain=0.12)
m.add(T, tri(mtof(33), 2 * BEAT, rel=0.15), gain=0.10)
m.add(T + 0.03, scribble(0.3, seed=12), gain=0.10, pan=0.4)
m.add(T + 0.08, scribble(0.32, seed=13), gain=0.10, pan=-0.3)
# the rocks hop (a ripple of soft knocks)
for k in range(10):
    m.add(T + 0.05 + 0.03 * k, stone(seed=500 + k, low=0.4), gain=0.05, pan=-0.5 + 0.1 * k)
# the fly-back: a reversed whoosh + a quick flutter of flipping cut-outs, landing on the frame-0 hit
m.add(R.T_FB0, whoosh(END - R.T_FB0, 500, 4200, seed=21), gain=0.20)
m.add(R.T_FB0 + 0.05, riser(END - R.T_FB0 - 0.05, 400, 2600), gain=0.10)
rng = np.random.default_rng(7)
for k in range(18):
    m.add(R.T_FB0 + 0.08 + 0.018 * k + rng.uniform(0, 0.01), slap(seed=300 + k), gain=0.035, pan=rng.uniform(-0.5, 0.5))

out = os.path.join(HERE, "v067.wav")
m.render(out, rt=1.2)
from scipy.io import wavfile
sr, x = wavfile.read(out)
x = x.astype(np.float64) / 32767
x = np.tanh(2.0 * x) / np.tanh(2.0)
x = x / np.max(np.abs(x)) * 0.89
wavfile.write(out, sr, (x * 32767).astype(np.int16))
print(out)
