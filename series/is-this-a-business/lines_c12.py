"""Case 12 "Dead batteries" (062), US-first, a problem people anywhere know (cold mornings), target <= 22 s,
stamp at <= 1.5 s (A9), word-by-word captions (A8), payoff in the last ~3 s, no ask line (caption only).
Facts (checked 4 Dec 2026):
- AAA Automotive Research Center (via AAA Oregon/Idaho "Temperatures Are Dropping & So Is Your Car's Battery Power"):
  at 32 F a car battery loses about 35 percent of its strength, at 0 F about 60 percent; the engine may need up to
  twice the current to start.
- State Farm Simple Insights "How roadside assistance coverage may save you money": a jump-start without coverage
  costs about $50-$100 (towing $75-$200+, lockout $50-$150).
Story/fiction: the 2-hour wait, the 12 cars on his street, 8 AM, Jonas's $15 a car = $180 a morning."""
LINES = [
    ("hook", "How the cold killed 12 cars."),
    ("cold", "In this cold, a battery loses 60 percent of its power."),
    ("call", "Roadside help was 2 hours away."),
    ("next", "Then his neighbor's car died too, and the next one."),
    ("all", "By 8 AM, 12 cars on his street were dead."),
    ("idea", "So Jonas bought a jump starter and went car to car."),
    ("pay", "At 15 dollars a car, that's 180 dollars a morning."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("60%", "8 AM", "$15" are one word)
CHUNKS = {
    "cold": [3, 3, 1, 3],      # In this cold | a battery loses | 60% | of its power
    "call": [2, 3, 1],         # Roadside help | was 2 hours | away
    "next": [1, 2, 3, 2, 2],   # Then | his neighbor's | car died too | and the | next one
    "all": [3, 2, 3, 2],       # By 8 AM | 12 cars | on his street | were dead
    "idea": [3, 3, 2, 3],      # So Jonas bought | a jump starter | and went | car to car
    "pay": [2, 2, 2, 2],       # At $15 | a car | that's $180 | a morning
}
