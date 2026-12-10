"""Case 14 ("How one favor became 7 pets.") score + sound design + narrator (Fish "adrian", untouched takes),
synced to src/c14p1.json -> out/c14p1.wav (+ out/c14p1_voice.wav, the narration alone, for verify_caps_c14.py).
Loop: the bed is stretched to exactly 10 bars (F C Dm Bb x 2.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; a whoosh runs from the receipt into the seam. No ask line (caption only)."""
import json
import numpy as np
import narrator; narrator.setup("lines_c14.py")   # Fish "adrian", untouched takes, Whisper re-check
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_c14

T = json.load(open("src/c14p1.json"))
audio_lib.BT = T["end"] / 40.0          # 10 bars of 4 beats tile the whole video
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def jingle(t, d=0.5, n=9, seed=0, gain=0.1):
    """Keys on a ring."""
    r = np.random.default_rng(seed)
    for k in range(n):
        at = t + d * (k / n) + float(r.uniform(0, 0.03))
        m.add(at, click(float(r.uniform(3800, 7500)), 0.02), gain=gain * float(r.uniform(0.5, 1.0)), pan=float(r.uniform(-0.3, 0.5)))
        m.add(at, bell(float(r.uniform(2600, 4200)), 0.12, 0.3), gain=gain * 0.25, pan=0.2)


def mew(t, f0=620, d=0.34, gain=0.09):
    """A small cartoon mew: a gliding buzzy tone through a vowel-ish band."""
    x = tt(d)
    f = f0 * (1 + 0.55 * np.sin(np.pi * x / d) ** 1.5) * (1 + 0.01 * np.sin(2 * np.pi * 7 * x))
    ph = np.cumsum(f) / SR
    s = signal.sosfilt(sos("bandpass", [700, 3200]), 0.6 * np.sin(2 * np.pi * ph) + 0.4 * (2 * (ph % 1) - 1))
    env = np.minimum(1, x / 0.04) * np.clip((d - x) / 0.1, 0, 1)
    m.add(t, s * env, gain=gain, pan=-0.1, verb=0.15)


def woof(t, gain=0.12, seed=0):
    """A small cartoon woof: a low pitch drop with a breathy attack."""
    d = 0.16
    x = tt(d)
    f = 330 * (1 - 0.35 * x / d)
    ph = np.cumsum(f) / SR
    s = signal.sosfilt(sos("lowpass", 1600), 2 * (ph % 1) - 1) * np.exp(-x / 0.06)
    s = s + 0.3 * signal.sosfilt(sos("bandpass", [600, 2500]), noise(d, 300 + seed)) * np.exp(-x / 0.03)
    m.add(t, s, gain=gain, pan=0.2)


def knock(t):
    for k in range(2):
        m.add(t + k * 0.14, kick(0.12), gain=0.32)
        m.add(t + k * 0.14, click(900, 0.02), gain=0.2)


def rumble(t0, t1, gain=0.06):
    """Suitcase wheels on the stairs."""
    d = t1 - t0
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [90, 400]), noise(d, 55)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 11 * x)))
    m.add(t0, s * np.minimum(1, x / 0.2) * np.clip((d - x) / 0.3, 0, 1), gain=gain)


def shutter(t):
    m.add(t, click(2600, 0.015), gain=0.3)
    m.add(t + 0.06, signal.sosfilt(sos("bandpass", [1500, 6000]), noise(0.08, 9)) * np.exp(-tt(0.08) / 0.02), gain=0.25)


# A: Dec 22, the key changes hands, the cat
jingle(0.08, d=0.55, seed=1)
mew(0.7)

# the stakes beat: a knock, the ME TOO! stamp, the dog
knock(T["reveal"] - 0.32)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.15)
woof(T["reveal"] + 0.45, seed=1)
woof(T["reveal"] + 0.62, seed=2)
jingle(T["reveal"] + 0.9, d=0.4, n=6, seed=2)

# Q: the queue down the stairs, one pop per pet
thunk(m, T["sQ"][0])
rumble(T["sQ"][0], T["sQ"][1])
pets_q = [T["wknock"] + (i / 4) * (T["wtown"] - T["wknock"]) for i in range(5)]
for i, at in enumerate(pets_q):
    pop(m, at, 74 + 2 * i)
    m.add(at, click(1700, 0.015), gain=0.15)
mew(pets_q[1] + 0.1, f0=700, gain=0.06)

# C: the chart (7 AM ticks, then 7 PM ticks on "twice"), the keys
thunk(m, T["sC"][0])
for i in range(7):
    m.add(T["sC"][0] + 0.2 + i * 0.1, click(2400 + 120 * i, 0.012), gain=0.22)
    m.add(T["wtwice"] - 0.05 + i * 0.1, click(2600 + 120 * i, 0.012), gain=0.22)
    pop(m, T["wtwice"] - 0.05 + i * 0.1, 76 + i)
jingle(T["sC"][0] + 0.1, d=1.6, n=14, seed=3, gain=0.07)

# C2: the house from outside, two rounds of quick steps, day into night
thunk(m, T["sC2"][0])
D = T["sC2"][1] - T["sC2"][0]
steps(m, T["sC2"][0] + 0.05, T["sC2"][0] + D * 0.46, gain=0.2, rate=0.09)
m.add(T["sC2"][0] + D * 0.45, whoosh(0.6, 2500, 400, seed=8), gain=0.12)
steps(m, T["sC2"][0] + D * 0.5, T["sC2"][1] - 0.12, gain=0.2, rate=0.08)
pop(m, T["w14"] + 0.05, 84)

# D: day 3, the phone never stops
thunk(m, T["sD"][0])
for at in [T["wowners"] - 0.15, T["wowners"] + 0.2, T["wphotos"] - 0.05, T["wphotos"] + 0.3, T["wevery2"], T["whour"]]:
    notify(m, at)
shutter(T["wphotos"])
shutter(T["whour"])
woof(T["sD"][0] + 0.5, gain=0.08, seed=3)

# E: door to door, +$15 each; the receipt; HIS PAY
thunk(m, T["sE"][0])
for k, at in enumerate(T["visitsE"]):
    m.add(at - 0.12, click(1100, 0.03), gain=0.18)           # the door
    pop(m, at + 0.05, 76 + (k % 5) * 2)
    m.add(at + 0.08, bell(mtof(91), 0.25, 0.4), gain=0.06, pan=0.3)
for i, at in enumerate([T["pros"], T["charge"], T["n140"]]):
    pop(m, at, 79 + i * 3)
m.add(T["pay"] - 0.35, riser(0.35, 600, 2400), gain=0.16)
ding_chord(m, T["pay"])

# loop back into frame 0
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_c14.load_lines())
cues = place(caps_c14.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c14p1_spans.json", "w"), indent=1)
m.render("out/c14p1.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/c14p1_voice.wav", rt=1.4)
print("out/c14p1.wav")
