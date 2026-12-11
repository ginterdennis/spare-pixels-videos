"""Episode 6 score + sound design + narrator (ethan) -> v080.wav. Bars tile the length (loop)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/claude/kit")
import voice
from lines import LINES, NARRATOR
voice.use(NARRATOR)
from kit import *  # noqa
from hook import hook_sfx
from voice import narrate, place
import epkit as E
import render as R
T, A, END = R.T, R.A, R.END
m = Mix(END)
E.bed(m, END)
hook_sfx(m, reveal=A["stamp"], gain=0.7)
# frame 0: the plug slides in and clicks home at 1.8 s
E.scratch(m, 0.12, 60)
m.add(1.78, snare(), gain=0.06)
# example 1: amps climb to 12.5, the hair dryer pushes them to 27.5, the breaker clicks off
E.scratch(m, A["h_watts"] - 0.2, 61)
m.add(A["h_12"] - 0.6, riser(0.7, 300, 1200), gain=0.06)
E.thud(m, A["h_12"], 0.25)
m.add(A["d_dryer"], whoosh(0.8, 900, 2600, seed=71), gain=0.06)
m.add(A["d_27"] - 0.9, riser(1.0, 300, 1800), gain=0.08)
E.thud(m, A["d_27"], 0.32)
m.add(A["t_trips"] - 0.02, snare(), gain=0.16)
E.thud(m, A["t_trips"], 0.3)
m.add(A["t_wires"] - 0.4, bell(mtof(84), 0.8, 0.4), gain=0.05, verb=0.4)
# example 2: the clock ticks through the night, the cost counter lands on $2.18, then $65 a month
t0, t1 = A["c_8"] - 0.1, A["c_kwh"] + 0.2
n = 8
for i in range(n):
    m.add(t0 + (t1 - t0) * i / n, pluck(mtof(72 + (i % 2) * 5), 0.15, 0.7), gain=0.05)
E.thud(m, A["c_12"] - 0.05, 0.25)
m.add(A["p_2"] - 0.1, bell(mtof(79), 0.6, 0.45), gain=0.06, verb=0.3)
E.thud(m, A["p_65"] - 0.1, 0.3)
# the decision: saves (bright), just adds (low)
for i, nn in enumerate([72, 76, 79]):
    m.add(T["save"] - 0.1 + 0.07 * i, bell(mtof(nn), 0.8, 0.45), gain=0.05, verb=0.4)
m.add(A["s_down"] - 0.2, whoosh(0.4, 2200, 700, seed=93), gain=0.06)
m.add(T["waste"] - 0.1, pluck(mtof(55), 0.5, 0.6), gain=0.08)
E.thud(m, A["w_65"] - 0.2, 0.3)
# adult: the bill rows tick in, the ring on TO: YOU
for i in range(4):
    E.scratch(m, A["a_every"] - 0.3 + 0.18 * i, 95 + i, gain=0.04)
m.add(A["a_name"], pluck(mtof(67), 0.4, 0.6), gain=0.07)
# close: CHECK THE WATTS, then the riser into frame 0
E.thud(m, A["k_check"] - 0.1, 0.28)
m.add(A["k_watts"], pluck(mtof(72), 0.4, 0.6), gain=0.07)
m.add(END - 0.6, riser(0.6, 300, 2000), gain=0.12)
cues = place([(T[k], R.TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
for s in narrate(m, cues):
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
m.render(os.path.join(HERE, "v080.wav"), rt=1.4)
print("v080.wav voice", voice.current())
