# 053 "Is your bank's lock broken?" (RSA rumor, "What if it's true?")

Made in a chat session with the user on Tue 1 Dec 2026, outside the growth loop. Current-affairs explainer, Neon Eclipse look, A+ voice, 58.7 s.

**Story:** a rumor (late Nov 2026) says an AI lab cracked RSA-2048; Germany's BSI said it was reviewing the claims (Reuters, 11/30). The video marks it UNCONFIRMED, explains RSA in plain words (multiplying primes is easy, factoring a 617-digit number would take one normal computer longer than the age of the universe, a rough estimate), then asks "what if it's true?": fake bank websites that still show the padlock, fake signed updates, fake emails that pass security checks, old recorded messages opened. The fix: quantum-safe locks (ML-KEM, ML-DSA), NIST retires RSA by 2035. Ends on "Nobody has shown that. But the next rumor will sound just like this." and loops into frame 0. It never claims RSA is broken (user: "don't claim that it was broken").

**Facts (checked 1 Dec 2026):** BSI reviewing claims (Futurism citing Reuters); no public proof; Anthropic's Nov 30 papers were about lattice cryptography and need a quantum computer that doesn't exist (SecurityWeek, CIRG initial assessment, "galactic"); 63 of 95 Chrome root certificates use RSA (piszczek.pl "What to Do If RSA Is Broken"); NIST IR 8547: RSA deprecated after 2030, disallowed after 2035.

**Build:** Remotion 4.0.545 (`src/`), narration with `voice.py` (Chatterbox-Turbo ONNX + Whisper check, same settings as kit/voice.py), `tools/build_timing.py` (timeline + captions from Whisper word times), `tools/score.py` (music bed, a whole number of bars for the loop, effects, ducking), `tools/render.sh` (render, BT.709 conversion, mux at 48 kHz, -14 LUFS). Checks: brandcheck all PASS (icon 0.99, loop diff 0.9), hookcheck all PASS (5 words, motion 4.7/4.5/10.5, peak -5.1 dB, reveal 2.6 s, contrast 47).

**AI label:** off (`isAiGenerated: false`) on the user's explicit call for this video (1 Dec: "I don't want to turn on the AI label just because the narrator is an AI voice"). The repo rule for other voiced videos is unchanged.

**Never post:** a second version with the user's own voice exists only in that chat session; the user said it must not be uploaded.
