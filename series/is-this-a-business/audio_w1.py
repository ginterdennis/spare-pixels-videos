""""Worth paying for?" episode 1 ("Worth $100 to build a bike?"): score + sound design + narrator (Fish "ethan"),
synced to src/w1.json -> out/w1.wav (+ out/w1_voice.wav, the narration alone, for verify_caps_w1.py).
Loop: the bed is stretched to exactly 14 bars (F C Dm Bb x 3.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; the wrench ratchet of scene A also runs in the loop pre-roll. No ask line."""
import json
import numpy as np
import narrator; narrator.setup("lines_w1.py")   # Fish "ethan", untouched takes, Whisper re-check
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_w1

T = json.load(open("src/w1.json"))
audio_lib.BT = T["end"] / 56.0          # 14 bars of 4 beats tile the whole video
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.40, quiet=[(T["reveal"], T["reveal"] + 0.7), (T["wpay"] - 0.1, T["wpay"] + 0.6)])
hook_sfx(m, gain=0.8)


def ratchet(t0, t1, rate=0.571 / 2, seed=0, gain=0.14):
    """A socket wrench: short bursts of 3 ticks, twice per wrench turn (scene A's wrench swings with sin(t * 11))."""
    r = np.random.default_rng(seed)
    t = t0
    while t < t1:
        for j in range(3):
            m.add(t + j * 0.035, click(float(r.uniform(3200, 4200)), 0.008), gain=gain, pan=0.25)
        t += rate


def printer(t, d=0.28, seed=0, gain=0.11):
    """A receipt printer feeding one line: a buzzy dot-matrix burst."""
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [1200, 5200]), noise(d, 300 + seed)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 60 * x)))
    m.add(t, s * np.minimum(1, x / 0.01) * np.clip((d - x) / 0.03, 0, 1), gain=gain, pan=-0.15)


def till(t):
    """Cash-register style total: a bright two-note bell + a click."""
    m.add(t, click(2600, 0.02), gain=0.3)
    m.add(t, bell(mtof(84), 1.0, 0.35), gain=0.12, verb=0.3)
    m.add(t + 0.08, bell(mtof(91), 1.2, 0.4), gain=0.12, verb=0.3)


def stamp(t, big=False):
    m.add(t - 0.12, whoosh(0.14, 3000, 600, seed=int(t * 7)), gain=0.16)
    slap(m, t)
    m.add(t, sub_boom(0.6 if big else 0.4, 50), gain=0.4 if big else 0.28)


# A (frame 0): the wrench at the head tube
ratchet(0.0, T["reveal"] - 0.1)
# the stakes stamp + the cut at 1.4 s, then the time-lapse (a fast clock)
m.add(T["reveal"] - 0.3, whoosh(0.32, 400, 2800, seed=3), gain=0.18)
stamp(T["reveal"], big=True)
ticks(m, T["reveal"] + 0.15, T["sB"][1] - 0.8, rate=0.09)
for k, at in enumerate([T["sB"][0] + 0.45, T["sB"][0] + 1.25]):          # front wheel, handlebars click on
    pop(m, at, 74 + 3 * k)
zoom_in(m, T["sB"][1] - 0.75, 0.4)
wahwah(m, T["sB"][1] - 0.45)

# C: the receipt prints; HIS COST lands
thunk(m, T["sC"][0])
for k, at in enumerate([T["sC"][0] + 0.05, T["wso"] + 0.05, T["w30"], T["w30"] + 0.8, T["wcost"] - 0.2]):
    printer(at - 0.1, seed=k)
m.add(T["w30"] + 0.75, whoosh(0.25, 2000, 500, seed=9), gain=0.12)     # the photo flips on
zoom_in(m, T["zC"], 0.4)
till(T["w120"])

# D: the bike shop: she builds it fast (ratchet + a pop per part), PRACTICE, 45 MIN
thunk(m, T["sD"][0])
ratchet(T["sD"][0] + 0.1, T["sD"][1] - 0.3, rate=0.12, seed=2, gain=0.12)
a, b = T["sD"][0] + 0.15, T["sD"][1] - 0.5
for i in range(5):
    pop(m, a + (b - a) * i / 4, 76 + 2 * i)
stamp(T["wprac"])
m.add(T["w45"] - 0.05, click(1500, 0.03), gain=0.3)
m.add(T["w45"], bell(mtof(81), 0.8, 0.3), gain=0.1, verb=0.3)

# D2: the shop's cost prints
thunk(m, T["sD2"][0])
for k, at in enumerate([T["sD2"][0] + 0.05, T["wshop"] - 0.05, T["wshop"] + 0.45, T["w40"] - 0.25]):
    printer(at - 0.1, seed=10 + k)
till(T["w40"])

# E: the value ruler: marks, the bracket, the fill (value created), the price drops, the split
thunk(m, T["sE"][0])
pop(m, T["sE"][0] + 0.08, 72)
pop(m, T["sE"][0] + 0.22, 76)
pop(m, T["whis"] + 0.1, 79)
pop(m, T["wshopc"] + 0.1, 79)
m.add(T["w80"], click(2000, 0.02), gain=0.25)
m.add(T["wval"] - 0.05, riser(0.7, 300, 1500), gain=0.2)
m.add(T["wval"] + 0.6, bell(mtof(84), 1.2, 0.5), gain=0.1, verb=0.4)
m.add(T["wprice"] - 0.12, whoosh(0.35, 3500, 500, seed=12), gain=0.2)
thunk(m, T["wprice"] + 0.25)
m.add(T["wsplit"], whoosh(0.45, 600, 3200, seed=13), gain=0.18)
pop(m, T["wsplit"] + 0.15, 77)
pop(m, T["wsplit"] + 0.35, 81)

# F: his break-even hour; F2: PAY
thunk(m, T["sF"][0])
printer(T["sF"][0] + 0.1, seed=20)
till(T["w25"])
thunk(m, T["sF2"][0])
m.add(T["sF2"][0] + 0.1, whoosh(0.5, 500, 2500, seed=21), gain=0.12)  # the bill slides over the counter
stamp(T["wpay"] - 0.05, big=True)

# G: built right in an hour (a calm clock, parts click on, the check)
thunk(m, T["sG"][0])
for k in range(int((T["sG"][1] - T["sG"][0]) / 0.5)):
    m.add(T["sG"][0] + 0.2 + k * 0.5, click(2400 if k % 2 else 2000, 0.012), gain=0.18, pan=0.35)
pop(m, T["wbuild"], 76)
pop(m, T["wbuild"] + 0.3, 79)
notify(m, T["wright"])
# G2: your break-even hour, DO IT YOURSELF
thunk(m, T["sG2"][0])
till(T["sG2"][0] + 0.2)
stamp(T["wself"] - 0.45, big=True)
ding_chord(m, T["wself"] - 0.4)

# the loop pre-roll: scene A's wrench again, a swoosh into frame 0
ratchet(T["cardOut"] + 0.02, T["end"] - 0.03, seed=0)
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_w1.load_lines())
cues = place(caps_w1.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/w1_spans.json", "w"), indent=1)
m.render("out/w1.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/w1_voice.wav", rt=1.4)
print("out/w1.wav")
