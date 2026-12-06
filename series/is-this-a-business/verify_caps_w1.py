"""A8 check for "Worth paying for?" episode 1: Whisper (word timestamps) on the rendered narration track out/w1_voice.wav vs the caption word times
in src/w1caps.json. Prints the mean / max offset of every caption word that Whisper hears in the full track (copy of verify_caps_c13.py)."""
import json, re, sys
sys.path.insert(0, "/home/claude/kit")
import numpy as np, librosa
import voice
from scipy.io import wavfile

sr, x = wavfile.read("out/w1_voice.wav")
x = x.astype(np.float32).mean(axis=1) / 32768.0 if x.ndim == 2 else x.astype(np.float32) / 32768.0
voice.hear(x[:sr], sr)                                    # loads voice._asr
a = librosa.resample(x, orig_sr=sr, target_sr=16000)
segs, _ = voice._asr.transcribe(a, language="en", beam_size=5, word_timestamps=True)
heard = [(w.word.strip(), w.start) for s in segs for w in s.words]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
caps = json.load(open("src/w1caps.json"))
offs, miss = [], []
for c in caps:
    for w in c["words"]:
        key = "am" if w["w"] == "AM" else norm(w["w"])
        cand = [(abs(h - w["t"]), h) for hw, h in heard if key and (norm(hw).startswith(key[:3]) or key.startswith(norm(hw)[:3] or "#"))]
        cand = [x for x in cand if x[0] < 1.0]
        if not cand:
            miss.append(w["w"]); continue
        offs.append(min(cand)[1] - w["t"])
offs = np.array(offs)
print(f"caption words matched in the final voice track: {len(offs)} (not matched: {miss})")
print(f"offset Whisper(full track) - caption: mean {offs.mean():+.3f} s, mean |d| {np.abs(offs).mean():.3f} s, max |d| {np.abs(offs).max():.3f} s")
