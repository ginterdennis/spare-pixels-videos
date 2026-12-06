"""Brand check for a finished video (Sigmoid Horizon). Run before scheduling:

    python3 kit/brandcheck.py videos/<file>.mp4

Every check must PASS (exit code 0). Rules: brand/README.md.

Since 5 Dec 2026 (user): THE NEON LOOK IS HALTED ("synonymous with AI slop content"). Every video gets the style
that fits its topic, so there is no house palette to check any more. The checks are:
  B2 icon      the round channel icon (the generic one since 5 Dec) is on screen at its place
               (top right, or top left in a series row)
  B4 loop      the last frame hands back to frame 0 (seamless loop, VIEWS.md V6)
  B5 no neon   not the Neon Eclipse look: a dark ground with glowing magenta / violet / cyan lines
               (fails when 2+ of 4 sampled frames have a dark border AND >= 0.5% vivid magenta/violet/cyan)

`--style free` is still accepted (older prompts use it) and means the same as the default. `--style neon`
(the old B1 dark ground + B3 palette checks) is retired and refuses to run. If B5 flags a video that really is
not neon (e.g. a flat-colour sim on black), re-check with --not-neon "<why>" and put the reason in posts.csv.
"""
import argparse
import colorsys
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brand as B  # noqa: E402

# hue bands (degrees) that belong to the brand: magenta/pink, ultraviolet, cyan, mint, ion blue, solar
BRAND_HUES = [(178, 335), (145, 168), (32, 40)]   # cyan..ultraviolet..magenta (incl. the gradient between), mint, solar
SKIN = (8, 34)          # skin tones of the illustrated cast are allowed (low-saturation oranges)
ICON_SPOTS = [(B.WATERMARK[0], B.WATERMARK[1], B.WATERMARK[2]),   # Shorts: top right, 128 px
              (48, 196, 76)]                                         # series row: top left, 76 px


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def frame_at(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", path, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B.W}x{B.H}", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(B.H, B.W, 3).astype(np.float32)


def last_frame(path, dur):
    for back in (0.04, 0.07, 0.1, 0.15):
        try:
            return frame_at(path, dur - back)
        except ValueError:
            continue
    raise SystemExit("could not read the last frame")


def lum(img):
    return (0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]) / 255.0


def check_ground(frames):
    """Median luminance of the frame border (where the ground shows) must be dark."""
    vals = []
    for f in frames:
        L = lum(f)
        border = np.concatenate([L[:, :60].ravel(), L[:, -60:].ravel(), L[:160].ravel(), L[-160:].ravel()])
        vals.append(float(np.median(border)))
    worst = max(vals)
    return worst <= 0.16, f"border luminance {worst:.2f} (max 0.16)"


def icon_template(size):
    surf, cv = B.new_frame(size, size)
    cv.clear(B.col(B.VOID))
    B.icon(cv, 0, 0, size)
    return lum(B.to_rgb(surf).astype(np.float32))


def ncc(a, b):
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def disc_mask(size):
    yy, xx = np.mgrid[0:size, 0:size]
    c = (size - 1) / 2
    return (xx - c) ** 2 + (yy - c) ** 2 <= (0.46 * size) ** 2


def check_icon(frames):
    """Template match inside the icon's round disc only, so the icon is found on any background (neon or paper)."""
    best = 0.0
    for f in frames:
        L = lum(f)
        for x, y, s in ICON_SPOTS:
            m = disc_mask(s)
            tpl = icon_template(s)[m]
            for dy in range(-14, 15, 2):
                for dx in range(-14, 15, 2):
                    x0, y0 = x + dx, y + dy
                    if x0 < 0 or y0 < 0 or x0 + s > B.W or y0 + s > B.H:
                        continue
                    best = max(best, ncc(L[y0:y0 + s, x0:x0 + s][m], tpl))
    return best >= 0.55, f"icon match {best:.2f} (min 0.55)"


def off_brand_fraction(f):
    small = f[::6, ::6] / 255.0
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in small.reshape(-1, 3)])
    h, s, v = hsv[:, 0] * 360, hsv[:, 1], hsv[:, 2]
    vivid = (s > 0.45) & (v > 0.35)
    ok = np.zeros_like(vivid)
    for lo, hi in BRAND_HUES:
        ok |= (h >= lo) & (h <= hi)
    ok |= (h >= SKIN[0]) & (h <= SKIN[1]) & (s < 0.62)
    return float((vivid & ~ok).mean())


def check_palette(frames):
    worst = max(off_brand_fraction(f) for f in frames)
    return worst <= 0.02, f"off-brand colour area {worst * 100:.1f}% of the frame (max 2%)"


def neon_fraction(f):
    small = f[::4, ::4] / 255.0
    mx, mn = small.max(-1), small.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = small[..., 0], small[..., 1], small[..., 2]
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    neon = (sat > 0.5) & (mx > 0.6) & (((h >= 178) & (h <= 200)) | ((h >= 265) & (h <= 335)))
    return float(neon.mean())


def border_lum(f):
    L = lum(f)
    return float(np.median(np.concatenate([L[:, :60].ravel(), L[:, -60:].ravel(), L[:160].ravel(), L[-160:].ravel()])))


def check_no_neon(frames):
    """B5: the halted Neon Eclipse look = dark ground + glowing magenta/violet/cyan (5 Dec 2026)."""
    hits = [(border_lum(f) <= 0.16 and neon_fraction(f) >= 0.005) for f in frames]
    worst = max(neon_fraction(f) for f in frames)
    return sum(hits) < 2, f"{sum(hits)} of {len(frames)} frames look neon (dark ground + {worst * 100:.1f}% glowing magenta/violet/cyan; max 1 frame)"


def check_loop(first, last):
    d = float(np.abs(first - last).mean())
    return d <= 14.0, f"first vs last frame mean difference {d:.1f} (max 14)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--no-loop", action="store_true", help="skip B4 (only for formats the user exempted)")
    ap.add_argument("--style", choices=["free", "neon"], default="free",
                    help="free (default since 5 Dec 2026) = icon + loop + no-neon. neon = retired, refuses to run")
    ap.add_argument("--not-neon", metavar="WHY", help="skip B5 for a video that is clearly not the neon look; say why")
    a = ap.parse_args()
    if a.style == "neon":
        raise SystemExit("brandcheck: --style neon is retired. The neon look is halted since 5 Dec 2026 (user); "
                         "pick a style that fits the topic (brand/README.md) and run without --style.")
    dur = probe_duration(a.video)
    times = [0.0, dur * 0.25, dur * 0.5, dur * 0.75]
    frames = [frame_at(a.video, t) for t in times]
    results = [("B2 icon", *check_icon(frames[:3]))]
    if a.not_neon:
        print(f"SKIP  B5 no neon: --not-neon \"{a.not_neon}\"")
    else:
        results.append(("B5 no neon", *check_no_neon(frames)))
    if not a.no_loop:
        results.append(("B4 loop", *check_loop(frames[0], last_frame(a.video, dur))))
    failed = False
    for name, ok, msg in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {msg}")
        failed |= not ok
    print("brandcheck:", "FAILED (see brand/README.md)" if failed else "all passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
