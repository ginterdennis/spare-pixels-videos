"""Sleep explainer: cute music bed + sound design + narrator (voice A+, tightened +10 % via vo.py) -> score.wav.
Event times mirror rm/src/Video.tsx (same timing.json)."""
import sys, os, json, math, re
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import vo  # noqa: F401  (patches voice.say before narrate/place use it)
from kit import Mix, pad, pluck, bell, tri, kick, hat, click, whoosh, riser, sub_boom, snare, mtof
from voice import narrate, place
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
TJ = json.load(open(os.path.join(HERE, "rm/src/timing.json")))
T, D, END = TJ["T"], TJ["D"], TJ["end"]
TEXT = dict(LINES)


def norm(w):
    return re.sub(r"^\.+|\.+$", "", re.sub(r"[^a-z0-9.]", "", w.lower()))


def wt(k, word, occ=0, end=False):
    ws = TJ["W"][k]
    hits = [w for w in ws if norm(w[0]) == norm(word)]
    if len(hits) <= occ:
        hits = [w for w in ws if norm(w[0]).startswith(norm(word))]
    return (hits[occ][2] if end else hits[occ][1]) if len(hits) > occ else T[k]


le = lambda k: T[k] + D[k]
S = dict(clock=T["nine"] - 0.2, guide=T["should"] - 0.3, fix=T["fix"] - 0.3, week=T["bad"] - 0.25, end=T["end"] - 0.25)

# nights (same as Video.tsx)
t_settle0 = T["settle"] + 0.1
cyc = (le("settle") + 0.5 - t_settle0) / 4
N1a = S["week"] + 0.6
N1b = max(wt("bad", "get") - 0.05, N1a + 1.0)
NIGHTS = [(N1a, N1b), (wt("crash", "evening"), le("crash") + 0.1), (wt("next", "later"), le("next") + 0.1)]
for i in range(4):
    NIGHTS.append((t_settle0 + i * cyc + 0.45 * cyc, t_settle0 + (i + 1) * cyc))

m = Mix(END)

# ------------------------------------------------------------------ music: C G Am F, 100 bpm, bars tile the length
BPM = 100
BEAT = 60 / BPM
BAR = 4 * BEAT
CH = [(48, 55, 60, 64, 67), (43, 55, 59, 62, 67), (45, 57, 60, 64, 69), (41, 53, 57, 60, 65)]
NIGHT_SPANS = [(S["guide"], S["fix"] + 0.6)]  # the guide scene sits in the night: softer, no drums


def nighty(t):
    return any(a <= t < b for a, b in NIGHT_SPANS)


nbar = int(math.ceil(END / BAR))
for k in range(nbar):
    t0 = k * BAR
    ch = CH[k % 4]
    soft = nighty(t0)
    m.add(t0, pad([mtof(n) for n in ch[1:4]], BAR + 0.6, a=0.25, r=0.6, lp=1400 if soft else 2000, seed=k), gain=0.16)
    m.add(t0, tri(mtof(ch[0] - 12), BAR * 0.95, rel=0.3), gain=0.09)
    # bouncy pluck arpeggio (eighths)
    arp = [ch[1], ch[2], ch[3], ch[4], ch[3], ch[2], ch[3], ch[4]]
    for j, n in enumerate(arp):
        tj = t0 + j * BEAT / 2
        if tj < END - 0.3:
            m.add(tj, pluck(mtof(n + 12), 0.35, 0.45 if soft else 0.6), gain=0.05 if soft else 0.07, pan=0.35 * math.sin(j), verb=0.25)
    if not soft:
        for b in range(4):
            tb = t0 + b * BEAT
            if tb < END - 0.3:
                m.add(tb, kick(0.25), gain=0.07 if b % 2 == 0 else 0.04)
                m.add(tb + BEAT / 2, hat(0.04), gain=0.025, pan=0.3)
    # glockenspiel motif every other bar
    if k % 2 == 1:
        mel = [ch[4] + 12, ch[3] + 12, ch[4] + 12, ch[2] + 24]
        for j, n in enumerate(mel):
            tj = t0 + 2 * BEAT + j * BEAT / 2
            if tj < END - 0.5:
                m.add(tj, bell(mtof(n), 0.7, 0.28), gain=0.022, pan=-0.3, verb=0.4)


def sparkle(t, base=84, n=4, gain=0.05, step=0.06):
    for j in range(n):
        m.add(t + j * step, bell(mtof(base + [0, 4, 7, 12, 16][j % 5]), 0.8, 0.3), gain=gain, pan=0.4 * math.sin(j * 2), verb=0.45)


def popsnd(t, f=79, g=0.08):
    m.add(t, pluck(mtof(f), 0.4, 0.8), gain=g, verb=0.2)
    m.add(t, click(2600, 0.012), gain=0.04)


def ring(t, dur=1.2, g=0.05):
    k = int(dur / 0.045)
    for j in range(k):
        m.add(t + j * 0.045, bell(mtof(96 if j % 2 else 93), 0.12, 0.06), gain=g * (1 - j / (k + 4)), pan=0.5 if j % 2 else -0.5)


# ------------------------------------------------------------------ hook
for j in range(3):                                  # the zzz
    m.add(0.15 + j * 0.28, pluck(mtof(72 - 3 * j), 0.5, 0.4), gain=0.05, verb=0.4)
m.add(0.95, riser(0.35, 400, 1800), gain=0.08)       # Mochi wakes up
sparkle(1.0, base=86, n=3, gain=0.05)
m.add(wt("hook", "doubles"), snare(), gain=0.07)
popsnd(wt("hook", "doubles"), 84, 0.1)
m.add(wt("hook", "doubles") + 0.05, tri(mtof(91), 0.18, rel=0.1), gain=0.05)

