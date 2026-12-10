"""Shared pieces for every episode of "What would I need that for?" (since ep02, 10 Dec 2026).

An episode folder holds lines.py (NARRATOR, LINES), words.py (copy), timing.py (anchors) and render.py/audio.py
that import this module. It gives:
  - timing: load_timing(HERE, LINES) -> T, DUR, END, wt(key, word)
  - the frame-0 homework page: homework_page(cv, t, cfg, hook_a, doodle)
  - stamps, counters and the CLI runner: run(frame, END, HERE, vid)
  - audio helpers: bed(m, END, T), hook/verdict sound
Since 10 Dec (user): every episode gives TWO real-world examples of its maths topic.
"""
import json, os, re, sys, subprocess
sys.path.insert(0, "/home/claude/kit")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skia
import notebook as N
from notebook import P, prog, pop, win, hand, hand_w, line, seg, ring, underline, highlight, stamp, INK, RED, PENCIL, PAPER

FPS = 30
GAP = 0.4
LOOP_PAUSE = 0.6


# ------------------------------------------------------------------ timing
def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def load_timing(here, LINES):
    W = {}
    p = os.path.join(here, "words.json")
    if os.path.isfile(p):
        W = json.load(open(p))
    text = {k: s for k, s in LINES}
    dur = {k: (W[k]["dur"] if k in W else 0.36 * len(s.split()) + 0.3) for k, s in LINES}
    T, t = {}, 0.0
    for k, _ in LINES:
        T[k] = round(t, 3)
        t += dur[k] + GAP
    last = LINES[-1][0]
    END = round(T[last] + dur[last] + LOOP_PAUSE, 2)

    def wt(key, word, end=False, occ=0):
        want = _norm(word)
        if key in W:
            hits = [w for w in W[key]["words"] if _norm(w[0]) == want]
            if len(hits) <= occ:
                hits = [w for w in W[key]["words"] if want and _norm(w[0]).startswith(want)]
            if len(hits) > occ:
                return T[key] + (hits[occ][2] if end else hits[occ][1])
        s = text[key].lower()
        i = -1
        for _ in range(occ + 1):
            i = s.find(word.lower(), i + 1)
        i = max(i, 0)
        return T[key] + dur[key] * (i + (len(word) if end else 0)) / len(s)

    return T, dur, END, wt, text, W.get("_voice", "?")


# ------------------------------------------------------------------ the homework page (frame 0 and verdict)
HOOK_Y1, HOOK_Y2 = 1010, 1150


def homework_page(cv, t, cfg, hook_a=1.0, doodle=None):
    """cfg: title, probs (list of str), checks (how many get a red check), hook1, hook2, hl (word in hook2 to ring)."""
    N.paper(cv)
    hand(cv, cfg["title"], 160, 420, 50, INK)
    underline(cv, 160, 160 + hand_w(cfg["title"], 50), 432, INK, 4, 1, 301)
    for i, s in enumerate(cfg["probs"]):
        y = 556 + 64 * i
        hand(cv, s, 170, y - 8, 48, INK, bold=False)
        if i < cfg.get("checks", 3):
            cx = 170 + hand_w(s, 48, False) + 30
            line(cv, [(cx, y - 30), (cx + 14, y - 14), (cx + 42, y - 52)], RED, 6, 1, 310 + i)
    if hook_a > 0:
        sz = cfg.get("size2", 124)
        hand(cv, cfg["hook1"], 540, HOOK_Y1, cfg.get("size1", 124), INK, hook_a, align="c")
        w = hand_w(cfg["hook2"], sz)
        ws = hand_w(cfg["hl"], sz)
        i = cfg["hook2"].find(cfg["hl"])
        x_sq = 540 - w / 2 + hand_w(cfg["hook2"][:i], sz)
        highlight(cv, x_sq - 8, HOOK_Y2 - sz * 0.74, ws + 16, sz * 0.87, hook_a)
        hand(cv, cfg["hook2"], 540, HOOK_Y2, sz, INK, hook_a, align="c")
        ring(cv, x_sq + ws / 2, HOOK_Y2 - sz * 0.32, ws / 2 + 30, sz * 0.66, RED, 8, hook_a, 320)
    if doodle:
        doodle(cv, t)


