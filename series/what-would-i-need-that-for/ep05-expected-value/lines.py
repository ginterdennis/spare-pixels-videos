"""Episode 5 "What would I ever need expected value for?" (first episode on the 10 Dec formula: the hook "What would I ever
need X for? EVERY TIME YOU Y", two teen examples, the realistic one taken further into a buy/skip decision, one adult-life
beat, a clear takeaway). Script approved by the user on 10 Dec 2026; lines put into full sentences per
claude/narration-rules.md (no colon setups, no stacked questions).

Facts (checked 10 Dec 2026):
- Powerball: $2 a play; jackpot odds 1 in 292,201,338 (powerball.com prize chart). Prize x odds for the 8 smaller
  prizes adds up to ~32 cents (computed from the official table; Big Think gets $0.32 too). The jackpot's share is
  left out on purpose (it depends on the jackpot size, cash option, taxes and split winners).
- Extended warranties on electronics cost 24% of the product's price on average (Kellogg Insight, Northwestern study).
- Stores typically keep 50-70% of what they take in for warranties (Consumers' Checkbook; AARP quotes it).
- Consumer Reports names laptops as a possible exception (expensive, fragile, hard to repair).
- The ten-plans example is illustrative ("even if one thing breaks"), not a measured failure rate.
"""
NARRATOR = "ethan"

LINES = [
    ("hook", "What would I ever need expected value for?"),
    ("answer", "Every time you check out."),
    ("lotto", "A two-dollar Powerball ticket's smaller prizes, times their odds, give it an expected value of about 32 "
              "cents, and the jackpot is a one in 292 million shot."),
    ("plan1", "Now the store offers you an insurance plan on your 1,000 dollar laptop for about 25 percent of the "
              "price, which is 250 dollars."),
    ("plan2", "The plan's expected value is the chance your laptop breaks times what the repair costs. Stores set the "
              "price so they still keep at least half of what you pay, which means the plan's expected value is 125 "
              "dollars or less. So you pay 250 dollars for something worth 125 dollars on average."),
    ("never", "Does that mean you should never buy one?"),
    ("buy", "If your laptop breaks in the middle of the semester and you can't afford a new one, the plan is worth "
            "it. Expected value only tells you the average, and here one bad break would be a disaster."),
    ("skip", "But for 40 dollar earbuds, trust the expected value and skip the 10 dollar plan. Skip ten plans like "
             "that and you keep 100 dollars, and even if one thing breaks and costs 40 dollars, that's annoying, but "
             "you're still 60 dollars ahead. That's being your own insurance company."),
    ("adult", "As an adult, it's the same math with bigger numbers, like a car warranty, rental car insurance, or "
              "your insurance deductible."),
    ("close", "So next time, ask yourself if you could replace it tomorrow. If you can, skip the plan, and if you "
              "can't, buy it."),
]
