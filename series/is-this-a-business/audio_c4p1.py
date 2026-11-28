"""Case 4 ("The Christmas tree") score + sound design + narrator (voice A+, tightened +10%), synced to src/c4p1.json -> out/c4p1.wav"""
import json
import vo_tight  # noqa: F401  (patches voice.say: inner pauses cut, 10% faster, Whisper re-check)
from audio_lib import *
from hook import hook_sfx
from voice import narrate, place

T = json.load(open("src/c4p1.json"))
m = Mix(T["end"])
bed(m, 0, T["end"], gain=0.42, quiet=[(T["reveal"], T["reveal"] + 0.8), (T["twist"], T["twist"] + 0.6), (T["feb"], T["feb"] + 0.6)])
hook_sfx(m, gain=0.8)


def rustle(t, d=0.5, gain=0.12, seed=3):
    """Fir branches scraping: filtered noise bursts."""
    rng = np.random.default_rng(seed)
    for k in range(int(d / 0.09)):
        m.add(t + k * 0.09 + 0.02 * rng.random(), noise(0.07, seed=seed + k) * np.linspace(1, 0, int(0.07 * SR)), gain=gain, pan=rng.uniform(-0.4, 0.4))


def sprinkle(t, n=14, spread=0.6, gain=0.05):
    """Needles falling: tiny high ticks."""
    for k in range(n):
        m.add(t + spread * k / n, click(4200 + 300 * (k % 5), 0.006), gain=gain, pan=0.6 * np.sin(k))


def error(t):
    m.add(t, tri(mtof(55), 0.16), gain=0.3)
    m.add(t + 0.17, tri(mtof(49), 0.36), gain=0.3)


# A: hauling the tree up, it jams at the top
steps(m, 0.0, T["reveal"] - 0.15, up=True, gain=0.3, rate=0.2)
rustle(0.1, 2.4, gain=0.06)
sprinkle(0.3, n=20, spread=2.2, gain=0.035)
m.add(T["reveal"] - 0.1, sub_boom(0.5, 55), gain=0.5)
m.add(T["reveal"] - 0.1, kick(0.25), gain=0.4)
rustle(T["reveal"] - 0.1, 0.4, gain=0.16, seed=9)
slap(m, T["reveal"])
error(T["reveal"] + 0.1)
sprinkle(T["reveal"], n=16, spread=0.5, gain=0.06)

# B: the landing, 4B bonks into the tree, the twist and the needle burst
thunk(m, T["sB"][0])
m.add(T["bonk"], kick(0.2), gain=0.45)
m.add(T["bonk"] + 0.02, click(900, 0.03), gain=0.3)
pop(m, T["bonk"] + 0.1, 79)
m.add(T["twist"] - 0.05, whoosh(0.5, 400, 1800, seed=4), gain=0.22)
rustle(T["twist"], 0.5, gain=0.2, seed=5)
sprinkle(T["twist"] + 0.1, n=30, spread=0.9, gain=0.07)
slap(m, T["twist"] + 0.15)

# C: three weeks later, all the way down; needles on every flight
thunk(m, T["sC"][0])
steps(m, T["sC"][0] + 0.2, T["sC"][1] - 0.15, gain=0.28, rate=0.17)
sprinkle(T["sC"][0] + 0.3, n=36, spread=T["sC"][1] - T["sC"][0] - 0.6, gain=0.04)
pop(m, T["sC"][1] - 0.25, 84)

# D: the yard, pickup day was yesterday, February
thunk(m, T["sD"][0])
m.add(T["yest"], sub_boom(0.4, 50), gain=0.3)
slap(m, T["yest"])
error(T["yest"] + 0.1)
m.add(T["feb"], whoosh(0.5, 2400, 500, seed=6), gain=0.16)
m.add(T["feb"] + 0.2, tri(mtof(52), 0.6), gain=0.18)

# E: the tree taxi, the receipt
thunk(m, T["sE"][0])
steps(m, T["sE"][0] + 0.1, T["sE"][0] + 1.3, gain=0.26, rate=0.16)
m.add(T["sE"][0] + 1.6, whoosh(0.6, 600, 2400, seed=8), gain=0.14)
m.add(T["sE"][0] + 1.9, bell(mtof(84), 0.9, 0.35), gain=0.1, verb=0.35)
for k in range(3):
    pop(m, T["rcpt"] + (0.05, 0.25, 1.0)[k], 79 + k * 3)
ding_chord(m, T["rcpt"] + 1.05)

# F: the question, the card, loop back to the stairwell
pop(m, T["ask"], 84)
card(m, T["card"])
zoom_in(m, T["cardOut"] + 0.05, T["end"] - T["cardOut"])
steps(m, T["cardOut"] + 0.1, T["end"], up=True, gain=0.22, rate=0.2)

cues = place([
    (0.0, "How one tree became 20,000 needles."),
    (T["reveal"] + 0.05, "On the top floor, it got stuck."),
    (T["sB"][0] + 0.1, "His neighbor couldn't open her door, so he twisted the tree, and the needles flew."),
    (T["sC"][0] + 0.1, "Three weeks later, it had to go back down all four floors."),
    (T["sD"][0] + 0.1, "The city's pickup day was yesterday, so it lay in the yard until February."),
    (T["sE"][0] + 0.1, "Idea: a tree taxi carries it up in a bag, and down again in January."),
    (T["ask"] + 0.05, "Is this a business? Yes or no?"),
], end=T["end"], max_late=0.4)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
json.dump(spans, open("out/c4p1_spans.json", "w"), indent=1)
m.render("out/c4p1.wav", rt=1.4)
print("out/c4p1.wav")
