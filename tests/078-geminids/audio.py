"""078 score + sound design + narrator (Fish "adrian", untouched takes) -> v078.wav.
A quiet night-sky bed (Am F C G: soft pad, music-box bells, a slow bass), the bars tile the whole length, so the loop
lands back on the frame-0 hit. Soft meteor whooshes, stamp thuds, a riser into frame 0."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (voice.use("adrian") before narrate/place)
import voice
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S2, S2B, S3, S4, S4B, S5, S6, S7, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)

# ---------------------------------------------------------------- bed: Am F C G, bars tile the video exactly
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(57, 60, 64, 69), (53, 57, 60, 65), (48, 55, 60, 64), (55, 59, 62, 67)]
BASS = [45, 41, 48, 43]
ARP = [0, 2, 1, 3, 2, 1, 3, 0]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.13 if t < A["stakes"] else 0.17
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.4, a=0.3, r=0.6, lp=1500, seed=k), gain=g * 0.6)
    m.add(t, tri(mtof(BASS[k % 4] - 12), BAR * 0.95, rel=0.3), gain=0.12)
    for j in range(8):                                     # music-box arpeggio, eighth notes
        nn = ch[ARP[(j + k) % 8]] + 12
        m.add(t + j * BEAT / 2, bell(mtof(nn), 0.7, 0.3), gain=0.028 if j % 2 else 0.04,
              pan=0.3 * math.sin(k + j), verb=0.35)
for b in np.arange(0, END - 1e-6, BEAT):
    if b >= A["stakes"] - 0.05:
        m.add(b, kick(0.3), gain=0.06 if int(round(b / BEAT)) % 2 == 0 else 0.0)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    m.add(b, hat(0.05), gain=0.014 if int(round(b / (BEAT / 2))) % 2 else 0.009, pan=0.3)

# ---------------------------------------------------------------- hook: hit at 0; streaks; the stakes beat
hook_sfx(m, reveal=A["stakes"], gain=0.8)
for k, tt in enumerate((0.0, 0.55, 1.05)):
    m.add(tt, whoosh(0.5, 2600, 700, seed=20 + k), gain=0.07, pan=-0.4 + 0.4 * k)
m.add(A["stakes"], snare(), gain=0.14)                    # PEAK NIGHT stamp
m.add(A["stakes"] + 0.02, sub_boom(0.4, 70), gain=0.18)
m.add(S2B, whoosh(0.45, 3000, 500, seed=4), gain=0.10)   # cut to Gemini
for j in range(10):                                       # the burst of streaks
    m.add(S2B + 0.2 + 0.38 * j, whoosh(0.35, 3200, 900, seed=30 + j), gain=0.05, pan=math.sin(j * 1.7) * 0.6)
m.add(A["geminids"], bell(mtof(81), 1.0, 0.4), gain=0.06, verb=0.4)
m.add(A["n120"], pluck(mtof(84), 0.6, 0.6), gain=0.08, verb=0.3)
for j in range(12):
    m.add(A["n120"] + 0.04 * j, click(2400 + 40 * j, 0.01), gain=0.03)
# the loop track; the Sun; the car; gravel
m.add(S3, whoosh(0.5, 2800, 400, seed=5), gain=0.12)
m.add(A["sun1"], bell(mtof(88), 1.2, 0.4), gain=0.05, verb=0.5)
m.add(A["car"], whoosh(1.2, 300, 900, seed=6), gain=0.08)
for j in range(14):
    m.add(A["gravel"] + 0.03 * j + 0.01 * (j % 3), click(1500 + 120 * (j % 5), 0.008), gain=0.04, pan=0.5)
m.add(A["curve1"], pluck(mtof(76), 0.6, 0.6), gain=0.07, verb=0.3)
# Earth's orbit, DECEMBER; the air, each grain burns
m.add(S4, whoosh(0.7, 500, 2500, seed=7), gain=0.10)
m.add(A["december"] + 0.02, snare(), gain=0.12)
m.add(A["december"] + 0.04, sub_boom(0.4, 60), gain=0.14)
m.add(S4B, whoosh(0.45, 3000, 600, seed=8), gain=0.10)
for j, dt in enumerate((0.05, 0.42, 0.75, 1.05, 1.35, 1.6, 1.9, 2.15, 2.4)):
    m.add(S4B + dt + 0.3, whoosh(0.4, 3500, 1200, seed=40 + j), gain=0.06, pan=math.sin(j) * 0.5)
    m.add(S4B + dt + 0.36, click(3000 - 80 * j, 0.012), gain=0.03)
# the specimen cards: COMET, then ROCK
m.add(S5, whoosh(0.5, 2800, 500, seed=9), gain=0.12)
m.add(A["icy"] - 0.2, bell(mtof(91), 1.0, 0.4), gain=0.05, verb=0.4)
m.add(A["this"], pluck(mtof(79), 0.5, 0.6), gain=0.07)
m.add(A["rock1"], sub_boom(0.6, 50), gain=0.22)
m.add(A["rock1"], snare(), gain=0.12)
# Phaethon's orbit: dives past Mercury; pieces break off
m.add(S6, whoosh(0.6, 400, 2600, seed=10), gain=0.10)
m.add(A["dives"] - 0.1, riser(1.4, 300, 1800), gain=0.08)
m.add(A["mercury"] + 0.05, snare(), gain=0.13)
m.add(A["mercury"] + 0.07, sub_boom(0.6, 55), gain=0.2)
m.add(A["broke"] - 0.05, noise_hit(0.25) if "noise_hit" in globals() else snare(), gain=0.08)
for j in range(16):
    m.add(A["pieces"] + 0.1 * j, click(2600 - 60 * j, 0.008), gain=0.025, pan=-0.6 + j / 13)
m.add(A["way"], bell(mtof(84), 1.0, 0.4), gain=0.06, verb=0.4)
# back to the sky; the hero streak; the crumb; into frame 0
m.add(S7, whoosh(0.5, 3000, 600, seed=11), gain=0.10)
m.add(A["streak"] - 0.1, whoosh(0.7, 3600, 800, seed=12), gain=0.12)
m.add(A["crumb"], pluck(mtof(81), 0.6, 0.6), gain=0.09, verb=0.3)
for j, nn in enumerate([69, 72, 76, 81]):
    m.add(A["crumb"] + 0.06 * j, bell(mtof(nn), 1.1, 0.4), gain=0.05, verb=0.4)
for j in range(10):
    m.add(T_BACK + 0.06 + 0.075 * j, click(2900 - 100 * j, 0.01), gain=0.04)
m.add(END - 0.6, riser(0.6, 300, 2200), gain=0.14)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, gap=0.02, max_late=0.08)
spans = narrate(m, cues, gap=0.02)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v078.wav")
m.render(out, rt=1.4)
print(out, "voice", voice.current())
