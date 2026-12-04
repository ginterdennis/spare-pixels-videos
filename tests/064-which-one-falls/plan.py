"""064 TREND #6 "Which one falls?" - the physics and the timeline (no drawing here).

A leaning stack of standard US bricks (8 in long, 2 1/4 in tall; Belden Brick "Standard") on a table. Brick k sits
3/4 in further right than brick k-1, and brick 1 sits 3/4 in right of a brick laid flush with the table edge.
Rule (statics, rigid blocks): a stack stands while the center of mass of every part above a support lies over
that support. Here the critical support is the table edge; the margin (how far the center of mass of bricks
1..N is left of the edge) is m(N) = (8 - 0.75 (N + 1)) / 2 in, so N = 9 stands (0.25 in) and N = 10 falls (-0.125 in).

    python3 plan.py          # proof table + tip simulation -> plan.json
"""
import json, math, os, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- physics (inches, seconds)
WB, HB = 8.0, 2.25          # brick length, height (in)
D = 0.75                    # step per brick (in)
G = 386.09                  # in/s^2
NMAX = 12                   # bricks in the plan (ghosts)
NFALL = 10                  # the one that tips it


def brick_cx(k):
    """center x of brick k (1-based) relative to the table edge (in)."""
    return -WB / 2 + D * k


def brick_cy(k):
    return (k - 0.5) * HB


def margins(n):
    """for a stack of bricks 1..n: list of (support name, margin in) for every support (table + each brick)."""
    out = []
    for i in range(0, n):            # i = 0: table edge (x = 0); i >= 1: right edge of brick i
        above = range(i + 1, n + 1)
        com = sum(brick_cx(k) for k in above) / len(above)
        edge = 0.0 if i == 0 else brick_cx(i) + WB / 2
        left = -1e9 if i == 0 else brick_cx(i) - WB / 2
        out.append(("table" if i == 0 else f"brick {i}", edge - com, com - left))
    return out


def proof():
    lines = []
    first_fall = None
    for n in range(1, NMAX + 1):
        ms = margins(n)
        worst = min(ms, key=lambda m: m[1])
        lines.append(f"N={n:2d}: table margin {ms[0][1]:+.4f} in | tightest support: {worst[0]} ({worst[1]:+.4f} in)"
                     f" | all left margins ok: {all(m[2] > 0 for m in ms)}")
        assert abs(ms[0][1] - (WB - D * (n + 1)) / 2) < 1e-9
        if worst[1] < 0 and first_fall is None:
            first_fall = (n, worst[0])
    return lines, first_fall


# ---------------------------------------------------------------- timeline (music: 128 BPM, 8 bars = 15.0 s)
BPM = 128.0
BEAT = 60 / BPM
END = 32 * BEAT             # 15.0 s
FPS = 30
NF = int(round(END * FPS))  # 450
LAND_B = [0, 2, 4, 6, 8, 10.5, 13, 16, 19.5, 29.0]      # brick k lands on these beats
HOVER_B = 24.0              # brick 10 appears and hangs above the stack (music drops to a heartbeat)
DROP10_B = 28.6             # brick 10 lets go
DETAIL_B = 21.5             # the detail bubble opens on the corner (0.25 in)


def bt(b):
    return b * BEAT


# ---------------------------------------------------------------- tipping simulation for N = 10
def stack_body(n):
    xs = np.array([brick_cx(k) for k in range(1, n + 1)])
    ys = np.array([brick_cy(k) for k in range(1, n + 1)])
    X, Y = xs.mean(), ys.mean()
    I_cm = n * (WB ** 2 + HB ** 2) / 12 + np.sum((xs - X) ** 2 + (ys - Y) ** 2)     # per unit brick mass
    I_p = I_cm + n * (X ** 2 + Y ** 2)
    return xs, ys, X, Y, I_cm, I_p


