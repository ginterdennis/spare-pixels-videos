# 078 "Where do shooting stars come from?" (daily current-affairs explainer, made 11 Dec 2026 for Sat 12 Dec)

SCIENCE (space), voice Fish **adrian** (untouched takes, no tightening, no tempo-up), 38.5 s, word-by-word captions,
stakes beat at 1.50 s. Planned: TikTok Sat Dec 12 12:55 Berlin, IG 13:25, YouTube Sun Dec 13 18:50 (categoryId 28).

## News peg and why this story
The Geminids, the strongest meteor shower of the year, peak the night of **Sun Dec 13 into Mon Dec 14, 2026**, and
this year the crescent Moon sets early (about 9 PM), so the sky is dark (NASA "Watch the Skies", Dec 8, updated Dec
10; EarthSky updated Dec 11). A Saturday preview gives a reason to watch today and works anywhere (US-first: local
times, miles). The surprise that makes it explainable: most showers come from comets, the Geminids come from a rock,
the asteroid 3200 Phaethon, which passes the Sun closer than Mercury. Not politics, not AI.
Looked at and not used: BepiColombo at Mercury, "super ice", soil valued at $325 trillion, potatoes in Moon soil
(older leads, see GROWTH.md); the 075 list.

## Style: vintage star-atlas print (no glow)
**Why:** brand/README.md puts space on "vintage star-atlas print / paper planetarium (no neon glow)". A meteor shower
is literally charted on star atlases, and the whole explanation (the radiant in Gemini, the yearly orbit, Phaethon's
orbit inside Mercury's) is what an old atlas plate or an astronomy primer draws. Cream rag paper with grain and foxed
edges, navy engraving ink, one vermilion accent, a hand-tinted blue/ochre wash, an engraved coordinate grid and a
ticked neatline border, stars as dots sized by brightness (the bright ones with the atlas "rays" symbol), meteors as
tapered ink strokes with a vermilion head, rubber stamps, specimen cards (FIG. 1 / FIG. 2), an atlas ribbon cartouche.
The opposite of the dark "AI space" look: the sky is paper, nothing glows.
- Type: **Liberation Serif Bold** (SIL OFL 1.1, system font, loaded by path in `render.py`, not added to kit/fonts)
  for the atlas titles and numbers; Oswald Bold for small engraved labels; Inter Black captions on a cream label, the
  spoken word in vermilion with an underline.
- Channel icon: `brand.watermark` top right on every frame.

## Facts (checked 11 Dec 2026)
- **Peak night Sun Dec 13 into Mon Dec 14; best around 2-3 AM local; ~50 an hour from clear dark skies, "closer to
  one a minute" at peak from truly dark skies; the waxing crescent Moon sets around 9 PM Sunday; active Dec 4-17;
  parent = asteroid 3200 Phaethon, "more than three miles wide", rock and metal, no ice.** Primary: NASA Watch the
  Skies, Dec 8, 2026: https://www.nasa.gov/blogs/watch-the-skies/2026/12/08/dark-skies-dazzling-streaks-your-guide-to-the-2026-geminids/
- **"Unlike most meteor showers which originate from comets, the Geminids originate from an asteroid: 3200
  Phaethon"; diameter 3.17 miles; 1.4-year orbit; "150 Geminids meteors can be seen per hour under perfect
  conditions"; 22 miles a second; "the bits and pieces ... that break off to form the Geminids".** Primary: NASA
  Science, Geminids: https://science.nasa.gov/solar-system/meteors-meteorites/geminids
  Also NASA, Dec 12, 2024 ("most meteor showers originate from comets"):
  https://www.nasa.gov/blogs/watch-the-skies/2024/12/12/its-an-asteroid-its-a-comet-its-the-geminids-meteor-shower
- **"Up to 120 an hour": zenithal hourly rate 120, "you might catch 120 Geminid meteors per hour" under a dark sky
  with no Moon; peak about 8 AM CST Dec 14, nights of Dec 13 and 14; Moon about 18% lit on Dec 13; Phaethon "gets
  very close to the sun, half of the distance of the innermost planet, Mercury".** EarthSky (updated Dec 11, 2026):
  https://earthsky.org/astronomy-essentials/everything-you-need-to-know-geminid-meteor-shower/
- **Closer to the Sun than Mercury (second source):** National Geographic: Phaethon "passes very close to the sun,
  within half the distance of Mercury" (astronomer Qicheng Zhang); it sheds "larger, tougher, and rockier debris than
  comets"; spin-up may have partially broken it apart:
  https://www.nationalgeographic.com/science/article/geminids-meteor-shower-phaethon-asteroid
- **How the pieces came off is not settled** (NASA 2026: shedding at each pass of the Sun, or a collision / fast spin
  a couple thousand years ago; both are being studied). The voice only says "pieces of it broke off along the way".
- **Our choices / not data:** "up to 120" is the perfect-sky rate (NASA even gives 150); from a dark site expect about
  one a minute, from a city far fewer (caption). The SHOOTING STARS AN HOUR gauge climbing 0 -> 120 over the video is
  illustrative (it fills to the max rate; it is not a count). The car-on-a-track is our analogy. The orbit diagram is
  to scale for the distances (Earth 1 AU, Mercury 0.39 AU, Phaethon 0.14-2.40 AU) but the rock, Sun and planets are
  drawn far too big and the Earth's position and crossing point are schematic. The Gemini stick figure, the star
  field and the radiant position are illustrative (not a real chart of a given night). The 3-mile figure is NASA's
  (3.17 miles).

## Script (Fish adrian, untouched takes; ~0.4 s between sentences; the last line runs into the first)
| key | line | starts |
|---|---|---|
| hook | Where do shooting stars come from? | 0.00 |
| sunday | On Sunday night, the Geminids will bring up to 120 shooting stars an hour. | 1.92 |
| road | Earth drives the same loop around the Sun every year, like a car on a track with gravel spilled on one curve. | 7.71 |
| grit | Every December we hit that curve, and each grain burns up in our air. | 15.37 |
| comet | Most trails like that are left by icy comets, but this one came from a rock. | 20.56 |
| answer | It is an asteroid called Phaethon that dives closer to the Sun than Mercury, and pieces of it broke off along the way. | 26.19 |
| loop | So every streak you see on Sunday is a crumb of that rock. | 34.09 |

## Shots (every visual on its Whisper word time, `timing.A`)
- 0.00 frame 0: the atlas sky filling the frame (grid, ecliptic, stars, Gemini, crescent Moon, hills with pines and a
  parked pickup), ink meteors streaking out of Gemini in every direction, slow periodic camera drift; hook panel
  "WHERE DO / SHOOTING STARS / COME FROM?" (SHOOTING STARS in vermilion, underlined); gauge SHOOTING STARS AN HOUR at 0
  and climbing.
- 1.50 stakes beat (cut + PEAK NIGHT stamp + hit): a tear-off calendar page DECEMBER 13 / SUNDAY NIGHT / MOON SETS
  ABOUT 9 PM over the sky.
- 3.16 cut to Gemini close-up: CASTOR, POLLUX, GEMINI, the radiant (red dashed target), a burst of meteors, ribbon
  THE GEMINIDS; on "120" the gauge's max mark turns to UP TO 120.
- 7.59 a loop road on the paper, 1 LOOP = 1 YEAR; the Sun appears in the middle on "Sun", a red car laps it on "car",
  GRAVEL spills on the right-hand curve on "gravel", red dashed ring on "curve"; sparks when the car crosses it.
- 15.25 the road thins into Earth's orbit, the car becomes Earth, the gravel becomes a grit trail; Earth reaches it
  on "curve"; DECEMBER stamp.
- 17.75 close-up of Earth's air (hatched wash band): GRIT grains fly in and each flares and burns up as a streak; AIR.
- 20.44 specimen cards: FIG. 1 COMET / ICE + DUST (MOST SHOWERS); FIG. 2 "?" on "this", turning into ROCK / NO ICE
  on "rock" (THE GEMINIDS).
- 26.07 orbit diagram: Sun, Mercury's orbit (dashed), Earth's orbit; Phaethon's dashed ellipse draws in on
  "asteroid", 3200 PHAETHON / ASTEROID, 3 MILES WIDE; the rock dives to perihelion on "Mercury", Mercury's orbit turns
  red, CLOSER THAN MERCURY stamp; on "pieces" crumbs spread along the whole orbit, the rock cracks on "broke", red ring
  where the trail meets Earth's orbit on "way".
- 33.97 back to the sky: one hero streak on "streak", A CRUMB OF PHAETHON on "crumb", the gauge lands on 120.
- 37.64 the hook panel returns, the gauge rewinds 120 -> 0; 38.53 = frame 0 (measured loop diff 1.8).
- Captions: none during the hook line and none in the last 0.5 s (loop seam).

## Sound
A quiet night-sky bed (Am F C G: soft pad, music-box bell arpeggio, slow bass, light kick/hats after the stakes),
bars tiling the length; hook_sfx hit at 0, snare + boom on PEAK NIGHT; soft whooshes for the streaks and cuts; gravel
clicks; DECEMBER thud; one whoosh + click per burning grain; boom on ROCK; riser into the dive past Mercury and a
thud on CLOSER THAN MERCURY; crumb clicks; bells on "crumb"; riser into frame 0.

## Build
```
python3 words.py                             # Fish adrian takes (cached) -> words.json
python3 render.py stills                     # contact sheet stills.jpg
flock /tmp/claude-0/heavy.lock bash -c "python3 render.py part 0 2 & python3 render.py part 1 2 & wait"
python3 render.py concat 2 && python3 audio.py && bash mux.sh
```

## Result (11 Dec 2026)
- `videos/078-geminids.mp4`: 38.53 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14.7 LUFS integrated.
- hookcheck `--hook "WHERE DO SHOOTING STARS COME FROM?" --reveal 1.5`: all PASS (6 words; motion 2.1/1.8/24.7;
  peak -3.5 dB; reveal 1.5 s; contrast 81). brandcheck: all PASS (icon 1.00, 0 of 4 frames neon, loop diff 1.8).
- narrate() printed `voice adrian`. Whisper heard every line as written on the first take (it spells Phaethon
  "faithan"; vo.py treats Phaeton/Faithon spellings as the same word).
- Length 38.5 s: over the 25-35 s aim; adrian reads slowly and the chain (date > orbit/road > burning grit > comet
  vs rock > Phaethon) needs every line. Judge on hold10 and average watch.

## What this video tests
- Style: vintage star-atlas print (first one) vs the neon space explainers (060/063: hold3 27-39%, hold10 8-15%).
- A timely "this weekend" sky preview with a running gauge from frame 0.
