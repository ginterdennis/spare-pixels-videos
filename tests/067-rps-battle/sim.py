"""067 "Who wins?" rock-paper-scissors battle: the simulation (deterministic, seeded).

48 cut-outs, 16 per team, start in three corners of a square table. Every step each piece runs toward the nearest
piece it beats, away from the nearest piece that beats it (when that one is close), keeps a little distance from its
neighbours and the walls, and wanders a little. When a piece touches one it beats, that one flips to the winner's team.
Rock beats scissors, scissors beat paper, paper beats rock. Nothing is scripted: the run is a plain agent simulation;
only the seed is chosen (the search below scores seeds for a long, open fight that is decided late).

    python3 sim.py search [n]    -> scores n seeds, prints the best
    python3 sim.py plan <seed>   -> plan.json (states at 60 Hz, conversion events, counts, the video time remap)
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = 60
DT = 1.0 / HZ
NPT = 16                                   # pieces per team
N = 3 * NPT
R = 33.0                                   # piece radius (px)
AX0, AX1, AY0, AY1 = 80.0, 940.0, 650.0, 1490.0
PAD = R + 8
HIT = 2 * R * 1.0                          # touching (the overlap fix keeps them >= 0.92 * 2R apart)
SPEED = 235.0
COOL = 0.30                                # s a fresh convert is immune (it is flipping)
ROCK, PAPER, SCIS = 0, 1, 2
PREY = np.array([SCIS, ROCK, PAPER])       # rock beats scissors, paper beats rock, scissors beat paper
PRED = np.array([PAPER, SCIS, ROCK])
T_MAX = 26.0

# corners: rock top left, paper top right, scissors bottom middle
CORNERS = {ROCK: (AX0 + 175, AY0 + 175), PAPER: (AX1 - 175, AY0 + 175), SCIS: ((AX0 + AX1) / 2, AY1 - 165)}


def formation(seed):
    """16 slots per team in a loose hex blob around its corner (seeded jitter), plus each piece's start angle."""
    rng = np.random.default_rng(1000 + seed)
    pos, typ, ang = [], [], []
    hexes = [(0, 0)]
    for ring in (1, 2):
        for k in range(6 * ring):
            a = 2 * math.pi * k / (6 * ring)
            hexes.append((ring * math.cos(a), ring * math.sin(a)))
    hexes = hexes[:NPT]
    for t in (ROCK, PAPER, SCIS):
        cx, cy = CORNERS[t]
        for (hx, hy) in hexes:
            pos.append((cx + hx * 74 + rng.normal(0, 7), cy + hy * 74 + rng.normal(0, 7)))
            typ.append(t)
            ang.append(rng.normal(0, 12))
    return np.array(pos), np.array(typ), np.array(ang)