def simulate_tip(n=NFALL, w0=0.02, mu=0.55, t_max=2.5, dt=1e-4):
    """Rigid stack rotating clockwise about the table corner (0, 0) until it slides or lifts off, then free flight.
    Returns a function pose(t) -> (theta, comx, comy) in inches/radians (y up), plus the phase switch time."""
    xs, ys, X, Y, I_cm, I_p = stack_body(n)
    M = n
    th, w = 0.0, w0
    t = 0.0
    rows = []
    switch = None

    def com(th):
        return X * math.cos(th) + Y * math.sin(th), -X * math.sin(th) + Y * math.cos(th)

    while t < t_max:
        torque = M * G * (X * math.cos(th) + Y * math.sin(th))
        al = torque / I_p
        # reaction at the pivot from the COM acceleration
        px, py = com(th)
        # d/dt of p = R(th) r: v = w * (py, -px) (clockwise), a = al * (py, -px) - w^2 * (px, py)
        ax = al * py - w * w * px
        ay = -al * px - w * w * py
        Ny = M * (ay + G)
        Fx = M * ax
        rows.append((t, th, w, px, py, Ny, Fx))
        if Ny <= 0 or abs(Fx) > mu * Ny:
            switch = (t, th, w, px, py, w * py, -w * px)
            break
        w += al * dt
        th += w * dt
        t += dt
    t0, th0, w0_, px0, py0, vx0, vy0 = switch

    def pose(tq):
        if tq <= t0:
            i = min(int(tq / dt), len(rows) - 1)
            r = rows[i]
            return r[1], r[3], r[4]
        s = tq - t0
        return th0 + w0_ * s, px0 + vx0 * s, py0 + vy0 * s - 0.5 * G * s * s

    return pose, switch, (X, Y, I_p)


def main():
    lines, first_fall = proof()
    for l in lines:
        print(l)
    print("first stack that falls:", first_fall)
    assert first_fall == (NFALL, "table"), first_fall

    pose, sw, (X, Y, I_p) = simulate_tip()
    print(f"N=10 COM ({X:+.3f}, {Y:.3f}) in from the edge; I_pivot/m = {I_p:.1f} in^2")
    print(f"leaves the corner at t = {sw[0]:.3f} s after landing, angle {math.degrees(sw[1]):.1f} deg")
    for tq in (0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3):
        th, cx, cy = pose(tq)
        print(f"  t+{tq:.1f}s: tilt {math.degrees(th):6.1f} deg, COM ({cx:6.1f}, {cy:6.1f}) in")

    # per-frame brick poses after brick 10 lands (relative to the table corner, inches, y up; angle clockwise rad)
    t_land = bt(LAND_B[-1])
    xs, ys, Xc, Yc, _, _ = stack_body(NFALL)
    rnd = random.Random(64)
    spread = [(rnd.uniform(-1, 1) * 9, rnd.uniform(-1, 1) * 6, rnd.uniform(-1, 1) * 1.6) for _ in range(NFALL)]
    fall = {}
    t_sw = sw[0]
    for f in range(NF + 1):
        t = f / FPS
        if t < t_land:
            continue
        s = t - t_land
        th, cx, cy = pose(s)
        c, sn = math.cos(th), math.sin(th)
        poses = []
        for k in range(NFALL):
            rx, ry = xs[k] - Xc, ys[k] - Yc                       # brick center relative to the COM
            bx = cx + rx * c + ry * sn
            by = cy - rx * sn + ry * c
            a = th
            if s > t_sw:                                         # free flight: the bricks drift apart a little
                u = s - t_sw
                dvx, dvy, dw = spread[k]
                bx += dvx * u * (0.3 + k / NFALL)
                by += dvy * u * (0.3 + k / NFALL)
                a += dw * u
            poses.append((round(bx, 4), round(by, 4), round(a, 5)))
        fall[f] = poses
    plan = dict(WB=WB, HB=HB, D=D, NMAX=NMAX, NFALL=NFALL, BPM=BPM, BEAT=BEAT, END=END, FPS=FPS, NF=NF,
                LAND_B=LAND_B, HOVER_B=HOVER_B, DROP10_B=DROP10_B, DETAIL_B=DETAIL_B,
                margins=[round((WB - D * (n + 1)) / 2, 4) for n in range(0, NMAX + 1)],
                t_switch=t_sw, fall={str(k): v for k, v in fall.items()}, proof=lines)
    json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"))
    print("plan.json written;", len(fall), "fall frames from", round(t_land, 3), "s")


if __name__ == "__main__":
    main()
