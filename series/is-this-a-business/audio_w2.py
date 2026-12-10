""""Worth paying for?" episode 2 ("Worth $50 to plow your driveway?"): score + sound design + narrator (Fish "ethan"),
synced to src/w2.json -> out/w2.wav (+ out/w2_voice.wav, the narration alone, for verify_caps_w2.py).
Loop: the bed is stretched to exactly 14 bars (F C Dm Bb x 3.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; the shovel scrapes of scene A also run in the loop pre-roll. No ask line."""
import json
import numpy as np
import narrator; narrator.setup("lines_w2.py")   # Fish "ethan", untouched takes, Whisper re-check
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place
import caps_w2

T = json.load(open("src/w2.json"))
audio_lib.BT = T["end"] / 56.0          # 14 bars of 4 beats tile the whole video
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.40, quiet=[(T["reveal"], T["reveal"] + 0.7), (T["wpay"] - 0.1, T["wpay"] + 0.6)])
hook_sfx(m, gain=0.8)
P_SHOVEL = 0.92                          # src/Worth2.tsx: one scoop + throw


def scrape(t, d=0.34, seed=0, gain=0.16):
    """A snow shovel scraping the driveway: bandpassed noise with a gritty flutter."""
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [700, 3800]), noise(d, 400 + seed)) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 37 * x)))
    m.add(t, s * np.minimum(1, x / 0.03) * np.clip((d - x) / 0.08, 0, 1), gain=gain, pan=0.2)


def whump(t, seed=0, gain=0.14):
    """Thrown snow landing: a soft low thud."""
    d = 0.22
    x = tt(d)
    s = signal.sosfilt(sos("lowpass", 500), noise(d, 500 + seed)) * np.exp(-x / 0.06)
    m.add(t, s * 3, gain=gain, pan=0.35)


def shoveling(t0, t1, local0, rate=1.0, gain=0.16):
    """Scrapes while the blade is on the ground (sin < 0 half of the cycle), a whump after each throw.
    local0 = the scene's local time at t0 (the cycle is a function of the local time, like the picture)."""
    P = P_SHOVEL / rate
    k = int(np.floor(local0 / P)) - 1
    while True:
        s_on = k * P + P / 2                # blade goes down
        throw = (k + 1) * P + P / 4         # top of the next swing
        a = t0 + (s_on - local0)
        if a > t1:
            break
        if a + 0.3 > t0:
            scrape(max(t0, a + 0.05), d=min(0.34, P * 0.45), seed=k, gain=gain)
        b = t0 + (throw - local0) + 0.35
        if t0 <= b < t1:
            whump(b, seed=k, gain=gain * 0.8)
        k += 1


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


def engine(t0, t1, gain=0.22, seed=0):
    """A pickup's diesel idle/rev + the blade grinding over the driveway."""
    d = t1 - t0
    if d <= 0:
        return
    x = tt(d)
    rum = signal.sosfilt(sos("lowpass", 160), noise(d, 600 + seed)) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * x))
    grind = signal.sosfilt(sos("bandpass", [500, 2400]), noise(d, 700 + seed)) * 0.25
    env = np.minimum(1, x / 0.2) * np.clip((d - x) / 0.25, 0, 1)
    m.add(t0, (rum * 3.2 + grind) * env, gain=gain, pan=-0.1)


def wind(t0, t1, gain=0.12, seed=0):
    d = t1 - t0
    x = tt(d)
    s = signal.sosfilt(sos("bandpass", [250, 1400]), noise(d, 800 + seed)) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.7 * x) ** 2)
    m.add(t0, s * np.minimum(1, x / 0.3) * np.clip((d - x) / 0.3, 0, 1), gain=gain)


# A (frame 0): shoveling the driveway (local time = t)
shoveling(0.0, T["reveal"] - 0.05, 0.0)
# the stakes stamp + the cut at 1.4 s, then the time-lapse (a fast clock, fast scrapes)
m.add(T["reveal"] - 0.3, whoosh(0.32, 400, 2800, seed=3), gain=0.18)
stamp(T["reveal"], big=True)
ticks(m, T["reveal"] + 0.15, T["sB"][1] - 0.8, rate=0.09)
shoveling(T["reveal"] + 0.1, T["sB"][1] - 0.75, (T["reveal"] + 0.1) * 2.2, rate=2.2, gain=0.1)
zoom_in(m, T["sB"][1] - 0.7, 0.4)
m.add(T["sB"][1] - 0.4, bell(mtof(64), 0.5, 0.3), gain=0.08)            # a tired sigh-like low note

