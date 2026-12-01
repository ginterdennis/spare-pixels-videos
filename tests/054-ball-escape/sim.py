"""054 "Will the ball escape?" physics plan (deterministic).

A ball bounces (gravity, elastic walls, +2 % speed per bounce, capped) inside 20 nested rotating rings, each with one
gap. When the ball reaches the gap of the innermost intact ring, that ring shatters and the ball is inside the next
one. Each ring's rotation speed is a whole number of turns over the video length (so the rebuilt rings at the end
match frame 0 exactly), and its phase is chosen so that the gap meets the ball on the first wall hit after that
ring's target break time, while no earlier hit on that ring lands in the gap.

    python3 sim.py   -> plan.json (ball path per frame, ring phases, events)
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
END = 18.4
CX, CY = 540.0, 1075.0
NR = 20
R_IN, R_OUT = 140.0, 420.0
RADII = [R_IN + (R_OUT - R_IN) * i / (NR - 1) for i in range(NR)]
RING_W = 9.0
BALL_R = 15.0
G = 1000.0
BOOST = 1.02
VMAX = 1650.0
GAP = math.radians(46)            # gap width (angle) of every ring
# target break times (s): the first at ~1.9 s (the stakes beat), then faster and faster, the last ring holds out
TARGET = [1.75, 2.9, 3.85, 4.65, 5.35, 5.95, 6.5, 7.0, 7.45, 7.85, 8.25, 8.65, 9.05, 9.45, 9.9, 10.35, 10.85, 11.4,
          12.0, 15.6]
DT = 1.0 / 2400


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def step_until_hit(p, v, R, t, t_max):
    """Integrate from t until the ball touches the inner wall of radius R (or t_max). Returns (t, p, v, hit)."""
    reff = R - RING_W / 2 - BALL_R
    while t < t_max:
        v2 = v + np.array([0.0, G]) * DT
        p2 = p + v2 * DT
        if np.hypot(*(p2 - [CX, CY])) >= reff:
            # bisect the hit inside this step
            lo, hi = 0.0, DT
            for _ in range(30):
                mid = (lo + hi) / 2
                vm = v + np.array([0.0, G]) * mid
                pm = p + vm * mid
                if np.hypot(*(pm - [CX, CY])) >= reff:
                    hi = mid
                else:
                    lo = mid
            v = v + np.array([0.0, G]) * lo
            p = p + v * lo
            return t + lo, p, v, True
        p, v, t = p2, v2, t + DT
    return t, p, v, False


def reflect(p, v):
    n = (p - [CX, CY]) / np.hypot(*(p - [CX, CY]))
    vn = np.dot(v, n)
    if vn > 0:
        v = v - 2 * vn * n
    sp = min(VMAX, np.hypot(*v) * BOOST)
    return v / np.hypot(*v) * sp


def collisions(p, v, R, t0, t1):
    """All wall hits on a solid ring R between t0 and t1 (with reflection), plus states."""
    out = []
    t = t0
    while t < t1:
        t, p, v, hit = step_until_hit(p, v, R, t, t1)
        if not hit:
            break
        ang = math.atan2(p[1] - CY, p[0] - CX)
        out.append((t, ang, p.copy(), v.copy()))
        v = reflect(p, v)
        p = p + v * 1e-4
    return out


def plan(p0, v0, seed=5):
    """Greedy, ring by ring: try many rotation speeds (alternating direction), keep the one whose first clean gap
    pass comes closest after the ring's target time. Returns omegas, phases, events."""
    rng = np.random.default_rng(seed)
    p, v, t = np.array(p0, float), np.array(v0, float), 0.0
    oms, phases, events = [], [], []
    for i in range(NR):
        R = RADII[i]
        sgn = 1 if i % 2 == 0 else -1
        hits = collisions(p.copy(), v.copy(), R, t, END)
        marg = GAP / 2 + BALL_R / R + math.radians(1.5)
        want = 0.65 + 1.0 * ((i * 3) % 5) / 4          # varied speeds ring to ring
        opts = []
        for om_abs in np.concatenate([np.linspace(0.55, 1.9, 55), rng.uniform(0.55, 1.9, 60)]):
            om = sgn * om_abs
            for j, (tc, ac, pc, vc) in enumerate(hits):
                if tc < TARGET[i]:
                    continue
                if tc - TARGET[i] > (0.9 if i == NR - 1 else 0.45):
                    break
                ph = wrap(ac - om * tc)
                if any(abs(wrap(a - (ph + om * tt))) < marg for tt, a, _, _ in hits[:j]):
                    continue
                near = [abs(wrap(a - (ph + om * tt))) - GAP / 2 for tt, a, _, _ in hits[:j] if tt >= t]
                nm = sum(1 for n in near if n < 13)
                if i == NR - 1:
                    cost = (tc - TARGET[i]) - 0.5 * min(nm, 3) + 0.05 * abs(om_abs - want)
                else:
                    cost = (tc - TARGET[i]) + 0.12 * abs(om_abs - want)
                opts.append((cost, om, ph, j, near))
                break
        best = min(opts, key=lambda o: o[0]) if opts else None
        if best is None:
            return None
        _, om, ph, j, near = best
        tc, ac, pc, vc = hits[j]
        oms.append(om)
        phases.append(ph)
        for tt, a, pp, vv in hits[:j]:
            if tt >= t:
                vo = reflect(pp, vv)
                events.append({"t": tt, "kind": "bounce", "ring": i, "ang": a, "speed": float(np.hypot(*vv)),
                               "p": [float(pp[0]), float(pp[1])], "v": [float(vo[0]), float(vo[1])]})
        events.append({"t": tc, "kind": "break", "ring": i, "ang": ac, "speed": float(np.hypot(*vc)),
                       "near": [round(math.degrees(n), 1) for n in near],
                       "p": [float(pc[0]), float(pc[1])], "v": [float(vc[0]), float(vc[1])]})
        p, v, t = pc + vc * 1e-4, vc, tc
    return oms, phases, events


