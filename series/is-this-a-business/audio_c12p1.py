"""Case 12 ("How the cold killed 12 cars.") score + sound design + narrator (voice A+, tightened +10%),
synced to src/c12p1.json -> out/c12p1.wav (+ out/c12p1_voice.wav, the narration alone, for verify_caps_c12.py).
Loop: the bed is stretched to exactly 10 bars (F C Dm Bb x 2.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; a whoosh runs from the receipt into the seam. No ask line (caption only)."""
import json
import numpy as np
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_c12

T = json.load(open("src/c12p1.json"))
audio_lib.BT = T["end"] / 40.0          # 10 bars of 4 beats tile the whole video (~117 BPM)
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["wait"], T["wait"] + 0.5)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def crank(t0, d, seed=0, gain=0.3, rate=7.0):
    """A starter motor turning a cold engine over: rr-rr-rr, slowing down."""
    if d <= 0.05:
        return
    x = tt(d)
    ph = np.cumsum(rate * (1 - 0.35 * x / d)) / SR
    chuff = 0.3 + 0.7 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * ph)))
    body = signal.sosfilt(sos("lowpass", 700), noise(d, 500 + seed)) * 2.2 + 0.5 * np.sin(2 * np.pi * 62 * x)
    env = np.minimum(1, x / 0.04) * np.clip((d - x) / 0.06, 0, 1)
    m.add(t0, signal.sosfilt(sos("lowpass", 1400), body * chuff * env), gain=gain, pan=-0.1)


def clicks(t, n=3, step=0.11):
    for k in range(n):
        m.add(t + k * step, click(900, 0.03), gain=0.28)


def vroom(t, seed=0, gain=0.2):
    """A cold engine catching: a short crank, then a rumble that settles."""
    crank(t - 0.22, 0.22, seed=seed, gain=gain * 0.8, rate=9)
    d = 0.7
    x = tt(d)
    rum = signal.sosfilt(sos("lowpass", 260), noise(d, 600 + seed)) * 3 + 0.6 * np.sin(2 * np.pi * (48 + 20 * np.exp(-x / 0.12)) * x)
    env = np.minimum(1, x / 0.03) * np.exp(-x / 0.35)
    m.add(t, rum * env, gain=gain)


def zap(t, seed=0):
    d = 0.12
    m.add(t, signal.sosfilt(sos("highpass", 3000), noise(d, 700 + seed)) * np.exp(-tt(d) / 0.03), gain=0.22, pan=0.2)


def wind(t0, t1, gain=0.05):
    d = t1 - t0
    x = tt(d)
    w = signal.sosfilt(sos("bandpass", [300, 1400]), noise(d, 41)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * x + 1))
    env = np.minimum(1, x / 0.3) * np.clip((d - x) / 0.3, 0, 1)
    m.add(t0, w * env, gain=gain, pan=0.3)


def ring(t):
    for k in range(2):
        for j in range(5):
            m.add(t + k * 0.42 + j * 0.05, pulse(1320 if j % 2 else 1180, 0.05, 0.5, 0.01, 4000), gain=0.1, pan=0.3)


# A: the frosty street, the engine cranks and gives up; the stamp
wind(0, T["sF"][0])
crank(0.0, T["reveal"] - 0.05, seed=1, gain=0.32)
clicks(T["reveal"] - 0.02)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)
pop(m, T["reveal"] + 0.3, 79)

# B: the battery drains to 40%
d = T["drain1"] - T["drain0"]
x = tt(d + 0.15)
f = 440 * 2 ** (-x / (d + 0.15))
m.add(T["drain0"], np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.03) * np.clip((d + 0.15 - x) / 0.05, 0, 1), gain=0.07)
error(T["drain1"])

# C: the call, 2 hours
thunk(m, T["sC"][0])
ring(T["sC"][0] + 0.1)
slap(m, T["wait"])
error(T["wait"] + 0.08)

# D: the neighbor's car, then the next
thunk(m, T["sD"][0])
crank(T["sD"][0] + 0.05, T["dead2"] - T["sD"][0] - 0.1, seed=2, gain=0.24)
clicks(T["dead2"] - 0.05, 2)
error(T["dead2"] + 0.05)
crank(T["dead2"] + 0.15, T["dead3"] - T["dead2"] - 0.2, seed=3, gain=0.22)
clicks(T["dead3"] - 0.05, 2)
error(T["dead3"] + 0.05)

# E: 8 AM, the whole street: one dead car after another
thunk(m, T["sE"][0])
for i in range(3, 12):
    at = T["dead4"] + ((i - 3) / 8) * (T["dead12"] - T["dead4"])
    m.add(at, click(1200, 0.02), gain=0.2)
    m.add(at, tri(mtof(50 - (i % 3)), 0.14), gain=0.18)

# F: car to car with the jump starter; the receipt; HIS PAY
thunk(m, T["sF"][0])
pop(m, T["sF"][0] + 0.15, 84)
for k in range(12):
    at = T["starts"][k]
    zap(at, seed=k)
    vroom(at + 0.04, seed=k, gain=0.12)
    pop(m, at + 0.08, 76 + (k % 6) * 2)
for i, at in enumerate([T["pros"], T["charge"], T["n12"]]):
    pop(m, at, 79 + i * 3)
m.add(T["pay"] - 0.35, riser(0.35, 600, 2400), gain=0.16)
ding_chord(m, T["pay"])

# loop back into frame 0
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_c12.load_lines())
cues = place(caps_c12.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c12p1_spans.json", "w"), indent=1)
m.render("out/c12p1.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/c12p1_voice.wav", rt=1.4)
print("out/c12p1.wav")
