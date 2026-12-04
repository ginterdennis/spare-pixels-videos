# 064 TREND #6 "Which one falls?" (made 4 Dec 2026 for Sun 6 Dec 12:55 Berlin, IG 13:25)

## Trend research (US short-form, Dec 1-4 2026)
| Source | What is breaking out | Usable with code? |
|---|---|---|
| newengen "TikTok Trends: December 2026" (updated Dec 1), https://newengen.com/tiktok-trends/ | **Kung Fu Fighting Bottle Stack**: players take turns setting a bottle on a growing tower (on the beat, then a kung fu pose) "until it stands or topples"; the appeal is the suspense of whether it balances, the crash versions are the funniest. Also: "A Random Day In..." year recap, "Paid Me No Mind" overthinking, zombie outbreak survival stories (used in 052), Gossip Girl Thanksgiving, Chipmunks dance. | **Yes: picked.** A stack that grows until it falls needs no words, is physics (channel fit) and has one question with the answer at the very end. |
| Virlo, TikTok trends of December 2026 (as of Dec 4), https://virlo.ai/trends/2026-12 | Top 10 by videos: My Moon My Man montage (peaking, 3,660 videos), "In this town everybody goes out partying except me", piggyback flip, **0 to 100 percent loading transformation** (peaking, 893 videos, 79.9M views, top video 29.2M; creator activity falling: 0 new videos on Dec 3-4, https://virlo.ai/trends/0-to-100-percent-loading-transformation), Upside Down makeup transition. Still listed: Rock Paper Scissors Food Challenge, Wearing vs Styling (used in 058), Go to Color Candy Game (used in 061). | Mostly people/dance formats. The loading-bar idea is language-free but fading and built for makeovers. |
| SocialPilot, TikTok trends Dec 1-10 2026, https://www.socialpilot.co/blog/tiktok-trends& | Brr basket gifting, "decorate my salon with me" reveal, holiday-rush meme, "lunch in my city", "wait, let me wipe the lens" before/after reveal, Jingle Bell Rock Brazil team dance. | People and places; not a code format. |
| Know Your Meme, November 2026 meme of the month, https://knowyourmeme.com/editorials/see-the-winner-of-november-2026s-meme-of-the-month | Winner "Jupiter Incident 2011" (fake black-box tape lore), Snow Leopard Paws at You, Huss Huss Huss. | Lore/reaction memes; no fit. |

**Our take on the bottle stack (faceless, original):** a blueprint of a 12-brick tower that leans out over a table edge.
Real bricks drop into the plan one by one (each 3/4 in further out than the one below). A plumb line hangs from the
stack's center of mass; a readout shows how far it still is from the table edge (3.250" and counting down). Brick 9
holds by 0.250" (the stack rocks and hangs, a DETAIL bubble zooms in on the corner), brick 10 hangs above the stack
for two bars of heartbeat, drops, and tips it: the stack rolls off the corner and falls out of frame in the last second,
and brick 1 drops in again = frame 0.

## What this video tests (4 Dec report, action A10)
- **Language-free:** no voice; the only English on screen is the hook "WHICH ONE FALLS?" (3 words). Everything else is
  numbers (brick numbers, 8", .75", the countdown readout) and drawings. Understood with the sound off.
