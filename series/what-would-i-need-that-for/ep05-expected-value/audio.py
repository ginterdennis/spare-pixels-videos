"""Episode 5 score + sound design + narrator (ethan) -> v073.wav. Bars tile the length (loop)."""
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
# Powerball rows written in one by one, then the 32 cent total
t0, t1 = A["multiply"] - 0.1, A["p32"] - 0.35
step = max(0.2, (t1 - t0) / len(R.PRIZES))
for i in range(len(R.PRIZES)):
    E.scratch(m, t0 + step * i, 80 + i, gain=0.035)
E.thud(m, A["p32"] - 0.1, 0.28)
m.add(A["jackpot"] - 0.1, bell(mtof(84), 0.8, 0.4), gain=0.05, verb=0.4)
# the plan: the price counter climbs to $250, the bar splits
m.add(A["p25"] - 0.2, riser(max(0.6, A["p250"] - A["p25"] + 0.3), 300, 1500), gain=0.07)
E.thud(m, A["p250"] - 0.1, 0.3)
m.add(A["half"] - 0.1, whoosh(0.4, 700, 2200, seed=91), gain=0.08)
E.thud(m, A["p125"] - 0.1, 0.25)
m.add(T["never"], whoosh(0.5, 600, 2400, seed=92), gain=0.09)
# buy: the crack, then the disaster underline
m.add(A["breaks"], snare(), gain=0.1)
E.thud(m, A["disaster"] - 0.1, 0.3)
# skip: ten plans ticked off, +$100, -$40, $60 ahead
tk0, tk1 = A["ten"] - 0.2, A["p100"] - 0.1
st = max(0.08, (tk1 - tk0) / 10)
for i in range(10):
    m.add(tk0 + st * i, pluck(mtof(67 + i), 0.3, 0.6), gain=0.07)
E.thud(m, A["p100"] - 0.1, 0.25)
m.add(A["p40b"] - 0.1, snare(), gain=0.08)
for i, nn in enumerate([72, 76, 79]):
    m.add(A["p60"] - 0.1 + 0.07 * i, bell(mtof(nn), 0.8, 0.45), gain=0.06, verb=0.4)
# adult: three quick pops
for j, k in enumerate(("car", "rental", "deductible")):
    E.scratch(m, A[k] - 0.25, 95 + j, gain=0.05)
# close: yes / no, then the rule
m.add(A["can"] - 0.1, pluck(mtof(72), 0.4, 0.6), gain=0.08)
m.add(A["cant"] - 0.1, pluck(mtof(67), 0.4, 0.6), gain=0.08)
E.thud(m, A["cant"] + 0.6, 0.3)
m.add(END - 0.6, riser(0.6, 300, 2000), gain=0.12)
cues = place([(T[k], R.TEXT[k]) for k, _ in LINES], end=END, max_late=0.08)
for s in narrate(m, cues):
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
m.render(os.path.join(HERE, "v073.wav"), rt=1.4)
print("v073.wav voice", voice.current())
