# 075 "Where is Chicago's snow?" (daily current-affairs explainer, made 10 Dec 2026 for Fri 11 Dec)

WEATHER/CLIMATE (science), voice Fish **ethan** (untouched takes, no tightening, no tempo-up), 36.2 s, word-by-word
captions (A8), stakes beat at 1.45 s (A9). Planned: TikTok Fri 11 Dec 12:55 Berlin, IG 13:25, YouTube later
(categoryId 28).

## Style: newspaper weather page (first explainer since the neon look was halted)
**Why:** brand/README.md's table puts "energy, weather, climate data" on "bold flat infographic colour, newspaper weather
page". A record-weather story is exactly what a US newspaper's weather page covers (the almanac box, the "first snowfall"
chart, the national weather map with a jet stream ribbon, a cold front with triangles, "L" lows, a rain cloud icon), so
the explanation can be told in that page's own visual language. Nothing about it reads as AI content: newsprint paper
with grain and halftone dots, flat printed inks (ink black, weather blue, warm orange, stamp red, grass green), 4-6 px
ink outlines, rubber stamps, condensed headline type. No glow, gradients or space look.
- Type: **Oswald Bold** (condensed headlines, numbers, stamps) + **Libre Franklin** Black/ExtraBold/Bold (Franklin
  Gothic-style kickers and labels), both SIL OFL, added to `kit/fonts` today (licence noted in `kit/fonts/README.md`).
  Captions: Inter Black on a white "clipping" label with an ink border and offset shadow; the spoken word in weather
  blue with an underline.
- Maps: Natural Earth 1:110m country outlines (public domain; the copy inside the geopandas 0.14.4 wheel) via `geo.py`
  -> `geo.json`, Mercator, Pacific-centred; the Great Lakes are hand-drawn approximations.
- Channel icon: `brand.watermark` (dark disc) top right on every frame.
- Baseline to beat (neon explainers): hold3 27-42 %, hold10 8-21 %.

## News peg and why this story
Chicago (O'Hare) passed its **latest first snowflake on record** on **Sun Dec 6, 2026** (old record: first trace on
Dec 5, 1999); as of Dec 9 there was still no measurable snow, and the last snow was on Mar 18, 2026. NWS and NOAA name
the cause: a very strong El Nino ("already rivals the strongest events", NOAA CPC Dec 10). Picked because it is fresh
(Dec 6-10), US-first but readable anywhere (a famous snowy city with no snow), not space, not AI, not politics, and it
has a running number (DAYS WITHOUT SNOW) plus an everyday example (a bathtub) for the mechanism.
Looked at and not used: EIA STEO record US power demand (Dec 8-9; driven by AI data centres, so AI would be the theme),
the 2026 physics Nobel (IceCube neutrinos, ceremony Dec 10; space-adjacent after 4 recent space stories), Powerball
(search results were 2025), gold (no record this week), NordPass passwords (Nov 18-19, too old), dinosaur
"steak-knife" teeth and the 1965 snake (weaker numbers), the Dec 1-5 storm complex (deaths, older), UK gas prices
(not US), oil/gas items (tied to a war in the Gulf region: politics).

## Facts (checked 10 Dec 2026)
- **Latest first trace (snowflake) on record: Dec 5, 1999; normal first trace Oct 31; latest first measurable
  (0.1 in) Dec 28, 2021; records 1886-present.** Primary: NWS Chicago snow climatology,
  https://www.weather.gov/lot/snowclimatology . NWS Chicago fall 2026 summary: 0.0 in of snow Sep-Nov ("No snow
  reported during the fall season"); snowfall period of record from 1884; 2nd warmest fall:
  https://www.weather.gov/lot/NovemberFall2026
- **Record broken Sun Dec 6, 2026; "No one in Chicago has ever seen it go this late without snow" (NWS meteorologist
  Kevin Doom); "Super El Nino"; December on track for 6th warmest.** Chicago Sun-Times, Dec 6, 2026:
  https://chicago.suntimes.com/weather/2026/12/06/chicago-no-snow-record-super-el-nino-weather
