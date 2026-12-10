"""075 score + sound design + narrator (Fish "ethan", untouched takes) -> v075.wav.
A light weather-report bed (F Dm Gm C, plucks + walking bass + brushes); the bars tile the whole length, so the loop
lands back on the frame-0 hit. Rain under the street scene at both ends (it runs across the loop seam)."""
import sys, os, math
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from scipy import signal
import vo  # noqa: F401  (voice.use("ethan") before narrate/place)
import voice
from kit import *
from hook import hook_sfx
from voice import narrate, place
from timing import T, TEXT, A, END, S2, S3, S4, S5, S6, S7, T_BACK
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
m = Mix(END)

# ---------------------------------------------------------------- bed: F Dm Gm C, 16 bars tile the video exactly
NBAR = 4 * max(1, round(END / 9.6))
BAR = END / NBAR
BEAT = BAR / 4
CH = [(53, 57, 60, 64), (50, 57, 60, 65), (55, 58, 62, 65), (48, 55, 58, 64)]
BASS = [(41, 45, 48, 45), (38, 41, 45, 41), (43, 46, 50, 46), (36, 40, 43, 40)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    g = 0.15 if t < A["stakes"] else 0.19
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.4, a=0.25, r=0.5, lp=1700, seed=k), gain=g * 0.6)
    for b in range(4):                                     # walking bass
        m.add(t + b * BEAT, tri(mtof(BASS[k % 4][b] - 12), BEAT * 0.9, rel=0.08), gain=0.16)
    for j, b in enumerate((0.0, 1.5, 2.0, 3.0)):           # plucked comping
        nn = ch[(j + k) % 4] + 12
        m.add(t + b * BEAT, pluck(mtof(nn), 0.5, 0.55), gain=0.045, pan=0.25 * math.sin(k + j), verb=0.2)
for b in np.arange(0, END - 1e-6, BEAT):
    if b >= A["stakes"] - 0.05:
        m.add(b, kick(0.3), gain=0.08 if int(round(b / BEAT)) % 2 == 0 else 0.0)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    m.add(b, hat(0.05), gain=0.022 if int(round(b / (BEAT / 2))) % 2 else 0.014, pan=0.3)


# ---------------------------------------------------------------- rain (street scene: start and end, over the seam)
def rain_bed(d, seed):
    n = noise(d, seed)
    x = signal.sosfilt(sos("bandpass", [1800, 7500]), n) * 0.5 + signal.sosfilt(sos("lowpass", 500), noise(d, seed + 1)) * 0.25
    return x