- **The payoff lands on the loop point:** the question runs the whole video. Brick 10 lands at 13.59 s, the readout
  turns red (-0.125"), "10" stamps into the answer box at **14.11 s (END - 0.89 s)**, the stack tumbles off at 14.3-14.9,
  the crash below the frame is the frame-0 hit, and the cut back to frame 0 restarts the question (054 lost three
  quarters of its remaining viewers when its payoff came 2.6 s before the end).
- **Length 15.0 s** (128 BPM x 32 beats = 450 frames).
- **New style: BLUEPRINT** (cyanotype paper on a dark desk, white drafting lines, 1-inch grid aligned to the table,
  dashed plan outlines with numbered bubbles, architect's tick-mark dimensions, 45-degree section hatch on the bricks,
  the center-of-mass symbol, a DETAIL magnifier bubble, red-pencil markup for the answer). Not used before (tried:
  whiteboard 052, flat rainbow sim 054, bold flat 055, chalkboard 058, clean 3D 061; neon = explainers, paper = Business).
- Series TREND, `isAiGenerated: false` (no voice, code-drawn).

## Facts and proof (`python3 plan.py`)
- Brick: US "Standard" brick, 8 in long x 2 1/4 in tall (Belden Brick dimensions guide: Standard 3-5/8 x 2-1/4 x 8 in,
  https://www.beldenbrick.com/resources/brick-dimensions-guide; the modular brick is 7-5/8 in, dimensions.com,
  https://www.dimensions.com/element/brick-standard-usa).
- Rule (statics of rigid blocks): a stack stands while the combined center of mass of everything above each support
  lies over that support (UCSB physics lecture demo "Stacked blocks",
  https://web.physics.ucsb.edu/~lecturedemonstrations/Composer/Pages/32.12.html; Wikipedia "Block-stacking problem",
  https://en.wikipedia.org/wiki/Block-stacking_problem).
- Geometry: brick k's center is at -4 + 0.75 k in from the table edge, so the center of mass of bricks 1..N is
  (8 - 0.75 (N + 1)) / 2 in inside the edge. Every support is checked (the table edge and each brick's edge):
```
N= 1: table margin +3.2500 in | tightest support: table (+3.2500 in)
N= 2: +2.8750   N= 3: +2.5000   N= 4: +2.1250   N= 5: +1.7500   N= 6: +1.3750
N= 7: +1.0000   N= 8: +0.6250   N= 9: +0.2500   N=10: -0.1250  (the table edge is always the tightest support)
first stack that falls: (10, 'table')
```
  So exactly one answer: bricks 1-9 stand, **brick 10 tips it** (the whole stack rolls off the table edge). A natural
  gut guess is 6: from brick 6 on, the top brick's middle already hangs past the edge, but the stack's center of mass
  does not cross the edge until brick 10.
- The fall is simulated, not drawn by hand: the 10-brick stack as one rigid body (I about the corner = 1,787 in^2 per
  brick mass) rotates about the table corner under gravity (386 in/s^2) from rest (+0.02 rad/s nudge from the landing):
  0.6 deg after 0.2 s, 4.5 deg after 0.5 s, 13 deg after 0.7 s; it slides off the corner at 0.98 s (52 deg, friction 0.55)
  and flies free; the bricks drift apart a little in the air. The small rocks after each landing are drawn below the
  tip angle of that stack (brick 9: 1.22 deg of a 1.41 deg limit).

## Timeline (128 BPM, beat 0.469 s)
0.00 frame 0: hook + answer box "?" + the 12-brick plan; brick 1 just landed (clack + frame-0 hit, which is also the
crash of the last loop's stack below the frame), brick 2 already hanging above, readout 3.250" | 0.94 brick 2 lands,
readout ticks to 2.875" (first change, hookcheck reveal) | 1.88, 2.81, 3.75 bricks 3-5 | 4.92 brick 6 (its top brick's
middle is past the edge: a scary rock + creak) | 6.09 brick 7 | 7.50 brick 8 | 9.14 brick 9: 0.250", the stack rocks and
hangs (creak, sub drop) | 10.08 DETAIL bubble on the corner (the plumb line a hair inside the edge) | 11.25 brick 10
appears and hangs; the music drops to a heartbeat; it creeps down a notch per beat (11.72-13.13) | 13.41 lets go |
13.59 lands: readout -0.125" red, plumb line past the edge | **14.11 "10" in the answer box (red pencil)** | 14.3-14.9 the
stack rolls off and falls out of frame, ghost 10 gets a red-pencil circle | 14.73-15.00 brick 1 drops in = frame 0.

Music (`audio.py`, original, synthesized): Am - F - C - G - Am - F, then an E heartbeat bar and an E tension bar into the
downbeat; every brick lands on a beat with a woody clack and the next note of a rising A minor line (brick 10 = F,
the wrong note), counter ticks after each landing, creaks on the scary rocks, a pencil scribble and a sting on the
answer, the crash wraps into the frame-0 hit.

## Build
`python3 plan.py` > `python3 render.py stills` (sheet in /tmp/claude-0/t064) > `flock /tmp/claude-0/heavy.lock python3
render.py part 0 1` > `render.py concat 1` > `python3 audio.py` > `flock /tmp/claude-0/heavy.lock bash mux.sh` >
`videos/064-which-one-falls.mp4`. About 20 s of CPU for the whole render (skia; the paper, grid, table and plan are
drawn once). The silent render is not kept.

## Checks (final file: 1080x1920, 30 fps, 450 frames, 15.0 s, H.264 + AAC 48 kHz, -14.8 LUFS, true peak -1.7 dBFS)
```
python3 kit/hookcheck.py videos/064-which-one-falls.mp4 --hook "Which one falls?" --reveal 0.94
PASS  H1 hook <= 6 words             3 words
PASS  H2 motion in first second      mean |dLuma| 3.3, 3.7, 2.3
PASS  H3 sound hit at 0.0-0.25 s     peak -2.7 dB
PASS  H4 first payoff by 3.0 s       reveal 0.9 s
PASS  H6 frame 0 contrast            luma std 36
python3 kit/brandcheck.py videos/064-which-one-falls.mp4 --style free
PASS  B2 icon: icon match 1.00 (min 0.55)
PASS  B4 loop: first vs last frame mean difference 2.7 (max 14)
```
Manual: H5 one question the whole video, every brick only narrows it; H7 nothing to decode in 0-3 s (the readout is a
number that counts down); H8 caption line 1 = the hook. No asks anywhere. Key content inside x 84-860, y 250-1470 (the
falling stack passes through the bottom UI zone on its way out). US units only (inches). Colors are never the only cue:
the answer is also the number, the sign, the pencil circle and the fall.

## Caption
```
Which one falls? 🧱
Standard 8-inch bricks, each one 3/4 inch further out than the one below. Real statics, no tricks.
Which number did you pick? 👇
#physics #satisfying #engineering #brainteaser #stackingchallenge
```
YouTube title: `Which Brick Makes the Tower Fall? Pick a Number Before It Tips` (category 24, a prediction game).
TikTok title: `Which one falls?`. thumbnailOffset 300 ms.