def run(seed, record=False, p=None):
    p = p or {}
    w_chase, w_flee, flee_r = p.get("w_chase", 1.0), p.get("w_flee", 2.0), p.get("flee_r", 200.0)
    w_sep, w_wall, w_noise = p.get("w_sep", 1.8), p.get("w_wall", 2.2), p.get("w_noise", 0.55)
    rng = np.random.default_rng(seed)
    pos, typ, ang0 = formation(seed)
    spd = SPEED * (1 + rng.normal(0, 0.07, N))
    # already charging on frame 0: toward the middle of the table
    mid = np.array([(AX0 + AX1) / 2, (AY0 + AY1) / 2])
    d0 = mid - pos
    vel = d0 / np.linalg.norm(d0, axis=1)[:, None] * spd[:, None] * 0.8
    wander = rng.uniform(0, 2 * np.pi, N)
    cool = np.zeros(N)
    states, events, counts = [], [], []
    t = 0.0
    step = 0
    eye = np.eye(N, dtype=bool)
    while t < T_MAX:
        if record:
            states.append((pos.copy(), vel.copy(), typ.copy()))
        c = np.bincount(typ, minlength=3)
        counts.append(c.tolist())
        if (c > 0).sum() == 1:
            break
        D = pos[:, None, :] - pos[None, :, :]                    # D[i, j] = pos_i - pos_j
        dist = np.sqrt((D ** 2).sum(-1)) + eye * 1e9
        prey_m = typ[None, :] == PREY[typ][:, None]
        pred_m = typ[None, :] == PRED[typ][:, None]
        dprey = np.where(prey_m, dist, np.inf)
        dpred = np.where(pred_m, dist, np.inf)
        jp = dprey.argmin(1)
        kp = dpred.argmin(1)
        has_prey = np.isfinite(dprey.min(1))
        has_pred = np.isfinite(dpred.min(1))
        steer = np.zeros((N, 2))
        # chase the nearest prey
        v = pos[jp] - pos
        nv = np.linalg.norm(v, axis=1)[:, None] + 1e-9
        steer += np.where(has_prey[:, None], w_chase * v / nv, 0)
        # run from the nearest predator, harder the closer it is
        v = pos - pos[kp]
        dv = np.linalg.norm(v, axis=1)
        f = np.clip(1 - dv / flee_r, 0, 1) ** 1.2
        steer += np.where(has_pred[:, None], w_flee * f[:, None] * v / (dv[:, None] + 1e-9), 0)
        # personal space
        close = (dist < 2.5 * R) & ~prey_m        # (a hunter does not keep its distance from its prey)
        push = np.where(close[..., None], D / dist[..., None] * ((2.5 * R - dist) / (2.5 * R))[..., None], 0).sum(1)
        steer += w_sep * push
        # walls
        wx = np.clip((AX0 + PAD + 60 - pos[:, 0]) / 60, 0, 1) - np.clip((pos[:, 0] - (AX1 - PAD - 60)) / 60, 0, 1)
        wy = np.clip((AY0 + PAD + 60 - pos[:, 1]) / 60, 0, 1) - np.clip((pos[:, 1] - (AY1 - PAD - 60)) / 60, 0, 1)
        steer += w_wall * np.stack([wx, wy], 1)
        # wander
        wander += rng.normal(0, 2.2 * math.sqrt(DT), N)
        steer += w_noise * np.stack([np.cos(wander), np.sin(wander)], 1)
        sn = np.linalg.norm(steer, axis=1)[:, None] + 1e-9
        # hunters sprint, the hunted tire: speed depends on which is nearer, prey or hunter
        dpm, dkm = dprey.min(1), dpred.min(1)
        hunting = has_prey & (dpm < dkm)
        fleeing = has_pred & (dkm < flee_r) & ~hunting
        gear = np.where(hunting, p.get("sprint", 1.0), np.where(fleeing, p.get("tire", 1.0), 1.0))
        vt = steer / sn * (spd * gear)[:, None]
        vel += (vt - vel) * min(1.0, 6.0 * DT)
        pos = pos + vel * DT
        # hard overlap fix + walls
        for _ in range(2):
            D = pos[:, None, :] - pos[None, :, :]
            dist = np.sqrt((D ** 2).sum(-1)) + eye * 1e9
            ov = np.clip(2 * R * 0.92 - dist, 0, None)
            pos = pos + 0.5 * (D / dist[..., None] * ov[..., None]).sum(1)
        pos[:, 0] = np.clip(pos[:, 0], AX0 + PAD, AX1 - PAD)
        pos[:, 1] = np.clip(pos[:, 1], AY0 + PAD, AY1 - PAD)
        # conversions (simultaneous: decided on the types before this step)
        D = pos[:, None, :] - pos[None, :, :]
        dist = np.sqrt((D ** 2).sum(-1)) + eye * 1e9
        cool = np.maximum(cool - DT, 0)
        hit = (dist < HIT) & (typ[None, :] == PREY[typ][:, None]) & (cool[:, None] == 0) & (cool[None, :] == 0)
        victims = np.where(hit.any(0))[0]
        if len(victims):
            new = typ.copy()
            for j in victims:
                i = np.where(hit[:, j])[0]
                i = i[np.argmin(dist[i, j])]
                new[j] = typ[i]
                events.append((step + 1, int(j), int(typ[j]), int(typ[i]), int(i)))
                cool[j] = COOL
            typ = new
        t += DT
        step += 1
    if record:
        states.append((pos.copy(), vel.copy(), typ.copy()))
        counts.append(np.bincount(typ, minlength=3).tolist())
    return dict(states=states, events=events, counts=np.array(counts), ang0=ang0, steps=step,
                done=(np.bincount(typ, minlength=3) > 0).sum() == 1, winner=int(np.bincount(typ, minlength=3).argmax()))


