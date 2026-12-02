"""Case 10 ("How trash day became 30 bags.") score + sound design + narrator (voice A+, tightened +10%), synced to src/c10p1.json -> out/c10p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from kit import snare, pulse
from hook import hook_sfx
from voice import narrate, place

T = json.load(open("src/c10p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: the truck rumbles away (engine noise), a horn-like sting at the stamp
for k in range(int(T["sA"][1] / 0.3)):
    m.add(k * 0.3, whoosh(0.35, 120, 420, seed=20 + k), gain=0.06 * max(0.2, 1 - k * 0.3 / T["reveal"]))
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)

# B: bags drop onto the pile, faster and faster
thunk(m, T["sB"][0])
for j in range(28):
    at = T["pile0"] + (j / 28) * (T["pile1"] - T["pile0"])
    m.add(at, whoosh(0.12, 900, 300, seed=100 + j), gain=0.05)
    m.add(at + 0.05, tri(mtof(36 + (j % 3)), 0.12, rel=0.08), gain=0.09)
m.add(T["pile1"], sub_boom(0.6, 48), gain=0.35)

# C: night, raccoons rustle; the notes slap on
thunk(m, T["sC"][0])
import numpy as _np
rng = _np.random.default_rng(10)
tc = T["sC"][0] + 0.2
while tc < T["notes"] - 0.1:
    m.add(tc, click(rng.uniform(1800, 3200), 0.015), gain=0.06, pan=rng.uniform(-0.6, 0.6))
    tc += rng.uniform(0.06, 0.16)
for k in range(3):
    m.add(T["sC"][0] + 0.3 + k * 0.5, whoosh(0.3, 2200, 800, seed=200 + k), gain=0.06)
slap(m, T["notes"])
slap(m, T["notes"] + 0.22)
error(T["notes"] + 0.3)

# D: trash day done right: bins roll, check pops, the truck pulls up; the receipt
thunk(m, T["sD"][0])
for j in range(5):
    at = T["sD"][0] + 0.2 + (T["rcpt"] - T["sD"][0] - 0.1) * (j + 0.6) / 5
    m.add(at - 0.25, whoosh(0.3, 300, 700, seed=60 + j), gain=0.07)
    pop(m, at, 76 + 2 * j)
for i, at in enumerate([T["pros"], T["charge"], T["pay"]]):
    pop(m, at, 79 + i * 3)
ding_chord(m, T["pay"] + 0.05)

# E: the question, the card, loop back to the street
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])

import importlib.util
spec = importlib.util.spec_from_file_location("L10", "lines_c10.py"); L10 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L10)
TX = dict(L10.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["k0"], TX["miss"]),
    (T["sB"][0] + 0.08, TX["pile"]),
    (T["sC"][0] + 0.08, TX["racc"]),
    (T["sD"][0] + 0.08, TX["idea"]),
    (T["rcpt"] + 0.05, TX["pay"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c10p1_spans.json", "w"), indent=1)
m.render("out/c10p1.wav", rt=1.4)
print("out/c10p1.wav")
