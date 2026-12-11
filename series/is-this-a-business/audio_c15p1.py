"""Case 15 ("How one box became 2 hours.") score + sound design + narrator (Fish "adrian", untouched takes),
synced to src/c15p1.json -> out/c15p1.wav (+ out/c15p1_voice.wav, the narration alone, for verify_caps_c15.py).
Loop: the bed is stretched to exactly 10 bars (F C Dm Bb x 2.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; a whoosh runs from the receipt into the seam. No ask line (caption only)."""
import json
import numpy as np
import narrator; narrator.setup("lines_c15.py")   # Fish "adrian", untouched takes, Whisper re-check
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_c15

T = json.load(open("src/c15p1.json"))
audio_lib.BT = T["end"] / 40.0          # 10 bars of 4 beats tile the whole video
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def wind(t0, t1, gain=0.05, seed=3):
    """Cold street air: band-passed noise that swells and falls."""
    d = t1 - t0
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [250, 1400]), noise(d, 70 + seed)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * x + seed))
    m.add(t0, s * np.minimum(1, x / 0.3) * np.clip((d - x) / 0.3, 0, 1), gain=gain)


def tape(t, d=0.34, gain=0.12, seed=0):
    """A strip of packing tape pulled off the roll."""
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [1800, 7000]), noise(d, 400 + seed)) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 38 * x)))
    m.add(t, s * np.minimum(1, x / 0.02) * np.clip((d - x) / 0.06, 0, 1), gain=gain, pan=0.15)


def printer(t, d=0.3, gain=0.08):
    """The label printer: a short buzzy feed."""
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [500, 2600]), np.sign(np.sin(2 * np.pi * 95 * x)) + 0.4 * noise(d, 21))
    m.add(t, s * np.minimum(1, x / 0.02) * np.clip((d - x) / 0.05, 0, 1), gain=gain, pan=-0.2)


def bonk(t, gain=0.3):
    """The box bumps into the size frame."""
    m.add(t, kick(0.12), gain=gain)
    m.add(t, click(700, 0.03), gain=0.2)


# A: frame 0, the cold street, the line shuffles
wind(0.0, T["sB"][1], gain=0.05)
steps(m, 0.25, 0.9, gain=0.12, rate=0.2)

# the stakes beat: the wide shot, OUT THE DOOR!
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.15)
m.add(T["reveal"] - 0.05, whoosh(0.4, 3000, 500, seed=2), gain=0.12)

# C: inside at the counter, 1h 00m; the box hits the frame, WRONG SIZE!
thunk(m, T["sC"][0])
pop(m, T["sC"][0] + 0.05, 86)
bonk(T["wwrong"] - 0.12)
bonk(T["wwrong"] + 0.12, gain=0.22)
slap(m, T["wwrong"])
error(T["wwrong"] + 0.12)

# D: repack (tape), the walk back to the end of the line
thunk(m, T["sD"][0])
tape(T["wrepack"] - 0.05, seed=1)
tape(T["wrepack"] + 0.35, d=0.28, seed=2)
steps(m, T["wrepack"] + 0.7, T["wagain"], gain=0.2, rate=0.11)
wind(T["sD"][0], T["sD"][1], gain=0.04, seed=5)
m.add(T["wagain"] + 0.05, tri(mtof(50), 0.4), gain=0.18)

# E: the building at night, the windows light up one by one
thunk(m, T["sE"][0])
for k, at in enumerate(T["wins"]):
    pop(m, at, 74 + (k % 5) * 2)
    m.add(at, click(1500 + 80 * k, 0.012), gain=0.14)

# F: the lobby, Sunday: tape, labels, a stack of 50 boxes; the receipt; HIS PAY
thunk(m, T["sF"][0])
for k, at in enumerate(T["boxesF"]):
    if k < 8 or k % 3 == 0:
        tape(at - 0.1, d=0.14 if k > 6 else 0.22, gain=0.06 if k > 6 else 0.1, seed=10 + k)
    if k < 6 or k % 4 == 0:
        printer(at - 0.32, d=0.2)
    m.add(at, click(1200 + 40 * (k % 12), 0.02), gain=0.12 if k < 10 else 0.07)
    if k % 5 == 0:
        pop(m, at + 0.03, 76 + (k // 5) % 6 * 2)
for i, at in enumerate([T["pros"], T["charge"], T["n50"]]):
    pop(m, at, 79 + i * 3)
m.add(T["pay"] - 0.35, riser(0.35, 600, 2400), gain=0.16)
ding_chord(m, T["pay"])

# loop back into frame 0
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_c15.load_lines())
cues = place(caps_c15.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c15p1_spans.json", "w"), indent=1)
m.render("out/c15p1.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/c15p1_voice.wav", rt=1.4)
print("out/c15p1.wav")
