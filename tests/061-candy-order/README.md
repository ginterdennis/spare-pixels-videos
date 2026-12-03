# 061 TREND #5 "Guess my candy order." (made 3 Dec 2026 for Sat 5 Dec 12:55 Berlin)

**Trend:** the "Go to color" candy game (Virlo, as of 3 Dec 2026: peaking, 47 videos, ~41.7M total views, first seen
9 Nov). Two players sit on either side of a divider with a row of colored candies and take turns guessing each
other's hidden order, told only how many are right.
**Our take (faceless, original):** a play-along logic game. Five candies are hidden under a lid. Four guesses drop in
one by one, each with feedback "N in the right spot" (0, 0, 2, 3). Then "LOCK IN YOUR ORDER" with a 5-4-3-2-1
countdown, and the lid lifts in the last 2.08 s to show the order. The guess rows pop away, the lid drops back and row
1 falls in again: the last frame is frame 0 (seamless loop).

**Variables tested (series TREND):** FORMAT = play-along logic game (a viewer task the whole way, the answer at the
very end); STYLE = clean 3D (new for the account: glossy inflated candies shaded from height fields, specular
highlights, contact shadows, debossed lid, grooved trays on a soft pastel table); no voice (music + a pop per candy,
a "nope" bonk per 0, chimes per right spot, countdown ticks); LENGTH 16.67 s. `isAiGenerated: false`.

## The puzzle (`python3 puzzle.py`)
Five candies, one of each: red heart (R), yellow star (Y), green ball (G), blue square (B), purple oval (P). Each
candy has its own shape as well as its own color, and the colors also differ in brightness, so color-blind viewers
can follow by shape. No letters or marks on any candy.

| Row | Guess | Feedback |
|---|---|---|
| 1 | red heart, yellow star, green ball, blue square, purple oval | 0 in the right spot |
| 2 | yellow star, red heart, blue square, purple oval, green ball | 0 in the right spot |
| 3 | yellow star, purple oval, red heart, blue square, green ball | 2 in the right spot |
| 4 | green ball, blue square, red heart, yellow star, purple oval | 3 in the right spot |

**Hidden order: green ball, purple oval, red heart, yellow star, blue square (G P R Y B).**

Solver output (brute force over all 120 orders + a logic-only solver that never guesses):
```
orders left after clues 1-1: 44
orders left after clues 1-2: 12
orders left after clues 1-3: 2  ['GPRYB', 'BPRGY']
orders left after clues 1-4: 1  ['GPRYB']
without clue 1: 2 orders fit (so clue 1 is needed)
without clue 2: 2 orders fit (so clue 2 is needed)
without clue 3: 2 orders fit (so clue 3 is needed)
without clue 4: 2 orders fit (so clue 4 is needed)
logic-only solver: GPRYB (unique, no guessing)
   spot 2 = purple oval  (clue 3: 2 right and only these are left)
   spot 3 = red heart  (clue 3: 2 right and only these are left)
   spot 1 = green ball  (clue 4: 3 right and only these are left)
   spot 4 = yellow star  (clue 4: 3 right and only these are left)
   spot 5 = blue square  (the only candy left for this spot)
```
The chain a viewer follows: rows 1 and 2 (both 0) rule out two candies per spot. In row 3 three of its five candies
are already ruled out, so the other two (purple oval in spot 2, red heart in spot 3) are the 2 right ones. In row 4
the blue square (spot 2 is purple) and the purple oval (row 1 said spot 5 is not purple) are wrong, so the other
three are the 3 right ones: green ball first, yellow star fourth. The blue square takes the last spot. Exactly one
order fits, and every clue is needed (without any one of them, two orders fit). How the puzzle was picked: a search
over clue sets with feedback 0 first (the stakes beat), unique, every clue needed, solvable by the logic-only solver;
0-1-2-3 had no logic-only solution, 0-0-2-3 did and still climbs (0, 0, 2, 3, then 5 on the reveal).

## Timeline (115.2 BPM, beat 0.521 s, 32 beats = 16.667 s = 500 frames)
0.00 frame 0: hook "GUESS MY CANDY ORDER." over the lid (five debossed "?") and row 1 already falling in (the heart
landed at -0.26, the star lands on 0.00, the ball is in the air), frame-0 hit | 2.34 stakes beat: row 1 "0 RIGHT SPOTS" +
"0 IN THE RIGHT SPOT" (does not answer) | 2.9-3.9 row 2 falls in | 4.43 "0" again | 5.0-6.0 row 3 | 6.51 "2" |
7.0-8.1 row 4 | 8.59 "3" | 9.38 "LOCK IN YOUR ORDER", countdown 5 4 3 2 1 (one per 1.04 s, the lid jiggles on each
tick) | **14.58 reveal**: the lid lifts, the five candies hop with chimes and sparkles, gold "5 RIGHT SPOTS",
"DID YOU GET IT?" | 15.63 guess candies pop away | 15.94-16.46 the lid drops back | 16.05 row 1 starts falling in
again = frame 0.

## Build
`python3 puzzle.py` > `python3 render.py stills` (contact sheet `stills.jpg`) > `render.py part 0 1` >
`render.py concat 1` > `python3 audio.py` > `bash mux.sh` > `videos/061-candy-order.mp4`.
About 0.1 s per frame on the 2-CPU box (skia; the candy sprites, lid, badges and the table are shaded once at start).
`v061.silent.mp4` is not kept (re-render to re-mux). `mux.sh` uses two-pass loudnorm (one pass gave -15.0 LUFS).

## Checks (final file `videos/061-candy-order.mp4`: 1080x1920, 30 fps, 500 frames, 16.667 s, H.264 + AAC 48 kHz, -14.3 LUFS, true peak -1.3 dBFS)
```
PASS  H1 hook <= 6 words             4 words
PASS  H2 motion in first second      mean |dLuma| 4.9, 4.4, 3.5
PASS  H3 sound hit at 0.0-0.25 s     peak -2.1 dB
PASS  H4 first payoff by 3.0 s       reveal 2.3 s
PASS  H6 frame 0 contrast            luma std 41
PASS  B2 icon: icon match 1.00 (min 0.55)
PASS  B4 loop: first vs last frame mean difference 1.3 (max 14)
```
(`hookcheck.py --hook "Guess my candy order." --reveal 2.34`, `brandcheck.py --style free`.) The seam measured in
the renderer: 0.48 mean difference between the last frame and frame 0, the same as a normal frame step.
Manual: H5 one question the whole video (the order), every clue only narrows it; H7 nothing to decode in 0-3 s;
H8 caption line 1 = the hook. No asks on screen or in the caption. Text inside x 90-930, y 330-1420. Music and
sounds are original (synthesized in `audio.py`).

## Caption (TikTok / Instagram)
```
Guess my candy order. 🍬
Each number says how many candies sit in the right spot. Our play-along take on the "go to color" candy game.
What order did you get? 👇
#puzzle #logicpuzzle #brainteaser #candy #candygame
```
YouTube title: `Guess My Candy Order: 4 Clues, Only One Answer` (category 24 Entertainment, puzzle).
TikTok title: `Guess my candy order`. thumbnailOffset 300 ms.