def path(p0, v0, phases, events, ks, fps=FPS):
    """Ball position per frame for t in [-1, END], replaying the planned breaks."""
    breaks = {e["ring"]: e["t"] for e in events if e["kind"] == "break"}
    pos = {}
    # forward: exact ballistic arcs between the planned events (every wall hit is an event)
    nf = int(round(END * fps))
    states = [(0.0, np.array(p0, float), np.array(v0, float))]
    states += [(e["t"], np.array(e["p"]), np.array(e["v"])) for e in sorted(events, key=lambda e: e["t"])]
    k = 0
    for frame in range(nf + 1):
        tf = frame / fps
        while k + 1 < len(states) and states[k + 1][0] <= tf:
            k += 1
        te, pe, ve = states[k]
        d = tf - te
        p = pe + ve * d + 0.5 * np.array([0.0, G]) * d * d
        pos[frame] = (float(p[0]), float(p[1]))
    # backward (t < 0): elastic reverse inside ring 0, no boost
    p, v = np.array(p0, float), -np.array(v0, float)
    t = 0.0
    for k in range(1, fps + 1):
        tf = k / fps
        while t < tf - 1e-12:
            tn = min(tf, t + DT)
            reff = RADII[0] - RING_W / 2 - BALL_R
            v2 = v + np.array([0.0, G]) * (tn - t)
            p2 = p + v2 * (tn - t)
            if np.hypot(*(p2 - [CX, CY])) >= reff:
                n = (p2 - [CX, CY]) / np.hypot(*(p2 - [CX, CY]))
                vn = np.dot(v2, n)
                v = v2 - 2 * vn * n if vn > 0 else v2
                p, t = p2, tn
                continue
            p, v, t = p2, v2, tn
        pos[-k] = (float(p[0]), float(p[1]))
    return pos


if __name__ == "__main__":
    p0 = (CX - 30, CY - 20)
    v0 = (520.0, -380.0)
    r = plan(p0, v0, int(sys.argv[1]) if len(sys.argv) > 1 else 5)
    if r is None:
        raise SystemExit("no plan")
    oms, phases, events = r
    pos = path(p0, v0, phases, events, oms)
    out = {"END": END, "FPS": FPS, "CX": CX, "CY": CY, "RADII": RADII, "RING_W": RING_W, "BALL_R": BALL_R,
           "GAP": GAP, "oms": oms, "phases": phases, "events": events,
           "pos": {str(k): v for k, v in pos.items()}}
    json.dump(out, open(os.path.join(HERE, "plan.json"), "w"))
    for e in events:
        if e["kind"] == "break":
            print(f"ring {e['ring']+1:2d} breaks at {e['t']:5.2f}s (target {TARGET[e['ring']]:5.2f}) "
                  f"speed {e['speed']:.0f} near {e['near'][-4:]}")
    print("bounces", sum(1 for e in events if e["kind"] == "bounce"))
    print("oms", [round(o, 2) for o in oms])
