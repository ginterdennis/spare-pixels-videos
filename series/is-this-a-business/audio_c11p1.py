"""Case 11 ("How 12 presents became 3 hours.") score + sound design + narrator (voice A+, tightened +10%),
synced to src/c11p1.json -> out/c11p1.wav.
Loop: the bed is stretched to exactly 10 bars (F C Dm Bb x 2.5), so the last bar is C and resolves into the F of
frame 0, where hook_sfx hits; a whoosh runs from the card into the seam."""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
import audio_lib
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place

T = json.load(open("src/c11p1.json"))
audio_lib.BT = T["end"] / 40.0          # 10 bars of 4 beats tile the whole video (~112 BPM)
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["tapeOut"], T["tapeOut"] + 0.6)])
hook_sfx(m, gain=0.8)
rng = np.random.default_rng(11)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def crinkle(t, d=0.35, seed=0, gain=0.09):
    """Wrapping paper: band-passed noise with sparse crackles."""
    x = signal.sosfilt(sos("bandpass", [2200, 7000]), noise(d, seed))
    r = np.random.default_rng(seed)
    env = np.zeros_like(x)
    n = len(x)
    for _ in range(int(d * 40)):
        i = r.integers(0, max(1, n - 400))
        env[i:i + 400] += np.exp(-np.arange(400) / 90.0) * r.uniform(0.4, 1.0)
    m.add(t, x * env, gain=gain, pan=float(r.uniform(-0.4, 0.4)))


def snip(t):
    m.add(t, click(3400, 0.02), gain=0.25, pan=0.3)
    m.add(t + 0.05, click(2600, 0.02), gain=0.2, pan=0.3)


def tape_pull(t, d=0.36, seed=0, gain=0.16):
    """The screech of tape coming off the roll."""
    tt_ = tt(d)
    x = signal.sosfilt(sos("bandpass", [900, 4200]), noise(d, 300 + seed)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * tt_)))
    env = np.minimum(1, tt_ / 0.03) * np.clip((d - tt_) / 0.05, 0, 1)
    m.add(t, x * env, gain=gain, pan=0.35)


# A: paper rustles while Jonas wraps; the clock ticks fast; the stamp
for k in range(8):
    crinkle(0.05 + k * 0.32, d=0.3, seed=10 + k, gain=0.07)
snip(0.9)
snip(1.75)
for k in range(int(T["reveal"] / 0.25)):
    m.add(0.12 + k * 0.25, click(2600 if k % 2 else 2200, 0.012), gain=0.07, pan=0.5)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)
pop(m, T["reveal"] + 0.3, 79)

# B: the tape screeches off the roll, then nothing
thunk(m, T["sB"][0])
PULL = 0.62
tp = T["sB"][0] + 0.05
j = 0
while tp < T["tapeOut"] - 0.2:
    tape_pull(tp, seed=j)
    j += 1
    tp += PULL
m.add(T["tapeOut"], click(900, 0.04), gain=0.25)
slap(m, T["tapeOut"])
error(T["tapeOut"] + 0.08)

# C: 11 PM, crumpled paper, the zoom onto the corner, 3 hours on the clock
thunk(m, T["sC"][0])
for k in range(4):
    crinkle(T["sC"][0] + 0.25 + k * 0.45, d=0.28, seed=40 + k, gain=0.06)
zoom_in(m, T["corner"] - 0.1, 0.45)
error(T["c180"] + 0.05)

# D: the building, every window lights up (rising pops)
thunk(m, T["sD"][0])
for k in range(9):
    at = T["wins0"] + (k / 9) * (T["wins1"] - T["wins0"])
    m.add(at, click(1500, 0.015), gain=0.18)
    pop(m, at + 0.01, 72 + 2 * k)

# E: the lobby, one present after another; the receipt; HIS PAY
thunk(m, T["sE"][0])
WRAP_P = 0.62
w0 = T["sE"][0] + 0.25
k = 0
while w0 + k * WRAP_P < T["rcpt"]:
    at = w0 + k * WRAP_P
    crinkle(at + 0.03, d=0.25, seed=60 + k, gain=0.06)
    pop(m, at + 0.55 * WRAP_P, 81 + (k % 3) * 2)
    k += 1
for i, at in enumerate([T["pros"], T["charge"], T["n120"]]):
    pop(m, at, 79 + i * 3)
m.add(T["pay"] - 0.35, riser(0.35, 600, 2400), gain=0.16)
ding_chord(m, T["pay"])

# the question, the card, loop back into frame 0
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"] - 0.05)

import importlib.util
spec = importlib.util.spec_from_file_location("L11", "lines_c11.py"); L11 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L11)
TX = dict(L11.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["k0"], TX["short"]),
    (T["sB"][0] + 0.06, TX["tape"]),
    (T["sC"][0] + 0.06, TX["night"]),
    (T["sD"][0] + 0.06, TX["block"]),
    (T["sE"][0] + 0.06, TX["idea"]),
    (T["rcpt"] + 0.05, TX["pay"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c11p1_spans.json", "w"), indent=1)
m.render("out/c11p1.wav", rt=1.4)
print("out/c11p1.wav")
