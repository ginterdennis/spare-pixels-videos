"""Case 5 ("Water crates") score + sound design + narrator (voice A+, tightened +10%), synced to src/c5p1.json -> out/c5p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place

T = json.load(open("src/c5p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["car"], T["car"] + 0.6)])
hook_sfx(m, gain=0.8)


def clink(t, n=4, gain=0.06):
    """Glass bottles rattling in the crate."""
    for k in range(n):
        m.add(t + 0.035 * k, bell(mtof(96 + (k * 5) % 9), 0.18, 0.06), gain=gain, pan=0.3 * np.sin(k))


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: up the stairs with one crate; 80 STAIRS, 15 KG
steps(m, 0.0, T["sA"][1] - 0.2, up=True, gain=0.3, rate=0.3)
for k in range(int(T["sA"][1] / 0.6)):
    clink(0.1 + k * 0.6, n=3, gain=0.045)
m.add(T["reveal"], sub_boom(0.5, 52), gain=0.45)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)
pop(m, T["kg15"], 76)
m.add(T["kg15"], kick(0.25), gain=0.35)

# B: six trips a month (a pop per trip), the empties go down
thunk(m, T["sB"][0])
dur = T["sB"][1] - T["sB"][0] - 0.3
for k in range(6):
    pop(m, T["sB"][0] + 0.15 + dur * k / 6, 72 + k)
    clink(T["sB"][0] + 0.15 + dur * (k + 0.5) / 6, n=3, gain=0.05)
steps(m, T["sB"][0] + 0.1, T["sB"][1] - 0.1, gain=0.22, rate=0.12)

# C: a year of crates stacks up, the small car
thunk(m, T["sC"][0])
for k in range(24):
    m.add(T["sC"][0] + 0.25 + (T["car"] - T["sC"][0] - 0.3) * k / 24, click(1400 + 60 * k, 0.015), gain=0.08, pan=-0.5 + k / 24)
m.add(T["car"], sub_boom(0.8, 46), gain=0.45)
m.add(T["car"], snare(), gain=0.14)
m.add(T["car"] + 0.1, tri(mtof(52), 0.25), gain=0.2)
m.add(T["car"] + 0.3, tri(mtof(52), 0.25), gain=0.2)

# D: floor 3, she can't lift it
thunk(m, T["sD"][0])
m.add(T["sD"][0] + 0.5, whoosh(0.4, 300, 900, seed=6), gain=0.14)
clink(T["sD"][0] + 0.6, n=5, gain=0.07)
pop(m, T["sD"][0] + 0.9, 79)

# E: Saturday crate run up the whole house, the receipt
thunk(m, T["sE"][0])
steps(m, T["sE"][0] + 0.2, T["rcpt"] - 0.2, up=True, gain=0.24, rate=0.15)
for k in range(10):
    tk = T["sE"][0] + 0.2 + (T["rcpt"] - T["sE"][0] - 0.4) * (0.08 + 0.09 * k)
    m.add(tk, bell(mtof(84 + (k % 4) * 2), 0.5, 0.2), gain=0.06, pan=-0.5 + k / 10)
for k in range(3):
    pop(m, T["rcpt"] + (0.05, 0.25, 1.5)[k], 79 + k * 3)
ding_chord(m, T["rcpt"] + 1.55)

# F: the question, the card, loop back to the stairwell
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])
steps(m, T["cardOut"] + 0.1, T["end"], up=True, gain=0.22, rate=0.3)

cues = place([
    (0.0, "How one crate became 1,000 kilos."),
    (T["reveal"] + 0.05, "One crate of water weighs about 15 kilos, and Jonas lives 80 stairs up."),
    (T["sB"][0] + 0.1, "He needs six a month, and every empty one goes back down."),
    (T["sC"][0] + 0.1, "That's over 1,000 kilos a year, as heavy as a small car."),
    (T["sD"][0] + 0.1, "His neighbor on the third floor can't carry them at all."),
    (T["sE"][0] + 0.1, "Idea: one Saturday a week, Jonas runs the crates up for the whole house."),
    (T["rcpt"] + 0.05, "At two euros a crate, ten flats pay him 120 euros a month."),
    (T["ask"] + 0.05, "Is this a business? Yes or no?"),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c5p1_spans.json", "w"), indent=1)
m.render("out/c5p1.wav", rt=1.4)
print("out/c5p1.wav")
