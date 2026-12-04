# 063 "Spot the black hole." (NEWS, daily current-affairs explainer, made 4 Dec 2026 for Sat 5 Dec)

SCIENCE tag, Neon Eclipse (`kit/brand.py`), voice A+ tightened +10 % (`vo.py`), 25.5 s, word-by-word captions
(4 Dec report action A8), stakes beat at 1.48 s (A9).
News peg: ESA's Gaia Data Release 4, out Wed Dec 2, 2026 (12:00 CET): nearly 2 billion stars tracked, 23 new dormant
("sleeping") black holes found because the stars circling them wobble; the closest known black hole, Gaia BH21, is
about 650 light-years away. A story that works anywhere (European mission, no US-only angle; A5), US units.
Question (V1, a viewer task): spot the black hole in the telescope view. Answer in the last ~3.7 s: the star that
circles nothing (ringed in sun-pink, the black hole drawn in at the centre of its circle), 650 light-years away.
Everyday example: spin a glow stick on a string in the dark: you can't see your hand, but the light keeps circling it.
Running number from frame 0: "STARS TRACKED BY GAIA" climbing from 61,000,000 to nearly 2 billion (lands on
1.95 billion on "billion", then keeps ticking toward 2,000,000,000).
Frame 0 = a big telescope lens (760 px wide) full of drifting, twinkling stars with a scan sweep; one star circles an
empty spot (top right of the lens). Seamless loop: "...So now you know how to" > "Spot the black hole."
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` (in parallel, under the
heavy lock) > `render.py concat 2` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 4 Dec 2026)
- **Release date, size:** ESA "Gaia unveils two-billion-star map of our galaxy and beyond" (Dec 2, 2026; data "from
  2 Dec 12:00 CET"): "1.5 trillion observations of 2.8 billion stars and other celestial objects", positions and
  motions of "nearly two billion stars in our galaxy", "gathered over 66 months" (Jul 25, 2014 to Jan 20, 2020),
  "more than 400 TB". https://www.esa.int/articles/about-us/directorates/science/gaia/gaia-unveils-two-billion-star-map-of-our-galaxy-and-beyond
  Same numbers: University of Cambridge, "Gaia unveils two-billion-star map...", published 2 December 2026,
  https://www.cam.ac.uk/stories/milky-way-map ; EarthSky (Kelly Kizer Whitt, Dec 3, 2026),
  https://earthsky.org/space/gaia-data-release-2-billion-stars-black-holes-planets/ ; CASRAI (2,793,009,568 sources,
  2,000,033,276 in gaia_source), https://casrai.org/news/esa-gaia-dr4-26-dormant-black-holes-two-billion-stars-2026
  Video: "this week", "nearly 2 billion stars".
- **23 new dormant black holes, found by the wobble:** ESA: "Until now, Gaia had spotted three dormant stellar-mass
  black holes. The new dataset adds 23 more, all more massive than five Suns"; "Gaia spotted these dark companions by
  watching how their enormous gravity impacts the stars orbiting them ... their tiny telltale periodic 'wobble'".
  ESA image caption "Gaia's new data release reveals 23 dormant black holes": "Not even light can escape ... so these
  mysterious objects cannot be observed directly."
  https://www.esa.int/media/about-us/directorates/science/gaia/gaia-s-new-data-release-reveals-23-dormant-black-holes
  ESA Cosmos "Gaia DR4: Black holes" (23 new + Gaia BH1-3 = 26): https://www.cosmos.esa.int/web/gaia/dr4-black-holes
  "Gives off no light" = dormant: not feeding on its partner, so no X-rays or glow (ESA; Nacionale).
- **Closest known black hole, about 650 light-years:** ESA: "the closest known one to Earth (still safely distant, at
  around 650 light-years away)"; Cambridge: same sentence; ESA Cosmos: Gaia BH21, 650 light-years (~200 pc), about
  10 solar masses, event horizon about 60 km, companion = a white dwarf; EarthSky: "about 650 light-years away".
- **10 Suns, 37 miles wide:** ESA Cosmos: about 10 solar masses, event horizon about 60 km. Nacionale (citing ESA):
  "about 10 times the Sun's mass", "about 60 kilometers (roughly 37 miles) across"
  (https://www.nacionale.com/en/articles/what-is-closest-black-hole-to-earth-gaia-bh21-650-light-years-gaia-dr4).
  Our physics check: Schwarzschild radius = 2.95 km per solar mass, so 10 Suns gives a 59 km (36.7 mile) wide
  event horizon. The video says "a ball 37 miles wide" and the screen adds "(ITS EVENT HORIZON)".
- **One Sun is 865,000 miles wide:** NASA Science "Sun: Facts": "Its diameter is about 865,000 miles (1.4 million
  kilometers)." https://science.nasa.gov/sun/facts/ (screen label only).
- **Old record 1,560 light-years (Gaia BH1):** EarthSky: the previous closest, Gaia BH1, is "some 1,560 light-years
  away"; Wikipedia "Gaia BH1": about 1,560 light-years (478 pc), found 2022 (https://en.wikipedia.org/wiki/Gaia_BH1).
  Screen label only.
- **Not confirmed / our choices:** The lens view, the galaxy map and the dot positions are drawings, not Gaia images or
  real black-hole positions; on screen the wobble is hugely exaggerated (a real Gaia wobble is a few thousandths of an
  arcsecond). The counter's pacing is illustrative (Gaia's survey ran 2014-2025; DR4 covers the first 66 months).
  The glow stick is an analogy: gravity, not a string, holds the star; strictly both circle a shared balance point
  that sits close to the much heavier black hole. "Sleeping" = ESA's "dormant".
- Space.com covered the release on Dec 2 ("Here's what 2.8 billion stars look like ..."); its page could not be
  fetched (permission timeout). Yahoo/AP-style syndication ("Scientists find the closest known black hole to Earth in
  new map") also failed to load. Neither is needed: ESA + Cambridge + EarthSky agree on every number used.
- No politics, no people, no logos or real UIs. ESA and Gaia named (voice: "Europe's Gaia telescope"). People quoted by
  ESA (Carole Mundell, Johannes Sahlmann, Anthony Brown, Antonella Vallenari) are caption credit only if used.

## Script (voice A+, +10 %, pauses <= 0.24 s; the last line runs into the first)
| key | line | starts |
|---|---|---|
| hook | Spot the black hole. | 0.00 |
| inv | It's invisible, because it gives off no light. | 1.36 |
| news | Yet this week, Europe's Gaia telescope found 23 new ones. | 3.78 |
| trick | Here's the trick. Spin a glow stick on a string in the dark. | 7.23 |
| hand | You can't see your hand, but the light keeps circling it. | 10.35 |
| stars | Gaia tracked nearly 2 billion stars and caught a few circling nothing. | 13.12 |
| close | The closest is 10 Suns, crushed into a ball 37 miles wide, | 16.99 |
| loop | about 650 light-years away. So now you know how to | 21.62 |

## Shots (every visual on its Whisper word time, `timing.A`)
- 0.00 frame 0: the lens full of stars (one circling an empty spot), hook "SPOT THE / BLACK HOLE." (4 words), SCIENCE
  tag, counter, horizon with the sun ring, icon top right. Sound hit at 0.00.
- 1.48 stakes beat (A9): punch-in on the lens, ring flash, "INVISIBLE." (on "invisible"); 2.90 "IT GIVES OFF NO LIGHT".
- 3.73 new shot: the Milky Way (tilted spiral), "US" marker; 4.02 pill "THIS WEEK: DEC 2"; 4.72 Gaia scanning;
  5.76 "23 NEW / SLEEPING BLACK HOLES", 23 dots pop around us (positions schematic).
- 7.18 new shot: a fist spinning a glow stick on a string, "HERE'S THE TRICK."; 8.29 "GLOW STICK ON A STRING";
  9.79 lights off: the hand fades, the light trail becomes a full ring; 10.97 "CAN'T SEE THE HAND." + dashed "?";
  12.15 "THE LIGHT CIRCLES IT." (ring pulse).
- 13.07 new shot: one star circling an empty point, Gaia's measured positions trail behind it; 14.32 "2 BILLION STARS"
  (counter pulse); 16.24 "A FEW CIRCLE NOTHING." + crosshair "NOTHING THERE?".
- 17.07 the black hole appears at the centre; 18.03 "10 SUNS" with 10 sun rings, "ONE SUN: 865,000 MILES WIDE";
  18.83 the rings are crushed into the hole; 19.67 "37 MILES / WIDE (ITS EVENT HORIZON)".
- 21.57 the answer: back to the frame-0 lens, zoomed on the star circling nothing (sun-pink ring, black hole drawn in,
  "THE STAR CIRCLING NOTHING"); 21.82 "650 LIGHT-YEARS", "CLOSEST BLACK HOLE EVER FOUND", "OLD RECORD: 1,560".
- 24.60 the zoom eases out and the hook returns; 25.50 = frame 0.
- Captions (A8): Inter Black, up to 90 px, 1-3 words per chunk, centred at y 1352 on a dark panel, the spoken word in
  cyan and 6 % larger; from Whisper word times of the final takes (`words.json`); none during the hook line (the hook
  is on screen) and none at the loop seam. Display fixes: Whisper's "sons" shown as SUNS, "two" as 2,
  "light years" as LIGHT-YEARS.

## Result (4 Dec 2026)
- `videos/063-closest-black-hole.mp4`: 25.50 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14.7 LUFS integrated.
- hookcheck `--hook "SPOT THE BLACK HOLE." --reveal 1.48`: all PASS (4 words; motion 6.3/5.2/24.8; peak -2.9 dB;
  reveal 1.5 s; contrast 45). brandcheck (neon): all PASS (border 0.01, icon 1.00, off-brand 0.0 %, loop diff 2.1).
- Whisper on the final mix hears every line as written ("10 suns" included).
- Voice note: "Suns" and "sons" sound the same; the close line used all 5 retakes and kept take 1 (heard as "sons",
  0.92). `vo.py` now aliases sons/suns for re-runs. Avoid homophones in lines (060 had braking/breaking).