- **Still no measurable snow as of Dec 9; snowfall tracked since the 1880s, longer wait than any year; last snow at
  O'Hare Mar 18, 2026; forecast: Thu Dec 10 mostly rain with a chance of a few flakes, Sun-Mon Dec 13-14 a storm just
  south.** Chicago Sun-Times, Dec 9, 2026:
  https://chicago.suntimes.com/weather/2026/12/09/what-to-know-chicago-record-for-latest-snowfall-over-140-years
  Second source for Mar 18 and the record dates: NBC Chicago, Nov 30, 2026 ("The last snow observed in Chicago was
  on March 18, 2026"; latest first trace Dec 5, 1999; measurable = 0.1 in):
  https://www.nbcchicago.com/news/local/chicago-likely-headed-toward-its-latest-first-snowfall-on-record/4022884/
  -> **263 days** from Mar 18 to Dec 6 (computed). "140 winters on record, 1886-2025" = NWS period of record.
- **Mechanism.** NOAA, "Understanding El Nino": "As the trade winds weaken and the warm tropical Pacific Ocean water
  sloshes to the east"; "A strong El Nino will shift the Pacific jet stream"; "Warmer and drier than average conditions
  are typical for the northern tier of the U.S. to the Great Lakes." https://www.noaa.gov/understanding-el-nino
  NWS Jackson, "El Nino and La Nina": a strong jet stream and storm track across the southern US, "a reduced northerly
  flow of cold air from Canada to the United States", "a milder than normal winter across the northern states".
  https://weather.gov/jan/el_nino_and_la_nina
  Yahoo/AccuWeather, Dec 10, 2026: El Nino pushes the jet stream south; NOAA researchers call El Nino "the great
  snowfall suppressor over most of North America":
  https://www.yahoo.com/news/weather-news/articles/historic-el-ni-o-nears-141748190.html
- **Nino-3.4 = +2.3 C (+4.1 F) in November; "rivals the strongest events"; very strong (>= +2.0 C) 96 % likely
  Nov-Jan; historic (>= +2.5 C) now ~25 %.** NOAA CPC ENSO discussion of Dec 10, 2026, as reported by The Watchers
  (https://watchers.news/2026/12/10/noaa-lowers-chance-of-historic-strength-el-nino-to-25-but-very-strong-event-remains-likely/)
  and SnowBrains (https://snowbrains.com/noaa-el-nino-update-december-2026/). The CPC page itself (cpc.ncep.noaa.gov)
  is not reachable from this box; earlier CPC primaries agree on the size: +2.1 C for September (discussion of
  Oct 8) and a weekly +2.5 C (CPC slides of Oct 26). WMO, Dec 3, 2026: strongest El Nino since modern datasets began
  in 1950; lasts at least to March 2027: https://wmo.int/media/news/record-breaking-el-nino-set-continue-until-least-march-2027
  -> voice "4 degrees warmer than normal", screen "+4°F", "one of the strongest El Ninos ever measured (since 1950)".
- **The strip:** Nino-3.4 = 5N-5S, 170W-120W (NCAR Climate Data Guide,
  https://climatedataguide.ucar.edu/climate-data/nino-sst-indices-nino-12-3-34-4-oni-and-tni), i.e. 50 degrees of
  longitude at the equator = about 3,460 miles (computed) -> "ABOUT 3,500 MILES WIDE", wider than the lower 48 (about
  2,800 miles coast to coast). The US silhouette laid on the strip is drawn to true scale (sinusoidal: each parallel
  shrunk by cos(latitude), same px per mile as the strip).
- **Our choices / not data:** the bathtub is our analogy; the cross-section, the warm layer, the storm cloud and the
  wind streaks are schematic; the jet stream tracks, the cold-air blob and the cold front are illustrative positions
  (no real analysis of a given day); the "140 winters" grid is one flake per winter, not first-snow dates. The DAYS
  WITHOUT SNOW counter's race on frame 0 (214 -> 263) is illustrative; only 263 (Mar 18 -> Dec 6) is data.
  The plow and the skyline are generic drawings (no city logos, no real buildings named).

## Script (Fish ethan, untouched takes; ~0.4 s between sentences; the last line runs into the first)
| key | line | starts |
|---|---|---|
| hook | Where is Chicago's snow? | 0.00 |
| record | In 140 years of records, the first snowflake has never come this late. | 1.66 |
| bath | Blow across a bathtub, and the warm water piles up at the far end. | 7.06 |
| pacific | The trade winds do that to the Pacific, but this year they weakened, so the warm water sloshed back toward America. | 11.38 |
| jet | That bent the jet stream south, so the cold air stayed up in Canada. | 18.09 |
| answer | So the reason Chicago has no snow is a strip of ocean, wider than the whole United States, running 4 degrees warmer than normal. | 22.42 |
| loop | It is one of the strongest El Niños ever measured, and the snowplows are still waiting. | 30.82 |

## Shots (every visual on its Whisper word time, `timing.A`)
- 0.00 frame 0: a rainy Chicago street, an orange city snowplow with its blade raised rolling on wet asphalt (wheels,
  beacon, spray, rain, puddle ripples, scrolling lane dashes), skyline behind; hook "WHERE IS / CHICAGO'S SNOW?" on a
  white headline panel (SNOW? in blue, underlined); almanac box CHICAGO: DAYS WITHOUT SNOW racing 214 -> 263.
- 1.45 stakes beat: hard cut to the newspaper page "CHICAGO'S FIRST SNOWFLAKE", the counter lands on 263 "ON DEC 6",
  red RECORD stamp, sound hit; 140 winters fill in as blue flakes ("140 WINTERS ON RECORD, 1886-2025"), an empty red
  "2026: NONE" slot; 4.1 a date ruler (OCT 1 - DEC 15): NORMAL OCT 31, OLD RECORD DEC 5, 1999 flag; the 2026 pin slides
  past it on "never", the flag tips, NEVER THIS LATE stamp.
- 6.94 bathtub (claw-foot tub cutaway, warm orange layer over cool blue water), YOUR BREATH streaks; on "piles" the
  surface tilts and the warm layer piles up at the far end.
- 11.26 the tub widens into the Pacific cross-section (ASIA, AUSTRALIA / SOUTH AMERICA, seabed), TRADE WINDS; on
  "weakened" the streaks fade (TRADE WINDS: WEAK), on "sloshed" the warm layer and a rain cloud slide east.
- 17.97 national weather map: the jet stream ribbon (dashes flowing) bends from its NORMAL northern track to the south,
  L lows + STORMS GO SOUTH; COLD AIR mass held behind a cold front at the border, STAYS IN CANADA; Chicago with a rain
  cloud.
- 22.30 zoom out to the Pacific; Chicago pulses; on "strip" the Nino-3.4 box fills orange with a dashed tie to Chicago;
  on "wider" the camera closes in and the lower 48 (true scale) slides onto the strip (THE WHOLE US, TO SCALE / ABOUT
  3,500 MILES WIDE); on "four" a +4°F WARMER THAN NORMAL panel.
- 30.70 headline panel WEATHER EXTRA / EL NIÑO / ONE OF THE STRONGEST / EVER MEASURED (SINCE 1950).
- 33.9 cut back to the street and the waiting plow; 35.37 the hook panel returns, the counter rewinds 263 -> 214;
  36.22 = frame 0.
- Captions: none during the hook line and none in the last 0.5 s (loop seam).

## Sound
Light weather-report bed (F Dm Gm C, walking bass, plucks, brushes), 16 bars tiling the length; rain + idle rumble
under the street scene at both ends (across the seam); hook_sfx hit at 0 and boom/snare at 1.45; counter clicks; stamp
thuds; page-turn and wind whooshes; slosh; jet whoosh; riser + boom + bells on "4"; riser into frame 0.

## Build
```
python3 geo.py <naturalearth_lowres.shp>     # once -> geo.json (already here)
python3 words.py                             # Fish ethan takes (cached) -> words.json
python3 render.py stills                     # contact sheet stills.jpg
flock /tmp/claude-0/heavy.lock bash -c "python3 render.py part 0 2 & python3 render.py part 1 2 & wait"
python3 render.py concat 2 && python3 audio.py && bash mux.sh
```

## Result (10 Dec 2026)
- `videos/075-chicago-no-snow.mp4`: 36.23 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14.4 LUFS integrated.
- hookcheck `--hook "WHERE IS CHICAGO'S SNOW?" --reveal 1.45`: all PASS (4 words; motion 2.4/2.0/80.9; peak -3.2 dB;
  reveal 1.4 s; contrast 58). brandcheck: all PASS (icon 1.00, 0 of 4 frames neon, loop diff 2.2).
- narrate() printed `voice ethan`. Whisper heard every line as written; the last line's best take is heard as
  "El Nino's" for "El Niños" (same sound, kept).
- Length 36 s: over the 25-32 s aim because the causal chain (record > bathtub > trade winds > jet stream > the strip >
  El Nino) needs every line; judge it on hold10 and average watch.

## What this video tests
- The first non-neon explainer: newspaper weather page vs the neon explainers' 27-42 % hold3 / 8-21 % hold10.
- A record-weather news story with an everyday analogy (bathtub) and a running DAYS WITHOUT SNOW counter.
- Before posting: if Chicago got its first flakes on Thu Dec 10 or later, the facts on screen (record on Dec 6, 263
  days) still hold, but add "(the streak ended Dec X)" to the caption.
