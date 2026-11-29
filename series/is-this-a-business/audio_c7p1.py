"""Case 7 ("How one string of lights became 4 hours.") score + sound design + narrator (voice A+, tightened +10%), synced to src/c7p1.json -> out/c7p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from kit import snare
from hook import hook_sfx
from voice import narrate, place
import numpy as _np
rng_ = _np.random.default_rng(7)

T = json.load(open("src/c7p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["plug"], T["plug"] + 0.6)])
hook_sfx(m, gain=0.8)


def clink(t, n=4, gain=0.06):
    """Glass bottles rattling in the crate."""
    for k in range(n):
        m.add(t + 0.035 * k, bell(mtof(96 + (k * 5) % 9), 0.18, 0.06), gain=gain, pan=0.3 * np.sin(k))


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: the knot: tugging rustles, the stamp
for i in range(int(T["sA"][1] / 0.5)):
    m.add(0.2 + i * 0.5, click(rng_.uniform(1800, 3200), 0.01), gain=0.04, pan=rng_.uniform(-0.4, 0.4))
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)

# B: 40 minutes later, plug in: half lights up (a rising shimmer), the other half stays dark (error)
thunk(m, T["sB"][0])
m.add(T["plug"], click(900, 0.03), gain=0.2)
for i in range(8):
    m.add(T["plug"] + 0.05 + 0.04 * i, bell(mtof(84 + (i % 4) * 3), 0.6, 0.2), gain=0.05, verb=0.5, pan=-0.6 + 0.08 * i)
error(T["plug"] + 0.55)

# C: the ladder: steps up, bulbs light one by one; January: everything comes down
thunk(m, T["sC"][0])
steps(m, T["sC"][0] + 0.3, T["jan"] - 0.3, up=True, gain=0.22, rate=0.25)
for i in range(10):
    m.add(T["sC"][0] + 0.5 + (T["jan"] - T["sC"][0] - 0.8) * i / 10, bell(mtof(86 + (i % 3) * 2), 0.4, 0.15), gain=0.05, verb=0.4)
m.add(T["jan"] + 0.25, whoosh(0.8, 2400, 300, seed=11), gain=0.16)
for i in range(14):
    m.add(T["jan"] + 0.4 + 0.07 * i, click(rng_.uniform(2600, 4200), 0.006), gain=0.05, pan=rng_.uniform(-0.6, 0.6))
m.add(T["jan"] + 1.5, sub_boom(0.7, 46), gain=0.38)

# D: the block lights up building by building, the receipt
thunk(m, T["sD"][0])
for i in range(5):
    tk = T["sD"][0] + 0.3 + (T["rcpt"] - T["sD"][0] - 0.2) * (0.1 + 0.2 * i)
    for j in range(3):
        m.add(tk + 0.04 * j, bell(mtof(84 + (i % 3) * 2 + j * 4), 0.6, 0.2), gain=0.05, verb=0.5, pan=-0.6 + 0.3 * i)
for i, at in enumerate([T["pros"], T["charge"], T["pay"]]):
    pop(m, at, 79 + i * 3)
ding_chord(m, T["pay"] + 0.05)

# F: the question, the card, loop back to the knot
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])

import importlib.util
spec = importlib.util.spec_from_file_location("L7", "lines_c7.py"); L7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L7)
TX = dict(L7.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["sA"][0] + 2.45, TX["knot"]),
    (T["sB"][0] + 0.1, TX["dark"]),
    (T["sB"][1] + 0.1, TX["ladder"]),
    (T["jan"] + 0.05, TX["jan"]),
    (T["sD"][0] + 0.1, TX["idea"]),
    (T["rcpt"] + 0.05, TX["price"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c7p1_spans.json", "w"), indent=1)
m.render("out/c7p1.wav", rt=1.4)
print("out/c7p1.wav")
