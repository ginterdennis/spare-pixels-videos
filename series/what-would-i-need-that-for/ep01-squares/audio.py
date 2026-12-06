"""Episode 1 score + sound design + narrator -> v068.wav. A light study-beat bed (Cmaj7 Am7 Fmaj7 G6) whose bars tile
the whole length, so the loop lands back on the frame-0 hit; pencil scratches, the stamp, the car, two brake squeals."""
import sys, os
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import voice
from lines import LINES, NARRATOR

voice.use(NARRATOR)
from kit import *  # noqa: E402,F401
from hook import hook_sfx  # noqa: E402
from voice import narrate, place  # noqa: E402
from timing import T, TEXT, A, END  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)


def squeal(d, f0=2300, f1=1700, seed=0):
    """Tyre/brake squeal: a gliding, wobbling tone with a little noise."""
    n = int(d * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    wob = 1 + 0.012 * np.sin(2 * np.pi * 23 * t)
    x = np.sin(ph * wob) + 0.3 * np.sin(2 * ph)
    x += 0.25 * np.random.default_rng(seed).standard_normal(n)
    env = np.minimum(1, t / 0.05) * np.clip((d - t) / 0.25, 0, 1)
    return x * env * 0.5


# ---------------------------------------------------------------- bed: bars tile the video exactly (loop)
NBAR = 4 * max(1, round(END / 10.0))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(48, 55, 59, 64), (45, 52, 55, 60), (41, 48, 52, 57), (43, 50, 52, 59)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    m.add(t, pad([mtof(n) for n in ch[1:]], BAR + 0.4, a=0.25, r=0.5, lp=1400, seed=k), gain=0.16)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.85, rel=0.3), gain=0.09)
    for j, n in enumerate((ch[1], ch[2], ch[3], ch[2])):        # a soft plucked arpeggio
        m.add(t + j * BEAT, pluck(mtof(n + 12), 0.5, 0.35), gain=0.05, verb=0.25, pan=-0.2 + 0.13 * j)
for b in np.arange(0, END - 1e-6, BEAT):
    if not (T["why"] - 0.1 < b < A["speed"] + 0.3):
        m.add(b, kick(0.25), gain=0.08 if int(round(b / BEAT)) % 2 == 0 else 0.0)
for b in np.arange(BEAT / 2, END - 1e-6, BEAT):
    m.add(b, hat(0.035), gain=0.025, pan=0.3)

# ---------------------------------------------------------------- hook + stakes
hook_sfx(m, reveal=A["stamp"], gain=0.7)
for j, at in enumerate([0.12, 0.55, A["squares"] + 0.1]):          # pencil scratches
    m.add(at, whoosh(0.16, 3200, 5400, seed=60 + j), gain=0.05)
m.add(T["stakes"], whoosh(max(0.6, T["thirty"] - T["stakes"]), 200, 700, seed=61), gain=0.10)   # cruising
m.add(T["stakes"] + 0.25, click(900, 0.03), gain=0.10)                                         # the ball bounces
m.add(T["stakes"] + 0.65, click(820, 0.03), gain=0.07)

# ---------------------------------------------------------------- 30 mph and 60 mph
m.add(A["brake30"] - 0.15, squeal(max(0.6, A["45"] + 0.25 - A["brake30"] + 0.15), seed=1), gain=0.06, pan=-0.2)
m.add(A["45"], bell(mtof(79), 0.8, 0.4), gain=0.08, verb=0.3)
m.add(A["double"] - 0.15, whoosh(0.5, 300, 2500, seed=62), gain=0.12)
m.add(A["60"], squeal(max(1.0, A["180"] + 0.3 - A["60"]), 2500, 1600, seed=2), gain=0.06, pan=-0.2)
m.add(A["90"] - 0.25, whoosh(0.16, 3200, 5400, seed=63), gain=0.05)                         # pencil: the guess
m.add(max(A["but"], A["60"] + 0.5), whoosh(0.2, 2600, 4800, seed=64), gain=0.07)          # red pen: X
m.add(A["180"], sub_boom(0.8, 48), gain=0.35)
m.add(A["180"], snare(), gain=0.10)

# ---------------------------------------------------------------- why: four bands, the squares
for i in range(4):
    m.add(A["four"] - 0.2 + 0.18 * i, pluck(mtof(72 + [0, 4, 7, 12][i]), 0.5, 0.6), gain=0.12, verb=0.3)
m.add(A["square"] + 0.1, bell(mtof(84), 1.0, 0.5), gain=0.08, verb=0.4)

# ---------------------------------------------------------------- energy: the wheel, the brake, the heat
m.add(T["energy"], whoosh(1.2, 900, 300, seed=65), gain=0.08)
for j in range(4):
    m.add(A["fourE"] + 0.12 * j, click(1400 + 200 * j, 0.02), gain=0.08)
m.add(A["burn"] - 0.5, squeal(1.3, 2000, 1500, seed=3), gain=0.05)
m.add(A["burn"] - 0.3, whoosh(1.0, 400, 1800, seed=66), gain=0.08)

# ---------------------------------------------------------------- roads + verdict
m.add(A["engineers"] - 0.1, whoosh(0.3, 3000, 5200, seed=67), gain=0.05)
m.add(A["sq2"] - 0.2, whoosh(0.2, 2600, 4800, seed=68), gain=0.06)
m.add(A["see"] - 0.4, riser(0.5, 400, 1400), gain=0.06)
m.add(A["use"] - 0.15, sub_boom(0.9, 46), gain=0.45)
m.add(A["use"] - 0.15, snare(), gain=0.16)
for j, nn in enumerate([76, 79, 84]):
    m.add(A["use"] - 0.1 + 0.06 * j, bell(mtof(nn), 1.0, 0.45), gain=0.07, verb=0.4)
m.add(END - 0.6, riser(0.6, 300, 2000), gain=0.12)          # into the frame-0 hit

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
spans = narrate(m, cues)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v068.wav")
m.render(out, rt=1.4)
print(out, "voice", voice.current())
