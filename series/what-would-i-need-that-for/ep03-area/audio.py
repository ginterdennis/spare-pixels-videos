"""Episode 3 score + sound design + narrator (ethan) -> v071.wav. Bars tile the length (loop)."""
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
for j, at in enumerate([0.12, 0.55]):
    E.scratch(m, at, 60 + j)
m.add(A["two"] - 0.1, pluck(mtof(72), 0.5, 0.6), gain=0.1)
m.add(A["one"] - 0.1, pluck(mtof(79), 0.5, 0.6), gain=0.1)
m.add(A["p254"] - 0.1, bell(mtof(84), 0.9, 0.4), gain=0.08, verb=0.3)
m.add(A["p226"] - 0.1, bell(mtof(76), 0.9, 0.4), gain=0.07, verb=0.3)
E.thud(m, A["p226"] + 0.5, 0.3)
m.add(A["corner"] - 0.3, whoosh(0.6, 2600, 4800, seed=74), gain=0.07)
m.add(A["p65"] - 0.1, whoosh(0.4, 600, 1600, seed=75), gain=0.08)
E.thud(m, A["p40"] - 0.1, 0.3)
E.scratch(m, A["itself"], 76, 0.07)
for j in range(3):
    m.add(A["lot"] - 0.2 + 0.08 * j, click(1200 + 200 * j, 0.02), gain=0.08)
E.verdict_sfx(m, A["use"] - 0.15, END)
cues = place([(T[k], R.TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
for s in narrate(m, cues):
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
m.render(os.path.join(HERE, "v071.wav"), rt=1.4)
print("v071.wav voice", voice.current())
