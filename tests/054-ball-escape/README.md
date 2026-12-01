# 054 "Will the ball escape?" (TREND slot #2, made 1 Dec 2026 for Wed 2 Dec 12:55)

**Trend:** the "Will the ball escape?" ball-bouncing simulation (Know Your Meme "Will the Ball Escape? / Ball Bouncing
Brainrot": viral on YouTube Shorts since Nov 2023; single videos reached ~38 million and ~67 million views; still a
staple of faceless satisfying-physics feeds; BallEngine's July 2026 guide: most physics clips run 15-40 s, one open
question, a note on every collision, near misses before the payoff, a seamless loop).
**Our version:** one ball, 20 nested rings that rotate (alternating directions, varied speeds), each with one 46° gap.
Gravity, elastic walls, +2 % speed per bounce (capped). When the ball reaches the gap of the innermost intact ring,
that ring shatters. One question on screen the whole time ("WILL THE BALL ESCAPE?"), two running numbers (rings left,
a stopwatch), the answer at the end (ESCAPED! 15.8 SECONDS), then the rings rebuild into frame 0 (seamless loop).
**Variables tested:** FORMAT = satisfying physics simulation (no voice, an original melody note on every bounce),
STYLE = flat rainbow rings on black (no glow), LENGTH = 18.4 s (shorter than the 26-29 s videos that all stall at ~270).
No voice, so `isAiGenerated: false`.

## Build
`python3 sim.py 5` (plans the rings: each ring's speed and phase are chosen so its gap meets the ball on the first wall
hit after a target time, with no earlier hit on that ring inside the gap; the ball path is exact ballistic arcs between
the planned hits) > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` > `render.py concat 2` >
`python3 audio.py` > `bash mux.sh`.
Ring breaks: 2.01 s (first, the stakes beat), then faster (ring 14 goes 0.02 s after ring 13: a double break), ring 19
at 12.42 s, the LAST RING holds out with 6 bounces (one near miss 7° from the gap edge, a heartbeat in the music) and
breaks at 15.83 s.

## Checks
hookcheck all PASS (4 words, motion 8.5, peak -1.5 dB, reveal 2.0 s, contrast 64); brandcheck `--style free` PASS
(icon 1.00, loop diff 1.9); -14.7 LUFS, AAC 48 kHz. Music and melody are original (A minor pentatonic), no samples.
