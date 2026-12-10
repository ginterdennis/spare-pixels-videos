""""Worth paying for?" episode 2 (077): "Worth $50 to plow your driveway?" (Sat 12 Dec 2026, 20:25 Berlin).
Series bible: series/worth-paying-for/README.md; facts + sources: series/worth-paying-for/ep02-snow-plow/README.md.
Style: paper ledger (a snowy suburban driveway at dawn in the Business paper world + the DIY receipt, the paper
value ruler, price tags). Lever: SCALE (named once, voice + screen). Verdict: DIY ("it depends": big storms -> pay).
Measures, named once and kept in voice and on screen: "your cost", "their cost", "the price", "value created",
"the break-even hour".

Facts (checked 10 Dec 2026, US sources):
- The price, $50 a push: eden.studio "How Much to Charge for Snow Plowing Driveways" (updated Oct 11, 2026):
  standard driveway $50-$75 a push (small $40-$60), up to 6 inches; deeper storms add $10-$30. HomeGuide
  snow removal cost: $30-$70 a visit ($30-$50 for an average driveway under 70 feet). Angi (updated Oct 15, 2026):
  single-car $40-$75, two-car $75-$125 a visit (driveway + walkway). Twin Cities plow services on Thumbtack
  (Apr 2026): $35-$40 a visit for a 1-3 car driveway.
- Shoveling time, 25 minutes: Low Technology Institute (Ohio) timed test "Clearing Snow: Snowblower, Snow Scoop, and
  Shovel": 4 inches of snow, shovel 25:00 for 875 sq ft (snowblower 14:01 for 813 sq ft, snow scoop 18:27).
- Your time: BLS "Median weekly earnings were $1,204 in 2025" (The Economics Daily, Feb 27, 2026), about $30 an
  hour over 40 hours; said as an assumption ("if your time is worth 30 dollars an hour"). 25 min = $12.50, "about 13".
- The plow, 15 minutes: eden.studio budgets "15 minutes per driveway including drive time" (10 for a small flat
  one); a driver handles 15-25 driveways a shift ("20 driveways a night" on screen). Truck plow operating cost
  $30-$40 an hour (worked example $35.67: depreciation $16.67, fuel $8, insurance $5, maintenance $6).
- The driver's pay: BLS OEWS 2025, landscaping and groundskeeping workers (37-3011), median $18.82 an hour
  (O*NET OnLine 37-3011.00, source BLS). 15 min = $4.71 ("$5").
- Their cost "about 14 dollars" = driver $4.71 + truck and plow 15 min x $35.67 = $8.92 -> $13.63 (our estimate
  built from the contractor guide; not any real company's books).
- Value created = your cost - their cost = about $0 (their cost is not below yours), so the price ($50) mostly
  buys convenience. Break-even hour: $50 / (25/60 h) = $120 an hour.
- Twist: Angi "Snow Shovel vs. Snow Blower" (updated Jul 9, 2026): a medium or large driveway "could take several
  hours using only a snow shovel"; eden.studio: deeper storms cost $10-$30 more. At ~$75 for 3 hours the break-even
  hour is ~$25, so for a big storm paying wins at $30 an hour (said without a number: "the plow is worth it").
Not financial advice; no real business named in the video.
"""
NARRATOR = "ethan"             # the 20:25 slot's voice (GROWTH.md "Voice"; brief of the 10 Dec run)
GAP1, GAP2 = 0.2, 0.2          # cut after a line, next line after the cut (0.4 s between sentences)
LINES = [
    ("hook", "Is it worth 50 dollars to plow your driveway?"),
    ("diy", "Shoveling takes about 25 minutes, so if your time is worth 30 dollars an hour, your cost is about 13 dollars."),
    ("pro", "Scale makes the plow fast, but with the drive between houses their cost is about the same, so there's almost no value created and the price buys convenience."),
    ("even", "Your break-even hour is 120 dollars, so pay only if your hour is worth more."),
    ("twist", "But a big storm can take hours to shovel, and then the plow is worth it."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("$30", "break-even" are one word).
CHUNKS = {
    "diy": [2, 2, 3, 3, 2, 2, 2, 3],          # Shoveling takes | about 25 | minutes so if | your time is | worth $30 | an hour | your cost | is about $13
    "pro": [2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2],   # Scale makes | the plow fast | but with | the drive | between houses | their cost | is about | the same | so there's | almost no | value created | and the price | buys convenience
    "even": [3, 2, 3, 3, 3],                   # Your break-even hour | is $120 | so pay only | if your hour | is worth more
    "twist": [3, 1, 3, 2, 2, 2, 3],            # But a big | storm | can take hours | to shovel | and then | the plow | is worth it
}