def analyse(r):
    """Story numbers of a run (sim seconds)."""
    c = r["counts"]
    if not r["done"]:
        return None
    W = r["winner"]
    X = int(PRED[W])                         # the first team to die must be the winner's hunter
    Y = int(PREY[W])
    ext = {k: (np.argmax(c[:, k] == 0) if (c[:, k] == 0).any() else None) for k in range(3)}
    if ext[X] is None or ext[Y] is None or ext[X] >= ext[Y]:
        return None
    e1 = ext[X] / HZ
    tend = ext[Y] / HZ
    first = r["events"][0][0] / HZ if r["events"] else 99
    before = c[: ext[X]]
    wmin = int(before[:, W].min())
    t_wmin = int(np.argmin(before[:, W])) / HZ
    # lead changes (leader by a margin of 2)
    lead, changes = None, 0
    for row in before[int(first * HZ):]:
        srt = np.sort(row)
        if srt[-1] - srt[-2] >= 2:
            l = int(np.argmax(row))
            if lead is not None and l != lead:
                changes += 1
            lead = l
    w_at_e1 = int(c[ext[X], W])
    # the last chase: time between the last two conversions
    conv_t = [e[0] / HZ for e in r["events"]]
    last_gap = conv_t[-1] - conv_t[-2] if len(conv_t) > 1 else 0
    return dict(W=W, X=X, Y=Y, first=first, e1=e1, tend=tend, wmin=wmin, t_wmin=t_wmin, changes=changes,
                w_at_e1=w_at_e1, cleanup=tend - e1, last_gap=last_gap, nconv=len(r["events"]))


def score(a):
    if a is None:
        return -1e9
    s = 0.0
    s += 4.0 * (a["wmin"] <= 1) + 2.0 * (a["wmin"] == 2)          # the winner was down to its last piece
    s += 1.5 * min(a["changes"], 4)
    s += 2.0 * (a["w_at_e1"] <= 3)                                 # still tiny when its hunter dies: a real comeback
    s -= 0.8 * abs(a["cleanup"] - 4.0)                             # 3-5 s of comeback
    s -= 0.6 * max(0, abs(a["tend"] - 14.0) - 2.5)                 # needs little time remap
    s -= 3.0 * (a["last_gap"] > 1.6)                               # no long boring last chase
    s += 1.0 * (a["t_wmin"] > 4.0)
    s += 1.5 * (0.25 <= a["last_gap"] <= 0.9)                     # a short last chase for the final catch
    s += 1.0 * (8.5 <= a["e1"] <= 11.0) + 1.0 * (13.5 <= a["tend"] <= 16.0)
    return s


def remap_knots(a, END=15.0, T_ANS=14.1):
    """video time -> sim time. The chosen run (seed 245) needs no slow-motion or speed-up: one uniform rate that puts
    the last catch at T_ANS (= END - 0.9 s). Returns knots [(video_t, sim_t), ...]."""
    return [(0.0, 0.0), (T_ANS, a["tend"])]


def rates(knots):
    return [(s1 - s0) / (v1 - v0) for (v0, s0), (v1, s1) in zip(knots, knots[1:])]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "search"
    if cmd == "search":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
        s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        res = []
        for seed in range(s0, s0 + n):
            r = run(seed)
            a = analyse(r)
            sc = score(a)
            if a:
                rt = rates(remap_knots(a))
                if min(rt) < 0.9 or max(rt) > 1.12:
                    sc -= 5
                res.append((sc, seed, a, rt))
        res.sort(key=lambda x: -x[0])
        names = ["rock", "paper", "scissors"]
        for sc, seed, a, rt in res[:15]:
            print(f"seed {seed:4d} score {sc:5.1f} W={names[a['W']]:8s} first {a['first']:.2f} wmin {a['wmin']} "
                  f"@{a['t_wmin']:.1f} e1 {a['e1']:.1f} w@e1 {a['w_at_e1']} tend {a['tend']:.1f} "
                  f"changes {a['changes']} lastgap {a['last_gap']:.2f} conv {a['nconv']} rates "
                  + " ".join(f"{x:.2f}" for x in rt))
        print(f"{len(res)} of {n} finished")
    elif cmd == "plan":
        seed = int(sys.argv[2])
        r = run(seed, record=True)
        a = analyse(r)
        knots = remap_knots(a)
        st = r["states"]
        out = dict(seed=seed, HZ=HZ, N=N, R=R, NPT=NPT, arena=[AX0, AX1, AY0, AY1], analysis=a, knots=knots,
                   rates=rates(knots), ang0=r["ang0"].tolist(),
                   pos=[s[0].round(2).tolist() for s in st], vel=[s[1].round(1).tolist() for s in st],
                   typ=[s[2].tolist() for s in st], counts=r["counts"].tolist(), events=r["events"])
        json.dump(out, open(os.path.join(HERE, "plan.json"), "w"))
        print(json.dumps(a), rates(knots), len(st))


if __name__ == "__main__":
    main()
