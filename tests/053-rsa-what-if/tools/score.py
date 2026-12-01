"""Music bed + sound effects + voice -> public/mix.wav (48 kHz stereo).
The bed is a whole number of bars long, so the loop seam is clean; a riser at the end lands on the hit at 0.00 s."""
import json, re
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, lfilter, butter

SR = 48000
T = json.load(open("/home/claude/rsa/src/timing.json"))
L = T["lines"]
TOTAL = T["total"]
N = int(round(TOTAL * SR))
rng = np.random.default_rng(42)
t_all = np.arange(N) / SR


def word(lid, w, end=False):
    for c in L[lid]["caps"]:
        for k in c["toks"]:
            if re.sub(r"[^a-z0-9-]", "", k["w"].lower()).startswith(w.lower()):
                return k["e"] if end else k["s"]
    raise KeyError((lid, w))


def env_ad(n, a, d):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / (d * SR))
    return e


def lp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), "low")
    return lfilter(b, a, x)


def hp(x, f, order=2):
    b, a = butter(order, f / (SR / 2), "high")
    return lfilter(b, a, x)


def add(buf, x, at, gain=1.0):
    i = int(at * SR) % N
    n = len(x)
    if i + n <= N:
        buf[i:i + n] += gain * x
    else:  # wrap around the loop seam
        k = N - i
        buf[i:] += gain * x[:k]
        buf[: n - k] += gain * x[k:]


# ---------------- music bed ----------------
bars = max(1, round(TOTAL / 2.4))
beat = TOTAL / (bars * 4)
bed = np.zeros(N)
roots = [55.0, 43.65, 65.41, 49.0]  # A1 F1 C2 G1
chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]
for bi in range(bars * 4):
    at = bi * beat
    ci = (bi // 8) % 4
    # sub pulse on every beat
    n = int(beat * SR * 0.95)
    tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * roots[ci] * tt) * env_ad(n, 0.01, beat * 0.55)
    add(bed, sub, at, 0.55)
    # soft kick on 1 and 3
    if bi % 2 == 0:
        nk = int(0.35 * SR)
        tk = np.arange(nk) / SR
        f = 45 + 90 * np.exp(-tk / 0.03)
        kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(nk, 0.002, 0.12)
        add(bed, kick, at, 0.7)
    # hats on 8ths
    for h in range(2):
        nh = int(0.05 * SR)
        hat = hp(rng.standard_normal(nh), 7000) * env_ad(nh, 0.001, 0.015)
        add(bed, hat, at + h * beat / 2, 0.10 if h else 0.06)
    # arp: 16ths, chord tones up an octave, plucky
    for s in range(4):
        na = int(beat / 4 * SR)
        ta = np.arange(na) / SR
        fr = chords[ci][(bi * 4 + s) % 3] * 2
        sq = np.sign(np.sin(2 * np.pi * fr * ta)) * 0.5 + np.sin(2 * np.pi * fr * ta) * 0.5
        add(bed, lp(sq, 2400) * env_ad(na, 0.002, 0.05), at + s * beat / 4, 0.05)
# pad: slow detuned saws per 2 bars
for ci_i in range(bars // 2 + 1):
    at = ci_i * 8 * beat
    n = int(8 * beat * SR)
    tt = np.arange(n) / SR
    ch = chords[ci_i % 4]
    pad = np.zeros(n)
    for fr in ch:
        for det in (-0.25, 0.25):
            ph = (fr + det) * tt
            pad += 2 * (ph - np.floor(ph + 0.5))
    e = np.minimum(1, np.minimum(tt / 0.4, (8 * beat - tt) / 0.4))
    add(bed, lp(pad, 900) * e, at, 0.045)

# ---------------- sound effects ----------------
fx = np.zeros(N)


def whoosh(at, d=0.4, g=0.35):
    n = int(d * SR)
    x = rng.standard_normal(n)
    tt = np.arange(n) / SR
    sweep = np.zeros(n)
    # band sweep via moving lowpass chunks
    for k in range(8):
        s0, s1 = k * n // 8, (k + 1) * n // 8
        sweep[s0:s1] = lp(x, 400 + 5000 * (k / 7) ** 2)[s0:s1]
    e = np.sin(np.pi * tt / d) ** 2
    add(fx, sweep * e, at - d * 0.6, g)


def blip(at, f=880, d=0.12, g=0.25):
    n = int(d * SR)
    tt = np.arange(n) / SR
    add(fx, np.sin(2 * np.pi * f * tt) * env_ad(n, 0.002, d / 3), at, g)


def thud(at, g=0.9):
    n = int(0.6 * SR)
    tt = np.arange(n) / SR
    f = 38 + 120 * np.exp(-tt / 0.04)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 0.18)
    crack = lp(rng.standard_normal(n), 2500) * env_ad(n, 0.001, 0.03)
    add(fx, body + 0.5 * crack, at, g)


