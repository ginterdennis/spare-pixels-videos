"""Narrator voice A+: Chatterbox-Turbo (ONNX) speaking with a Kokoro am_michael timbre.

Matches the project's recorded setup: 8-bit LM + embeddings, fp32 speech encoder and decoder,
sampling (temperature 0.8, top-k 1000, top-p 0.95, repetition penalty 1.2), a fixed seed per
text, and a faster-whisper base.en check that must hear exactly the scripted words.
"""
import hashlib, json, re, sys, time
import numpy as np
import onnxruntime as ort
import soundfile as sf
from scipy.signal import resample_poly
from tokenizers import Tokenizer

D = "/home/claude/voice/models/cbt"
SR = 24000
START, STOP, SIL = 6561, 6562, 4299
NUM_KV_HEADS, HEAD_DIM = 16, 64

_s = {}

def sessions():
    if not _s:
        opt = ort.SessionOptions()
        opt.intra_op_num_threads = 2
        for k, n in [("emb", "embed_tokens_quantized"), ("lm", "language_model_quantized"),
                     ("enc", "speech_encoder"), ("dec", "conditional_decoder")]:
            _s[k] = ort.InferenceSession(f"{D}/onnx/{n}.onnx", opt)
        _s["tok"] = Tokenizer.from_file(f"{D}/tokenizer.json")
    return _s

_ref = {}

def ref_cond(ref_path):
    if ref_path not in _ref:
        s = sessions()
        a, sr = sf.read(ref_path, dtype="float32")
        if a.ndim > 1:
            a = a.mean(1)
        if sr != SR:
            g = np.gcd(sr, SR)
            a = resample_poly(a, SR // g, sr // g).astype(np.float32)
        _ref[ref_path] = s["enc"].run(None, {"audio_values": a[None, :]})
    return _ref[ref_path]


def sample(logits, prev, rng, temp=0.8, top_k=1000, top_p=0.95, rep=1.2):
    logits = logits.astype(np.float64).copy()
    idx = np.unique(prev)
    sc = logits[idx]
    logits[idx] = np.where(sc < 0, sc * rep, sc / rep)
    logits /= temp
    k = min(top_k, logits.size)
    top = np.argpartition(-logits, k - 1)[:k]
    tl = logits[top]
    order = np.argsort(-tl)
    top, tl = top[order], tl[order]
    p = np.exp(tl - tl.max()); p /= p.sum()
    c = np.cumsum(p)
    keep = c - p < top_p
    top, p = top[keep], p[keep]
    p /= p.sum()
    return int(rng.choice(top, p=p))


def say(text, ref_path, seed, max_new=1200):
    s = sessions()
    rng = np.random.default_rng(seed)
    cond_emb, prompt_tok, spk_emb, spk_feat = ref_cond(ref_path)
    ids = np.array([s["tok"].encode(text).ids], dtype=np.int64)
    emb = s["emb"].run(None, {"input_ids": ids})[0]
    x = np.concatenate([cond_emb, emb], axis=1)
    b, L, _ = x.shape
    pkv = {i.name: np.zeros([b, NUM_KV_HEADS, 0, HEAD_DIM], dtype=np.float32)
           for i in s["lm"].get_inputs() if "past_key_values" in i.name}
    mask = np.ones((b, L), dtype=np.int64)
    pos = np.arange(L, dtype=np.int64)[None, :]
    gen = [START]
    for _ in range(max_new):
        logits, *present = s["lm"].run(None, dict(inputs_embeds=x, attention_mask=mask, position_ids=pos, **pkv))
        nxt = sample(logits[0, -1], np.array(gen), rng)
        gen.append(nxt)
        if nxt == STOP:
            break
        x = s["emb"].run(None, {"input_ids": np.array([[nxt]], dtype=np.int64)})[0]
        mask = np.concatenate([mask, np.ones((b, 1), dtype=np.int64)], axis=1)
        pos = pos[:, -1:] + 1
        for j, k in enumerate(pkv):
            pkv[k] = present[j]
    sp = np.array([gen[1:-1] if gen[-1] == STOP else gen[1:]], dtype=np.int64)
    sp = np.concatenate([prompt_tok, sp, np.full((1, 3), SIL, dtype=np.int64)], axis=1)
    wav = s["dec"].run(None, dict(speech_tokens=sp, speaker_embeddings=spk_emb, speaker_features=spk_feat))[0].squeeze(0)
    return wav.astype(np.float32)

_w = {}

def hear(wav, sr=SR):
    from faster_whisper import WhisperModel
    if "m" not in _w:
        _w["m"] = WhisperModel("/home/claude/voice/models/whisper-base.en", device="cpu", compute_type="int8", cpu_threads=2)
    a = resample_poly(wav, 16000 // 8000, sr // 8000).astype(np.float32) if sr != 16000 else wav
    segs, _ = _w["m"].transcribe(a, language="en", word_timestamps=True, beam_size=5)
    words = [(w.word.strip(), w.start, w.end) for sg in segs for w in sg.words]
    return words

# homophones Whisper base.en writes for correctly spoken names
ALIAS = {"clod": "claude", "claud": "claude", "clawed": "claude"}
NUM = {"21": "twenty one", "2048": "twenty forty eight", "896": "eight ninety six", "2000": "two thousand", "4096": "forty ninety six"}

def norm(t):
    t = t.lower().replace("-", " ").replace("’", "'")
    t = re.sub(r"(\d)[, ](\d{3})\b", r"\1\2", t)
    t = re.sub(r"[^a-z0-9' ]+", " ", t)
    out = []
    for w in t.split():
        w = ALIAS.get(w, w)
        out += NUM.get(w, w).split()
    s = " ".join(out)
    s = re.sub(r"\br s a\b", "rsa", s)
    s = re.sub(r"\ba i\b", "ai", s)
    return s


def trim(wav, thr=0.01, pad=0.06):
    a = np.abs(wav)
    win = int(0.01 * SR)
    env = np.convolve(a, np.ones(win) / win, mode="same")
    nz = np.where(env > thr)[0]
    if len(nz) == 0:
        return wav
    s0 = max(0, nz[0] - int(pad * SR)); s1 = min(len(wav), nz[-1] + int(pad * SR))
    return wav[s0:s1]


def seed_for(text, n=0):
    return int(hashlib.sha256(f"{text}#{n}".encode()).hexdigest()[:8], 16)


if __name__ == "__main__":
    script = json.load(open(sys.argv[1]))
    ref = sys.argv[2]
    outdir = sys.argv[3]
    only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
    report = {}
    for line in script["lines"]:
        if only and line["id"] not in only:
            continue
        target = norm(line["check"] if "check" in line else line["text"])
        best = None
        for take in range(5):
            t0 = time.time()
            wav = trim(say(line["text"], ref, seed_for(line["text"], take)))
            words = hear(wav)
            got = norm(" ".join(w for w, _, _ in words))
            ok = got == target
            print(f"[{line['id']}] take {take} {len(wav)/SR:.2f}s ({time.time()-t0:.0f}s) {'OK' if ok else 'MISS'}: {got}", flush=True)
            if best is None or ok:
                best = (wav, words, ok, take)
            if ok:
                break
        wav, words, ok, take = best
        sf.write(f"{outdir}/{line['id']}.wav", wav, SR)
        report[line["id"]] = {"ok": ok, "take": take, "dur": len(wav) / SR,
                               "words": [[w, round(a, 3), round(b, 3)] for w, a, b in words]}
        json.dump(report, open(f"{outdir}/report_{'_'.join(sorted(only)) if only else 'all'}.json", "w"), indent=1)