# ------------------------------------------------------------------ the 24-hour ring
m.add(S["clock"], whoosh(0.6, 3000, 400, seed=3), gain=0.13)
m.add(wt("nine", "9"), riser(0.7, 300, 1400), gain=0.07)
m.add(wt("nine", "15"), riser(0.8, 500, 2000), gain=0.07)
popsnd(wt("nine", "9") + 0.3, 76)
popsnd(wt("nine", "15") + 0.3, 79)
DAY = 6.0
for k in range(1, 6):                                # each sunrise of the spinning day (hand passes 7 AM)
    ts = S["clock"] + (k * 24 - 0.3) * DAY / 24
    if ts < S["guide"]:
        m.add(ts, bell(mtof(88), 0.6, 0.25), gain=0.025, verb=0.4)
t_r9 = wt("ratio9", "that")
t_r6 = wt("ratio6", "that")
popsnd(t_r9, 74)
for j in range(2):
    m.add(t_r9 + 0.3 + j * 0.14, bell(mtof(84 + 4 * j), 0.5, 0.2), gain=0.05, verb=0.3)
t6a, t6b = wt("six", "6"), wt("six", "which") + 0.15
m.add(t6a, whoosh(t6b - t6a + 0.3, 400, 2600, seed=5), gain=0.09)
for j in range(12):
    m.add(t6a + j * (t6b - t6a) / 12, click(1800 + 90 * j, 0.012), gain=0.045)
popsnd(t_r6, 76)
for j in range(3):
    m.add(t_r6 + 0.3 + j * 0.14, bell(mtof(84 + [0, 4, 7][j]), 0.5, 0.2), gain=0.05, verb=0.3)
tn = wt("doubled", "almost")
m.add(tn, snare(), gain=0.09)
m.add(tn, sub_boom(0.6, 48), gain=0.16)
sparkle(tn + 0.05, base=84, n=5, gain=0.05)

# ------------------------------------------------------------------ guidelines (night)
m.add(S["guide"], whoosh(0.8, 2600, 300, seed=7), gain=0.13)
popsnd(S["guide"] + 0.1, 72)
popsnd(S["guide"] + 0.35, 76)
m.add(wt("should", "least"), pluck(mtof(79), 0.5, 0.6), gain=0.08, verb=0.3)
popsnd(wt("should", "least"), 79)
sparkle(wt("sweet", "recommends"), base=86, n=5, gain=0.05)
popsnd(wt("sweet", "7"), 74)
popsnd(wt("sweet", "8"), 81)
m.add(T["under"] + 0.05, tri(mtof(67), 0.22, rel=0.1), gain=0.07)        # uh-oh
m.add(T["under"] + 0.27, tri(mtof(62), 0.35, rel=0.2), gain=0.07)
for w, f in (("heart", 72), ("diabetes", 69), ("depression", 65)):
    popsnd(wt("under", w) - 0.05, f, 0.07)

# ------------------------------------------------------------------ same wake-up time
t_ring = wt("fix", "same")
m.add(S["fix"], whoosh(0.7, 300, 2800, seed=9), gain=0.12)
m.add(t_ring - 0.4, riser(0.4, 500, 2400), gain=0.07)
ring(t_ring, 1.2, 0.06)
t_every = wt("fix", "every")
ring(t_every, 0.6, 0.035)
for i in range(7):
    tc = t_every + i * ((wt("fix", "even") - t_every) / 5) if i < 5 else wt("fix", "weekends") + (i - 5) * 0.18
    m.add(tc, pluck(mtof(72 + [0, 2, 4, 5, 7, 9, 12][i]), 0.4, 0.7), gain=0.07, verb=0.2)
m.add(T["anchor"], sub_boom(0.8, 44), gain=0.2)
m.add(T["anchor"], bell(mtof(79), 0.8, 0.3), gain=0.04, verb=0.4)

# ------------------------------------------------------------------ the week
m.add(S["week"], whoosh(0.7, 2800, 300, seed=11), gain=0.12)
for i, (a, b) in enumerate(NIGHTS):
    m.add(a - 0.35, whoosh(0.45, 600, 2400, seed=20 + i), gain=0.05)    # a day flies by
    m.add(a, pluck(mtof(67 if i else 64), 0.5, 0.4), gain=0.05, verb=0.4)  # lights out
    ring(b, 0.45 if i < 3 else 0.25, 0.035 if i < 3 else 0.02)         # 7 AM, every day
    if i < 3 or i == 6:
        popsnd(b + 0.02, [72, 79, 76, 0, 0, 0, 77][i], 0.06)
m.add(wt("crash", "pressure") - 0.1, riser(wt("crash", "evening") - wt("crash", "pressure") + 0.1, 200, 1600), gain=0.08)
sparkle(wt("settle", "settle") - 0.1, base=88, n=5, gain=0.05)

# ------------------------------------------------------------------ end
m.add(S["end"], whoosh(0.6, 300, 2400, seed=31), gain=0.11)
for j, n in enumerate([72, 76, 79, 84, 88]):
    m.add(S["end"] + 0.25 + j * 0.08, bell(mtof(n), 1.2, 0.45), gain=0.05, verb=0.5)
m.add(END - 1.2, pad([mtof(n) for n in (60, 64, 67, 72)], 1.3, a=0.1, r=0.9, lp=2400, seed=99), gain=0.12)

# ------------------------------------------------------------------ narrator (last: ducks everything above)
cues = place([(T[k], TEXT[k]) for k, _ in LINES], end=END, gap=0.02, max_late=0.08)
spans = narrate(m, cues, gap=0.02)
for s in spans:
    print(f"{s['t0']:6.2f}-{s['t1']:6.2f}  {s['text']}")
out = os.path.join(HERE, "score.wav")
m.render(out, rt=1.4)
print(out)
