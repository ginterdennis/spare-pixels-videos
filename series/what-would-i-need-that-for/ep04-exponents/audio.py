"""Episode 4 score + sound design + narrator (ethan) -> v072.wav. Bars tile the length (loop)."""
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
for k in range(3):                                   # the first 3 months tick by
    m.add(A["every"] + 0.55 * k, click(1500, 0.02), gain=0.08)
m.add(A["so"] - 0.6, riser(max(0.8, A["p2000"] - A["so"] + 0.6), 300, 1600), gain=0.08)
E.thud(m, A["doubled"] - 0.1, 0.32)
m.add(A["flip"], whoosh(0.5, 600, 2400, seed=77), gain=0.1)
m.add(A["doubles"] - 0.2, riser(max(1.0, A["p65"] - A["doubles"] + 0.7), 250, 1800), gain=0.08)
for d in range(1, 7):
    m.add(A["doubles"] - 0.2 + d * 7.27 / 49 * max(1.0, A["p65"] - A["doubles"] + 0.5), pluck(mtof(67 + 2 * d), 0.4, 0.6), gain=0.08)
E.thud(m, A["p100k"] - 0.1, 0.35)
for i in range(1, 5):
    m.add(A["pile"] - 0.8 + 0.35 * i, pluck(mtof(72 + [0, 4, 7, 12][i - 1]), 0.4, 0.6), gain=0.1)
E.verdict_sfx(m, A["use"] - 0.15, END)
cues = place([(T[k], R.TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
for s in narrate(m, cues):
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
m.render(os.path.join(HERE, "v072.wav"), rt=1.4)
print("v072.wav voice", voice.current())
