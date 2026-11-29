"""Case 6 ("How one drip became 3,000 gallons.") score + sound design + narrator (voice A+, tightened +10%), synced to src/c6p1.json -> out/c6p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from kit import snare
from hook import hook_sfx
from voice import narrate, place

T = json.load(open("src/c6p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["weeks3"], T["weeks3"] + 0.6)])
hook_sfx(m, gain=0.8)


def clink(t, n=4, gain=0.06):
    """Glass bottles rattling in the crate."""
    for k in range(n):
        m.add(t + 0.035 * k, bell(mtof(96 + (k * 5) % 9), 0.18, 0.06), gain=gain, pan=0.3 * np.sin(k))


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: the kitchen at night, one drip a second (a drop "plip" on every drip, like the counter)
k = 0.0
while k < T["sB"][0]:
    m.add(k + 0.55, bell(mtof(91 + (int(k) % 3)), 0.25, 0.08), gain=0.06, verb=0.5)
    m.add(k + 0.55, click(2200, 0.01), gain=0.04)
    k += 1.0
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)

# B: the super's notes slap on, the drips counter races to 3 weeks
thunk(m, T["sB"][0])
for i in range(3):
    slap(m, T["sB"][0] + 0.25 + i * T["noteGap"])
m.add(T["sB"][0] + 0.3, riser(max(0.4, T["weeks3"] - T["sB"][0] - 0.3), 300, 2200), gain=0.12)
m.add(T["weeks3"], sub_boom(0.7, 46), gain=0.4)
error(T["weeks3"] + 0.15)

# C: a year of drips = 180 showers
thunk(m, T["sC"][0])
for i in range(30):
    m.add(T["sC"][0] + 0.5 + (T["s180"] - T["sC"][0] - 0.9) * i / 30, click(1400 + 50 * i, 0.012), gain=0.06, pan=-0.5 + i / 30)
m.add(T["gal"], sub_boom(0.8, 46), gain=0.42)
m.add(T["gal"], snare(), gain=0.12)

# D: the building, 7 of 10 apartments drip
thunk(m, T["sD"][0])
for i in range(7):
    pop(m, T["sD"][0] + 0.3 + i * 0.22, 72 + i)

# E: Saturday, Jonas fixes them one by one, the receipt
thunk(m, T["sE"][0])
steps(m, T["sE"][0] + 0.2, T["rcpt"] - 0.2, up=True, gain=0.24, rate=0.15)
for i in range(7):
    tk = T["sE"][0] + 0.3 + (T["rcpt"] - T["sE"][0] - 0.5) * (0.1 + 0.12 * i)
    m.add(tk, bell(mtof(84 + (i % 4) * 2), 0.5, 0.2), gain=0.06, pan=-0.5 + i / 7)
for i, at in enumerate([T["part"], T["charge"], T["pay"]]):
    pop(m, at, 79 + i * 3)
ding_chord(m, T["pay"] + 0.05)

# F: the question, the card, loop back to the kitchen
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])

import importlib.util
spec = importlib.util.spec_from_file_location("L6", "lines_c6.py"); L6 = importlib.util.module_from_spec(spec); spec.loader.exec_module(L6)
TX = dict(L6.LINES)
cues = place([
    (0.0, TX["hook"]),
    (T["sA"][0] + 2.45, TX["drip"]),
    (T["sB"][0] + 0.1, TX["super"]),
    (T["sC"][0] + 0.1, TX["year"]),
    (T["sD"][0] + 0.1, TX["house"]),
    (T["sE"][0] + 0.1, TX["idea"]),
    (T["rcpt"] + 0.05, TX["price"]),
    (T["ask"] + 0.05, TX["ask"]),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c6p1_spans.json", "w"), indent=1)
m.render("out/c6p1.wav", rt=1.4)
print("out/c6p1.wav")
