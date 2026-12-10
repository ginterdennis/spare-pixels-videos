"""Episode 2 score + sound design + narrator (ethan) -> v070.wav. Bars tile the length (loop)."""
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
m.add(A["t40"], whoosh(0.5, 2600, 4800, seed=70), gain=0.08)          # red pen crossing out 40 squares
m.add(A["second"], whoosh(0.6, 1800, 3600, seed=71), gain=0.06)       # pencil crossing out 12
m.add(A["p48"], bell(mtof(79), 0.8, 0.4), gain=0.08, verb=0.3)
E.thud(m, A["p52"] - 0.05, 0.3)
m.add(A["drops"], whoosh(0.7, 900, 200, seed=72), gain=0.12)
m.add(A["climbs"], riser(0.9, 300, 1200), gain=0.08)
E.thud(m, A["p750"] - 0.05, 0.3)
E.scratch(m, A["slice"], 73, 0.07)
E.verdict_sfx(m, A["use"] - 0.15, END)
cues = place([(T[k], R.TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
for s in narrate(m, cues):
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
m.render(os.path.join(HERE, "v070.wav"), rt=1.4)
print("v070.wav voice", voice.current())