def verdict_stamp(cv, t, t0, lines, a=1.0):
    """Shrinks the type so the stamp (with its -6 deg tilt) stays inside the 840 px safe width."""
    size = min(84, 84 * 760 / (max(hand_w(l, 84) for l in lines) + 72))
    stamp(cv, lines, 540, 1080, pop(t, t0, 0.3), size=size, a=a)


def money(v):
    return "${:,.0f}".format(v)


def counter(cv, label, value, x=640, y=400, rgb=RED, a=1.0, size=88, bump=0.0, label2=None):
    """A labelled running number on the right (label in pencil, value in pen)."""
    if a <= 0:
        return
    hand(cv, label, x, y, 34, PENCIL, a)
    if label2:
        hand(cv, label2, x, y + 38, 34, PENCIL, a)
        y += 38
    sz = size * (1 + 0.08 * bump)
    hand(cv, value, x, y + sz + 2, sz, rgb, a)


# ------------------------------------------------------------------ CLI
def run(frame, END, here, vid, stills_ts):
    import kit
    NF = int(round(END * FPS))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if cmd == "stills":
        from PIL import Image
        ts = [float(x) for x in sys.argv[2:]] or stills_ts
        ims = [N.B.to_pil(frame(t)).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 7, 480 * ((len(ims) + 6) // 7)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 7) * 270, (i // 7) * 480))
        sheet.save(os.path.join(here, "stills.jpg"), quality=85)
        print("stills.jpg", [round(t, 2) for t in ts])
    elif cmd == "part":
        k, n = int(sys.argv[2]), int(sys.argv[3])
        f0, f1 = NF * k // n, NF * (k + 1) // n
        w = kit.Writer(os.path.join(here, f"part{k}.mp4"), crf=16)
        for f in range(f0, f1):
            w.write(N.B.to_rgb(frame(f / FPS)))
        w.close()
        print("part", k, f0, f1)
    elif cmd == "concat":
        n = int(sys.argv[2])
        lst = os.path.join(here, "parts.txt")
        open(lst, "w").write("".join(f"file 'part{k}.mp4'\n" for k in range(n)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(here, f"v{vid}.silent.mp4")], check=True)
        print(f"v{vid}.silent.mp4", NF, "frames")


# ------------------------------------------------------------------ audio
def bed(m, END, quiet=None):
    """Study-beat bed whose bars tile the video exactly (loop). quiet = list of (t0, t1) with no kick."""
    import numpy as np
    from kit import pad, tri, pluck, kick, hat, mtof
    NBAR = 4 * max(1, round(END / 10.0))
    BAR = END / NBAR
    BEAT = BAR / 4
    CH = [(48, 55, 59, 64), (45, 52, 55, 60), (41, 48, 52, 57), (43, 50, 52, 59)]
    for k in range(NBAR):
        t = k * BAR
        ch = CH[k % 4]
        m.add(t, pad([mtof(n) for n in ch[1:]], BAR + 0.4, a=0.25, r=0.5, lp=1400, seed=k), gain=0.16)
        m.add(t, tri(mtof(ch[0] - 12), BAR * 0.85, rel=0.3), gain=0.09)
        for j, n in enumerate((ch[1], ch[2], ch[3], ch[2])):
            m.add(t + j * BEAT, pluck(mtof(n + 12), 0.5, 0.35), gain=0.05, verb=0.25, pan=-0.2 + 0.13 * j)
    for b in np.arange(0, END - 1e-6, BEAT):
        if quiet and any(a < b < c for a, c in quiet):
            continue
        if int(round(b / BEAT)) % 2 == 0:
            m.add(b, kick(0.25), gain=0.08)
    for b in np.arange(BEAT / 2, END - 1e-6, BEAT):
        m.add(b, hat(0.035), gain=0.025, pan=0.3)


def scratch(m, t, seed=0, gain=0.05):
    from kit import whoosh
    m.add(t, whoosh(0.16, 3200, 5400, seed=seed), gain=gain)


def thud(m, t, gain=0.35):
    from kit import sub_boom, snare
    m.add(t, sub_boom(0.8, 48), gain=gain)
    m.add(t, snare(), gain=0.12)


def verdict_sfx(m, t, END):
    from kit import bell, mtof, riser
    thud(m, t, 0.45)
    for j, nn in enumerate([76, 79, 84]):
        m.add(t + 0.05 + 0.06 * j, bell(mtof(nn), 1.0, 0.45), gain=0.07, verb=0.4)
    m.add(END - 0.6, riser(0.6, 300, 2000), gain=0.12)
