# 055 "10,000 lights. Guess the bill." (TREND slot #3, made 1 Dec 2026 for Thu 3 Dec 12:55)

**Trend:** December's "It's time" reveal (newengen TikTok trends, page updated 1 Dec 2026: a plain wintry opening that
cuts to the festive reveal; "It's December... you know what that means"), turned into US-first energy maths with a
viewer task: guess the December light bill of a house with 10,000 old-style mini lights.
**Variables tested:** STYLE = bold flat colour (flat vector house, no outlines, no glow), HOOK = "guess the number"
viewer task with a money answer at the end; voiced (A+, `isAiGenerated: true`). Running numbers from frame 0: the
DECEMBER BILL meter ($0.00 > $135 > $25) and NIGHTS 0/31. New shot every ~3 s (house, stamp, one string, the grid of
100 strings, 40 old bulbs, the December calendar, the receipt, the LED house).
Seamless loop: "And that's just one house with" > "10,000 Christmas lights. Guess the bill."; the house goes dark in
the last 0.8 s and the lights come on in the same wave as on frame 0; the bill and nights reset to $0.00 and 0/31.

## Facts (checked 1 Dec 2026)
- A string of 100 incandescent (old-style) mini lights uses 40 W (EnergySage, updated Dec 15 2025; Christmas Lights Etc
  "How much power": "a 100-count string of incandescent mini lights runs at 40 watts").
- A string of 100 LED lights uses 5-10 W (EnergySage); Christmas Lights Etc: a 70-count 5 mm LED set ~4.8 W. We use 7.5 W
  per 100 (the middle of 5-10).
- US average residential electricity price: 18.17 cents/kWh in September 2026 (EIA Electric Power Monthly, "end use"
  update; up 0.7% from Sep 2025). The video says "about 18 cents".
- Maths: 10,000 bulbs = 100 strings x 40 W = 4,000 W = forty 100-watt bulbs. 6 h x 31 nights = 186 h; 4 kW x 186 h =
  744 kWh; x $0.1817 = $135.18. LED: 100 x 7.5 W = 750 W x 186 h = 139.5 kWh x $0.1817 = $25.35.
- Dec 1, 2026 is a Tuesday (calendar). The house, its 10,000 lights and the 6 hours a night are a made-up example.

## Build
`python3 words.py` (voice A+ via vo.py, Whisper word times > words.json) > `python3 render.py stills` >
`render.py part 0 2` + `part 1 2` > `render.py concat 2` > `python3 audio.py` > `bash mux.sh`.