r0 = rain_bed(S2 + 0.6, 40)
r0[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))
m.add(0.0, r0, gain=0.10)
t_r = A["snowplows"] - 0.2
r1 = rain_bed(END - t_r, 41)
r1[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
m.add(t_r, r1, gain=0.10)
for x in (0.0, t_r):                                       # the truck's idle rumble
    d = (S2 + 0.3) if x == 0.0 else END - t_r
    tt_ = np.arange(int(d * SR)) / SR
    rum = np.sin(2 * np.pi * 38 * tt_) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt_)) + 0.3 * np.sin(2 * np.pi * 76 * tt_)
    if x == 0.0:
        rum[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))
    else:
        rum[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    m.add(x, rum, gain=0.05)

# ---------------------------------------------------------------- hook: hit at 0; the counter races 214 -> 263
hook_sfx(m, reveal=A["stakes"], gain=0.8)
for j in range(16):
    tc = A["stakes"] * (j / 16) ** 0.62
    m.add(tc, click(1900 + 60 * j, 0.012), gain=0.05)
m.add(A["stakes"], snare(), gain=0.14)                    # the RECORD stamp
m.add(A["stakes"] + 0.02, sub_boom(0.4, 70), gain=0.18)
# scene 2: 140 winters fill in, the 2026 pin slides past the old record
for j in range(20):
    m.add(A["n140"] + 0.07 * j, click(2600 + 30 * j, 0.01), gain=0.03, pan=-0.5 + j / 20)
m.add(A["first"], pluck(mtof(81), 0.6, 0.6), gain=0.08, verb=0.3)
m.add(A["first"] + 0.2, riser(0.9, 300, 1400), gain=0.06)
m.add(A["never"] + 0.08, snare(), gain=0.16)              # NEVER THIS LATE stamp
m.add(A["never"] + 0.1, sub_boom(0.5, 60), gain=0.2)
# scene 3: the bathtub; the breath; the water piles up
m.add(S3, whoosh(0.45, 3000, 500, seed=4), gain=0.12)   # page turn
m.add(A["blow"], whoosh(1.6, 500, 1800, seed=5), gain=0.16)
m.add(A["piles"] - 0.1, whoosh(0.9, 200, 700, seed=6), gain=0.12)
m.add(A["far"], pluck(mtof(76), 0.6, 0.6), gain=0.08, verb=0.3)
# scene 4: the Pacific; trade winds; they weaken; the warm water sloshes east
m.add(S4, whoosh(0.5, 2800, 400, seed=7), gain=0.12)
m.add(A["trade"], whoosh(2.4, 400, 1500, seed=8), gain=0.13)
m.add(A["weakened"], whoosh(0.9, 1400, 250, seed=9), gain=0.10)
m.add(A["sloshed"] - 0.1, whoosh(1.4, 150, 600, seed=10), gain=0.22)
m.add(A["sloshed"] + 0.4, sub_boom(0.9, 40), gain=0.18)
m.add(A["america"], bell(mtof(84), 0.8, 0.35), gain=0.06, verb=0.4)
# scene 5: the map; the jet stream bends south; cold air stays in Canada
m.add(S5, whoosh(0.5, 400, 3000, seed=11), gain=0.12)
m.add(A["bent"], whoosh(1.0, 1800, 300, seed=12), gain=0.14)
m.add(A["south"] + 0.15, tri(mtof(41), 0.8, rel=0.4), gain=0.10)
m.add(A["cold"], bell(mtof(91), 1.0, 0.4), gain=0.05, verb=0.5)
m.add(A["canada"], pluck(mtof(79), 0.6, 0.6), gain=0.08, verb=0.3)
# scene 6: zoom out to the Pacific; the strip; the US to scale; +4 F
m.add(S6 + 0.1, whoosh(1.2, 3000, 500, seed=13), gain=0.12)
m.add(A["chicago"], pluck(mtof(84), 0.5, 0.6), gain=0.07)
m.add(A["strip"], riser(0.6, 300, 1200), gain=0.08)
m.add(A["strip"] + 0.5, pluck(mtof(77), 0.7, 0.6), gain=0.09, verb=0.3)
m.add(A["wider"] - 0.1, whoosh(1.0, 500, 2000, seed=14), gain=0.12)
m.add(A["states"], pluck(mtof(81), 0.6, 0.6), gain=0.08, verb=0.3)
m.add(A["four"] - 0.4, riser(0.4, 500, 2400), gain=0.12)
m.add(A["four"], sub_boom(1.0, 44), gain=0.32)
m.add(A["four"], snare(), gain=0.12)
for j, nn in enumerate([77, 81, 84, 89]):
    m.add(A["four"] + 0.05 * j, bell(mtof(nn), 1.1, 0.4), gain=0.07, verb=0.4)
# scene 7: EL NINO headline; back to the street; the counter rewinds; into frame 0
m.add(S7 + 0.05, snare(), gain=0.14)
m.add(S7 + 0.07, sub_boom(0.6, 55), gain=0.2)
m.add(A["snowplows"] - 0.15, whoosh(0.5, 3000, 600, seed=15), gain=0.12)
for j in range(10):
    m.add(T_BACK + 0.06 + 0.075 * j, click(2900 - 100 * j, 0.01), gain=0.04)
m.add(END - 0.6, riser(0.6, 300, 2200), gain=0.16)

# ---------------------------------------------------------------- narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, gap=0.02, max_late=0.08)
spans = narrate(m, cues, gap=0.02)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "v075.wav")
m.render(out, rt=1.4)
print(out, "voice", voice.current())
