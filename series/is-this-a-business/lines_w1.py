""""Worth paying for?" episode 1 (069): "Worth $100 to build a bike?" (Tue 8 Dec 2026, 20:25 Berlin; the payoff to
Business case 13, 065 "How one bike became 4 hours."). Series bible: series/worth-paying-for/README.md.
Style: paper ledger (the Business paper world with Jonas + the DIY receipt, the paper value ruler, price tags).
Lever: PRACTICE (named once, voice + screen). Measures, named once and kept in voice and on screen: "his cost",
"the shop's cost", "the price", "value created", "the break-even hour".

Facts (checked 6 Dec 2026, US sources):
- The price: US bike shops charge about $75-$120 to build a boxed bike: Aaron's Bicycle Repair (Seattle area,
  rideyourbike.com/bikeassembly.shtml) "Factory Assembly" $75 (mountain-type bars) / $100 (road bike); Smart Cycles
  (Norwalk, CT, smartcycles.com/bicycleassembly) "starting at $99"; UC San Diego Campus Bike & Skate "Service -
  Assemble Boxed Bike" $120. The video uses $100, the middle of that range.
- Time: BikeTips "How To Assemble A Bike in 6 Steps" (updated May 6, 2026): "typically takes 30-45 minutes for an
  experienced mechanic or 60-90 minutes for a beginner". The mechanic gets 45 minutes (the slow end, conservative).
- Her pay: BLS OEWS May 2025, Bicycle Repairers (49-3091): median $20.57 an hour ($42,780 a year) (O*NET OnLine
  49-3091.00 "Median wages (2025)", source BLS; wagedex.com/jobs/bicycle-repairers, May 2025). 45 min = about $15.
  (May 2023 page, bls.gov/oes/current/oes493091.htm stored copy: $18.42.)
- The shop's cost "about 40 dollars" = her pay ~$15 + a stated estimate of ~$25 for her share of the repair stand,
  tools, rent and insurance (our estimate, said with "about"; not a real shop's books).
- His time: BLS "Median weekly earnings were $1,204 in 2025" (The Economics Daily, Feb 27, 2026): full-time wage and
  salary workers, about $30 an hour over 40 hours. Said as an assumption ("if his time is worth 30 dollars an hour").
Story (fiction, Jonas's own numbers from case 13, never "typical"): he took 4 hours and the handlebars ended up
backwards. His cost 4 x $30 = $120; the shop's cost ~$40; value created ~$80; at $100 the shop gains ~$60 and Jonas
~$20. Break-even hour: $100 / 4 h = $25 an hour, so he should pay. Twist: someone who builds it right in an hour
(beginners: 60-90 min) has a break-even hour of $100, so doing it yourself is cheaper.
Not financial advice; no real business named in the video.
"""
NARRATOR = "ethan"             # GROWTH.md "Voice": the 20:25 slot on Tue 8 Dec = ethan
GAP1, GAP2 = 0.2, 0.2          # cut after a line, next line after the cut (0.4 s between sentences)
LINES = [
    ("hook", "Is it worth 100 dollars to build a bike?"),
    ("diy", "Jonas took 4 hours, so if his time is worth 30 dollars an hour, his cost was 120 dollars."),
    ("pro", "Practice lets a bike mechanic do it in about 45 minutes, so the shop's cost is about 40 dollars."),
    ("gap", "The 80 dollars between his cost and the shop's cost is value created, and the price splits it between them."),
    ("even", "His break-even hour is 25 dollars, so he should pay if his hour is worth more."),
    ("twist", "But if you can build it right in an hour, it's cheaper to do it yourself."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("$30", "break-even" are one word).
CHUNKS = {
    "diy": [2, 2, 2, 2, 3, 2, 2, 2],     # Jonas took | 4 hours | so if | his time | is worth $30 | an hour | his cost | was $120
    "pro": [2, 3, 3, 3, 2, 2, 3],        # Practice lets | a bike mechanic | do it in | about 45 minutes | so the | shop's cost | is about $40
    "gap": [3, 2, 2, 2, 3, 3, 2, 2],     # The $80 between | his cost | and the | shop's cost | is value created | and the price | splits it | between them
    "even": [3, 2, 2, 2, 3, 3],          # His break-even hour | is $25 | so he | should pay | if his hour | is worth more
    "twist": [3, 3, 1, 3, 2, 3, 1],      # But if you | can build it | right | in an hour | it's cheaper | to do it | yourself
}
