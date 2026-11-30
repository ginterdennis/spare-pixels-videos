"""Case 9 ("How one parking spot became $780.") score + sound design + narrator (voice A+, tightened +10%), synced to src/c9p1.json -> out/c9p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from kit import snare, pulse
from hook import hook_sfx
from voice import narrate, place
import numpy as _np
rng_ = _np.random.default_rng(9)

T = json.load(open("src/c9p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: the sweeper rumbles in (brush noise), a horn at the stamp
for k in range(int(T["sA"][1] / 0.3)):
    m.add(k * 0.3, whoosh(0.35, 300, 900, seed=40 + k), gain=0.05)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
m.add(T["reveal"] + 0.05, pulse(220, 0.25), gain=0.12)
m.add(T["reveal"] + 0.35, pulse(220, 0.45), gain=0.12)

# B: the ticket on the windshield
thunk(m, T["sB"][0])
m.add(T["slap1"] - 0.25, whoosh(0.25, 2600, 700, seed=11), gain=0.14)
slap(m, T["slap1"])
m.add(T["slap1"], sub_boom(0.5, 50), gain=0.32)
error(T["slap1"] + 0.12)

# C: circling the block: engine hum + turn ticks (indicator)
thunk(m, T["sC"][0])
tc = T["sC"][0] + 0.3
while tc < T["sC"][1] - 0.2:
    m.add(tc, click(1500, 0.02), gain=0.07)
    m.add(tc + 0.18, click(1100, 0.02), gain=0.06)
    tc += 0.5
m.add(T["sC"][0] + 0.2, tri(mtof(31), T["sC"][1] - T["sC"][0] - 0.3, rel=0.2), gain=0.08)

# D: a ticket for every month, faster and faster
thunk(m, T["sD"][0])
for j in range(12):
    at = T["yr0"] + (T["yr1"] - T["yr0"]) * (j + 0.4) / 12
    m.add(at, click(2600 - 60 * j, 0.02), gain=0.12)
    m.add(at, pluck(mtof(72 + (j % 4) * 2), 0.25, 0.6), gain=0.07)
m.add(T["yr1"], sub_boom(0.8, 46), gain=0.4)
error(T["yr1"] + 0.1)

# E: sweeping day, Jonas moves car after car (engine starts), the receipt
thunk(m, T["sE"][0])
for j in range(5):
    at = T["sE"][0] + 0.3 + (T["ask"] - T["sE"][0] - 0.4) * j / 5
    m.add(at, whoosh(0.4, 400, 1400, seed=60 + j), gain=0.09)
for i, at in enumerate([T["pros"], T["charge"], T["pay"]]):
    pop(m, at, 79 + i * 3)
ding_chord(m, T["pay"] + 0.05)

# F: the question, the card, loop back to the street
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])

import importlib.util
spec = importlib.util.spec_from_file_location("L9", "lines_c9.py"); L9 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L9)
TX = dict(L9.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["k0"], TX["sweep"]),
    (T["sB"][0] + 0.1, TX["t1"]),
    (T["sC"][0] + 0.1, TX["circle"]),
    (T["sD"][0] + 0.1, TX["year"]),
    (T["sE"][0] + 0.1, TX["idea"]),
    (T["rcpt"] + 0.05, TX["price"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c9p1_spans.json", "w"), indent=1)
m.render("out/c9p1.wav", rt=1.4)
print("out/c9p1.wav")
