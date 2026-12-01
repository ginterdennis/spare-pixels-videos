"""054 sound: every bounce plays the next note of an original melody (A minor pentatonic), every broken ring a
bright two-note chime + a glass crack, a pad that tiles the length (loop), a heartbeat on the last ring, the escape
hit, and a riser into the frame-0 hit. No voice. -> v054.wav"""
import sys, os, json
sys.path.insert(0, "/home/claude/kit")
import numpy as np
from kit import *
from hook import hook_sfx

HERE = os.path.dirname(os.path.abspath(__file__))
PL = json.load(open(os.path.join(HERE, "plan.json")))
END = PL["END"]
EV = sorted(PL["events"], key=lambda e: e["t"])
NR = len(PL["RADII"])
BREAK = {e["ring"]: e["t"] for e in EV if e["kind"] == "break"}
T_ESC = BREAK[NR - 1]
T_LAST = BREAK[NR - 2]
m = Mix(END)

# ---------------------------------------------------------------- pad: Am F C G, bars tile the video exactly (loop)
NBAR = 8
BAR = END / NBAR
CH = [(57, 60, 64, 69), (53, 57, 60, 65), (48, 55, 60, 64), (55, 59, 62, 67)]
for k in range(NBAR):
    t = k * BAR
    ch = CH[k % 4]
    m.add(t, pad([mtof(n) for n in ch], BAR + 0.5, a=0.25, r=0.5, lp=1400, seed=k), gain=0.16)
    m.add(t, tri(mtof(ch[0] - 12), BAR * 0.9, rel=0.3), gain=0.08)
# pulse: soft kick on quarter notes from the first break until the last ring, hats from 7 s
BEAT = BAR / 4
for b in np.arange(0, END - 1e-6, BEAT):
    if BREAK[0] - 0.05 <= b < T_LAST:
        m.add(b, kick(0.3), gain=0.10)
for b in np.arange(0, END - 1e-6, BEAT / 2):
    if 7.0 <= b < T_LAST:
        m.add(b, hat(0.04), gain=0.035, pan=0.3)
# last ring: heartbeat + riser into the escape
hb = T_LAST + 0.3
while hb < T_ESC - 0.2:
    m.add(hb, kick(0.35), gain=0.22)
    m.add(hb + 0.17, kick(0.3), gain=0.14)
    hb += 0.72
m.add(T_ESC - 1.4, riser(1.4, 250, 2600), gain=0.16)

# ---------------------------------------------------------------- the melody: one note per bounce / break
MEL = [69, 72, 76, 72, 74, 76, 79, 76, 74, 72, 69, 67, 69, 72, 74, 76,
       79, 81, 79, 76, 74, 76, 79, 84, 81, 79, 76, 74, 76, 79, 81, 84]
for n, e in enumerate(EV):
    note = MEL[n % len(MEL)] + (12 if n >= 2 * len(MEL) else 0)
    pan = float(np.clip(np.cos(e["ang"]) * 0.6, -0.6, 0.6))
    if e["kind"] == "bounce":
        m.add(e["t"], pluck(mtof(note), 0.7, 0.75), gain=0.30, pan=pan, verb=0.25)
        m.add(e["t"], click(2400, 0.012), gain=0.05, pan=pan)
    else:
        big = e["ring"] == NR - 1
        m.add(e["t"], pluck(mtof(note), 0.9, 0.8), gain=0.30, pan=pan, verb=0.3)
        m.add(e["t"] + 0.03, bell(mtof(note + 12), 1.0, 0.35), gain=0.13, pan=pan, verb=0.4)
        m.add(e["t"], whoosh(0.22, 6000, 2500, seed=e["ring"]), gain=0.10 if not big else 0.0)
        m.add(e["t"], click(3200, 0.02), gain=0.12)

# ---------------------------------------------------------------- frame-0 hit (loop) and the escape
hook_sfx(m, gain=0.9)
m.add(T_ESC, sub_boom(1.4, 44), gain=0.6)
m.add(T_ESC, snare(), gain=0.25)
m.add(T_ESC, whoosh(0.9, 5000, 900, seed=77), gain=0.18)
for j, nn in enumerate([69, 73, 76, 81, 85, 88]):     # A major lift: it got out
    m.add(T_ESC + 0.05 + 0.06 * j, bell(mtof(nn), 1.6, 0.6), gain=0.10, verb=0.5)
m.add(END - 0.8, riser(0.8, 300, 2400), gain=0.2)

out = os.path.join(HERE, "v054.wav")
m.render(out, rt=1.4)
print(out, "events", len(EV))
