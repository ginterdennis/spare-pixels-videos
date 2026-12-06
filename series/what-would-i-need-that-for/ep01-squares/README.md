# 068 "Why would I need squares?" (series "What would I need that for?" #1, made 6 Dec 2026 with the user)

First episode of the YouTube-only series (series README one folder up). Kid's question on a homework page > braking
distance at 30 vs 60 mph (4x, not 2x) > why (twice the speed = 4x the energy the brakes turn into heat) > zoom out
(road engineers' sight-distance rule uses the same square) > verdict stamp "YOU'LL USE IT: EVERY TIME YOU DRIVE" >
the last line runs into the first (seamless loop).
**Style:** homework notebook (`../notebook.py`: ruled + graph paper, blue ballpoint Kalam, red pen, highlighter).
**Voice:** ethan (Fish), 38.5 s, `videos/068-wwintf-squares-v2.mp4`. (v1 `videos/068-wwintf-squares.mp4` was voiced with A+ before the user added the Fish key; it never went out. `words_aplus.json` keeps its timing.)
**Checks (v2):** hookcheck all PASS (5 words, motion 2.2, peak -1.6 dB, reveal 2.4 s, contrast 43); brandcheck all PASS
(icon 1.00, no neon, loop diff 1.4); Whisper hears every line on the final mix.
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` > `render.py concat 2` >
`python3 audio.py` > `bash mux.sh`.

## Facts (checked 6 Dec 2026, US sources first)
- Braking distance at 30 mph about 45 ft and at 60 mph about 180 ft (dry pavement, after the brakes are applied):
  Automotive Fleet stopping-distance table (30 mph: 45 ft braking; 60 mph: 180 ft braking); Montana Office of Public
  Instruction driver-education fact sheet 4.1 ("A vehicle going 60 mph stops at 180 feet").
- Double the speed, 4x the braking distance (and 4x the impact): Georgia Department of Driver Services driver's manual
  2.6 "Controlling Speed" (20 > 40 mph: 4x; 20 > 60 mph: 9x). It is the v² in d = v² / (2a) at a constant deceleration;
  kinetic energy is ½mv², and friction brakes turn it into heat.
- At 60 mph the total stopping distance (with reaction time) is longer than a football field: Georgia DDS manual 2.6
  (caption only; the video talks about braking distance).
- Road design: AASHTO's Green Book braking distance d = 1.075 V² / a (ft, mph, a = 11.2 ft/s²) is part of the
  stopping sight distance that sets how far ahead a driver must be able to see on curves and crests (TxDOT Roadway
  Design Manual 4.11.1; FHWA: the design speed sets horizontal curve radius and sight distance).
- Drawings: the road, cars, ball, wheel and curve are doodles, not to scale beyond the feet ruler (5 px per foot).