# C: the receipt prints; YOUR COST lands
thunk(m, T["sC"][0])
for k, at in enumerate([T["sC"][0] + 0.05, T["wso"] + 0.05, T["w30"], T["w30"] + 0.8, T["wcost"] - 0.2]):
    printer(at - 0.1, seed=k)
m.add(T["w30"] + 0.65, whoosh(0.25, 2000, 500, seed=9), gain=0.12)     # the photo flips on
zoom_in(m, T["zC"], 0.4)
till(T["w13"])

# D: the plow truck clears the driveway; SCALE
thunk(m, T["sD"][0])
engine(T["sD"][0], T["sD"][1] + 0.1)
m.add(T["sD"][0] + 0.25, whoosh(1.2, 300, 1200, seed=14), gain=0.12)  # the snow rolling off the blade
stamp(T["wscale"])
# D1: one night, 20 driveways (a quick click per pair), 15 MIN EACH
thunk(m, T["sD1"][0])
for i in range(10):
    at = T["sD1"][0] + 0.1 + (T["sD1"][1] - T["sD1"][0] - 0.35) * (i + 0.5) / 10
    m.add(at, click(2000 + 120 * i, 0.012), gain=0.16, pan=-0.6 + 0.12 * i)
m.add(T["wdrive"] - 0.05, click(1500, 0.03), gain=0.3)
m.add(T["wdrive"], bell(mtof(81), 0.8, 0.3), gain=0.1, verb=0.3)
# D2: their cost prints
thunk(m, T["sD2"][0])
for k, at in enumerate([T["wtheir"] - 0.05, T["wtheir"] + 0.35, T["wsame"] - 0.3]):
    printer(at - 0.1, seed=10 + k)
till(T["wsame"] - 0.1)

# E: the ruler: two bars rise, VALUE CREATED: ABOUT $0, the price drops in far above, the convenience bracket
thunk(m, T["sE"][0])
pop(m, T["sE"][0] + 0.1, 72)
pop(m, T["sE"][0] + 0.3, 74)
stamp(T["walmost"])
m.add(T["wprice"] - 0.3, whoosh(0.35, 3500, 500, seed=12), gain=0.2)
thunk(m, T["wprice"] + 0.1)
m.add(T["wconv"] - 0.1, riser(0.6, 300, 1500), gain=0.16)
m.add(T["wconv"] + 0.45, bell(mtof(84), 1.2, 0.5), gain=0.1, verb=0.4)

# F: your break-even hour; F2: PAY IF YOUR HOUR > $120
thunk(m, T["sF"][0])
printer(T["sF"][0] + 0.1, seed=20)
till(T["w120"])
thunk(m, T["sF2"][0])
stamp(T["wpay"] - 0.05, big=True)

# G: a big storm (wind, slow scrapes, the clock spins hours); G2: the plow takes it
thunk(m, T["sG"][0])
wind(T["sG"][0], T["sG2"][1], gain=0.13)
shoveling(T["sG"][0] + 0.05, T["sG"][1] - 0.05, T["sG"][0] + 0.05, rate=0.7, gain=0.12)
ticks(m, T["sG"][0] + 0.3, T["sG"][1] - 0.2, rate=0.07)
thunk(m, T["sG2"][0])
engine(T["sG2"][0], T["sG2"][0] + 1.6, gain=0.26, seed=3)
m.add(T["sG2"][0] + 0.2, whoosh(1.2, 250, 1000, seed=15), gain=0.14)
stamp(T["wplow"] - 0.1, big=True)
ding_chord(m, T["wplow"] - 0.05)

# the loop pre-roll: scene A's shoveling again (local time = t - end), a swoosh into frame 0
shoveling(T["cardOut"] + 0.02, T["end"] - 0.03, T["cardOut"] + 0.02 - T["end"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

TX = dict(caps_w2.load_lines())
cues = place(caps_w2.cues(T, TX), end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/w2_spans.json", "w"), indent=1)
m.render("out/w2.wav", rt=1.4)
# the narration alone (same cues, same takes) for the caption check
v = Mix(T["end"])
narrate(v, cues)
v.render("out/w2_voice.wav", rt=1.4)
print("out/w2.wav")