def riser(end, d=1.2, g=0.3, f0=200, f1=1400):
    n = int(d * SR)
    tt = np.arange(n) / SR
    p = tt / d
    f = f0 * (f1 / f0) ** p
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    noise = hp(rng.standard_normal(n), 1500) * 0.5
    add(fx, (tone + noise) * p ** 2.2, end - d, g)


def impact(at, g=1.0):
    n = int(1.4 * SR)
    tt = np.arange(n) / SR
    f = 30 + 70 * np.exp(-tt / 0.15)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 0.45)
    nz = lp(rng.standard_normal(n), 1800) * env_ad(n, 0.001, 0.12)
    add(fx, sub + 0.6 * nz, at, g)


def shimmer(at, d=1.1, g=0.12):
    for k in range(26):
        blip(at + d * k / 26 + rng.random() * 0.02, f=1200 + rng.random() * 2400, d=0.06, g=g)


def glide(t0, t1, f0, f1, g=0.12):
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    p = tt / (t1 - t0)
    f = f0 * (f1 / f0) ** p
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, np.minimum(p / 0.1, (1 - p) / 0.05))
    add(fx, x, t0, g)


S = lambda i: L[i]["start"]
impact(0.0)
riser(TOTAL, d=1.3, g=0.28)
for i in ["L02", "N03", "L03", "L04", "N06", "N07", "N08", "N09", "N10", "N11", "L12"]:
    whoosh(S(i) - 0.05)
thud(word("L02", "checking") - 0.1, 0.7)
blip(word("N03", "true") - 0.05, 990, 0.3, 0.25)
for w in ["bank", "email", "shopping"]:
    blip(word("L03", w) - 0.08, 660, 0.1, 0.2)
blip(word("L04", "easy") - 0.12, 1320, 0.25, 0.3)
glide(word("L05", "one") - 0.1, word("L05", "universe", True), 120, 900, 0.1)
whoosh(word("N06", "shortcut") + 0.1, 0.3, 0.3)
riser(word("N06", "minutes") - 0.08, d=0.8, g=0.2)
impact(word("N06", "minutes") - 0.08, 0.85)
shimmer(word("N06", "minutes"), 1.0, 0.08)
thud(word("N07", "scammers") - 0.1, 0.75)
blip(word("N07", "lock") - 0.1, 990, 0.25, 0.22)
thud(word("N08", "malware") - 0.1, 0.8)
blip(word("N09", "pass") - 0.1, 880, 0.2, 0.2)
thud(word("N09", "company") - 0.1, 0.75)
for k in range(4):
    blip(word("N10", "suddenly") - 0.1 + k * 0.13 + 0.12, 520 + 120 * k, 0.1, 0.12)
impact(word("N11", "years") - 0.1, 0.5)
thud(word("L12", "nobody") - 0.06, 0.9)

# ---------------- voice + mix ----------------
v, vsr = sf.read("/home/claude/rsa/public/voice.wav", dtype="float64")
v = resample_poly(v, SR // 8000 * 1, vsr // 8000 * 1) if vsr != SR else v
v = np.pad(v, (0, max(0, N - len(v))))[:N]
v = v / (np.sqrt(np.mean(v[np.abs(v) > 1e-3] ** 2)) + 1e-9) * 0.12  # speech RMS
# duck music under the voice
venv = np.convolve(np.abs(v), np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
duck = 1 - 0.55 * np.clip(venv / 0.05, 0, 1)
duck = lfilter([0.0015], [1, -0.9985], duck) / 1.0
bed_n = bed / (np.sqrt(np.mean(bed ** 2)) + 1e-9) * 0.05
mix = v + bed_n * duck + fx * 0.22
st = np.stack([mix, mix], axis=1)
peak = np.max(np.abs(st))
st = st / max(1.0, peak / 0.89)
sf.write("/home/claude/rsa/public/mix_raw.wav", st.astype(np.float32), SR)
print(f"bars {bars}, bpm {60 / beat:.1f}, total {TOTAL:.2f}s, peak {peak:.2f}")
