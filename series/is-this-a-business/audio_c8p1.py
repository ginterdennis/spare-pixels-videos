"""Case 8 ("How snow became $500 in fines.") score + sound design + narrator (voice A+, tightened +10%), synced to src/c8p1.json -> out/c8p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from kit import snare
from hook import hook_sfx
from voice import narrate, place
import numpy as _np
rng_ = _np.random.default_rng(8)

T = json.load(open("src/c8p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["slip"], T["slip"] + 0.6)])
hook_sfx(m, gain=0.8)


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


def ticket(t):
    m.add(t - 0.25, whoosh(0.25, 2600, 700, seed=int(t * 10)), gain=0.14)
    slap(m, t)
    m.add(t, sub_boom(0.5, 50), gain=0.32)
    error(t + 0.12)


# soft wind under the snow scenes (filtered noise swells)
for k in range(int(T["end"] / 2.0)):
    m.add(k * 2.0, whoosh(2.4, 200, 600, seed=30 + k), gain=0.05)

# A: the 4-hour rule: stamp, the clock ticks down, the door, Jonas leaves
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
tc = T["reveal"] + 0.3
while tc < T["sA"][1] - 0.3:
    m.add(tc, click(2400, 0.012), gain=0.07)
    tc += 0.25
m.add(T["leave"] - 0.4, click(700, 0.04), gain=0.18)
steps(m, T["leave"], T["sA"][1] - 0.1, up=False, gain=0.16, rate=0.3)

# B, C, D: the tickets; the slip
thunk(m, T["sB"][0])
ticket(T["slap1"])
thunk(m, T["sC"][0])
ticket(T["slap2"])
m.add(T["slip"] - 0.05, whoosh(0.35, 600, 2600, seed=5), gain=0.2)
m.add(T["slip"] + 0.3, kick(0.3), gain=0.4)
for j in range(3):
    m.add(T["slip"] + 0.45 + 0.12 * j, bell(mtof(91 + j * 3), 0.4, 0.15), gain=0.05, verb=0.4)
thunk(m, T["sD"][0])
ticket(T["slap3"])
m.add(T["note"], tri(mtof(45), 0.7, rel=0.3), gain=0.14)
m.add(T["note"] + 0.18, tri(mtof(44), 0.9, rel=0.4), gain=0.14)

# E: before sunrise, the shovel scrapes along the block, the receipt
thunk(m, T["sE"][0])
tc = T["sE"][0] + 0.4
while tc < T["ask"] - 0.3:
    m.add(tc, whoosh(0.22, 1800, 900, seed=int(tc * 7)), gain=0.07, pan=-0.5 + (tc - T["sE"][0]) / (T["ask"] - T["sE"][0]))
    tc += 0.45
for i, at in enumerate([T["pros"], T["charge"], T["pay"]]):
    pop(m, at, 79 + i * 3)
ding_chord(m, T["pay"] + 0.05)

# F: the question, the card, loop back to the street
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])

import importlib.util
spec = importlib.util.spec_from_file_location("L8", "lines_c8.py"); L8 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L8)
TX = dict(L8.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["k0"], TX["rule"]),
    (T["sB"][0] + 0.1, TX["t1"]),
    (T["sC"][0] + 0.1, TX["t2"]),
    (T["sD"][0] + 0.1, TX["t3"]),
    (T["sE"][0] + 0.1, TX["idea"]),
    (T["rcpt"] + 0.05, TX["price"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c8p1_spans.json", "w"), indent=1)
m.render("out/c8p1.wav", rt=1.4)
print("out/c8p1.wav")
