"""Case 13 ("How one bike became 4 hours.") score + sound design + narrator (v1: voice A+ tightened +10%; v2, 6 Dec: Fish "adrian"),
synced to src/c13p1.json -> out/c13p1.wav (+ out/c13p1_voice.wav, the narration alone, for verify_caps_c13.py).
Loop: the bed is stretched to exactly 10 bars (F C Dm Bb x 2.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; a whoosh runs from the receipt into the seam. No ask line (caption only)."""
import json
import numpy as np
import narrator; narrator.setup("lines_c13.py")   # v2 (6 Dec): Fish "adrian", untouched takes, Whisper re-check
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_c13

T = json.load(open("src/c13p1.json"))
audio_lib.BT = T["end"] / 40.0          # 10 bars of 4 beats tile the whole video
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["wback"], T["wback"] + 1.3)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def scrape(t, d=0.3, seed=0, gain=0.12):
    """A box cutter through packing tape and cardboard."""
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [700, 3800]), noise(d, 900 + seed)) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 45 * x)))
    env = np.minimum(1, x / 0.03) * np.clip((d - x) / 0.06, 0, 1)
    m.add(t, s * env, gain=gain, pan=0.15)


def clatter(t, d=0.7, n=34, seed=0, gain=0.2):
    """Metal parts and screws hitting the floor."""
    r = np.random.default_rng(seed)
    for k in range(n):
        at = t + d * (r.uniform() ** 1.6)
        m.add(at, click(float(r.uniform(2200, 6500)), 0.012), gain=gain * float(r.uniform(0.3, 1.0)), pan=float(r.uniform(-0.6, 0.6)))
    m.add(t, signal.sosfilt(sos("lowpass", 900), noise(0.25, 70 + seed)) * np.exp(-tt(0.25) / 0.06), gain=0.4)


def rustle(t, d=0.35, seed=0, gain=0.08):
    x = signal.sosfilt(sos("bandpass", [1800, 6500]), noise(d, 500 + seed))
    env = np.minimum(1, tt(d) / 0.05) * np.clip((d - tt(d)) / 0.08, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt(d)))
    m.add(t, x * env, gain=gain, pan=-0.2)


def scribble(t, d=0.28, seed=0):
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [1500, 5000]), noise(d, 600 + seed)) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 14 * x)))
    m.add(t, s * np.clip((d - x) / 0.04, 0, 1), gain=0.16, pan=-0.3)


def drill(t, d=0.22, seed=0, gain=0.11):
    """A short cordless-drill whirr (rising buzz)."""
    x = tt(d)
    f = 180 + 260 * np.minimum(1, x / 0.08)
    ph = np.cumsum(f) / SR
    buzz = signal.sosfilt(sos("bandpass", [300, 3200]), (2 * (ph % 1) - 1) + 0.4 * noise(d, 800 + seed))
    env = np.minimum(1, x / 0.02) * np.clip((d - x) / 0.04, 0, 1)
    m.add(t, buzz * env, gain=gain, pan=0.1)


# A: the box cutter (one stroke per saw), the flaps; the stamp with the parts crash
for k in range(4):
    scrape(0.02 + k * 0.42, d=0.28, seed=k)
m.add(T["reveal"] - 0.25, whoosh(0.3, 400, 2500, seed=3), gain=0.18)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
clatter(T["reveal"] - 0.05, d=0.75, n=40, seed=1)
slap(m, T["reveal"])
error(T["reveal"] + 0.15)

# B: 30 MIN (zoom in), crossed out, back out to the 84 parts
zoom_in(m, T["w30"] - 0.12, 0.3)
scribble(T["wbut"])
scribble(T["wbut"] + 0.16, d=0.2, seed=1)
zoom_out(m, T["w84"] - 0.15, 0.3)
pop(m, T["w84"] + 0.12, 79)
clatter(T["w84"] + 0.1, d=0.25, n=8, seed=2, gain=0.12)

# C: the sheet, three question marks, it turns upside down
thunk(m, T["sC"][0])
rustle(T["sC"][0] + 0.05, d=0.4, seed=1)
for i, dt in enumerate([-0.05, 0.1, 0.25]):
    pop(m, T["wwords"] + dt, 76 + i * 3)
rustle(T["wpics"] - 0.05, d=0.4, seed=2, gain=0.1)
m.add(T["wpics"] - 0.05, whoosh(0.4, 500, 3000, seed=6), gain=0.12)

# D: midnight: the phone torch, searching under the couch; the empty slot
thunk(m, T["sD"][0])
m.add(T["sD"][0] + 0.12, click(1400, 0.03), gain=0.25)
for k in range(5):
    m.add(T["sD"][0] + 0.4 + k * 0.28, signal.sosfilt(sos("lowpass", 1200), noise(0.12, 40 + k)) * np.exp(-tt(0.12) / 0.04), gain=0.12, pan=0.4)
error(T["wmiss"] + 0.05)

# E: 1 AM (a single clock chime), the handlebars on backwards
thunk(m, T["sE"][0])
m.add(T["w1am"], bell(mtof(69), 1.4, 0.5), gain=0.12, verb=0.4)
zoom_in(m, T["wback"] - 0.1, 0.35)
wahwah(m, T["wback"] + 0.05)

# F: every apartment lights up with a box (rising pops)
thunk(m, T["sF"][0])
for k in range(9):
    at = T["wins0"] + (k / 9) * (T["wins1"] - T["wins0"])
    m.add(at, click(1500, 0.015), gain=0.18)
    pop(m, at + 0.02, 72 + k)

# G: Dec 23, a drill whirr per gift; the receipt; HIS PAY
thunk(m, T["sG"][0])
for k, at in enumerate(T["builds"]):
    drill(at - 0.18, d=0.2, seed=k)
    pop(m, at + 0.05, 76 + (k % 6) * 2)
for i, at in enumerate([T["pros"], T["charge"], T["n10"]]):
    pop(m, at, 79 + i * 3)
m.add(T["pay"] - 0.35, riser(0.35, 600, 2400), gain=0.16)
ding_chord(m, T["pay"])

# loop back into frame 0
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_c13.load_lines())
cues = place(caps_c13.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c13p1_spans.json", "w"), indent=1)
m.render("out/c13p1.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/c13p1_voice.wav", rt=1.4)
print("out/c13p1.wav")
