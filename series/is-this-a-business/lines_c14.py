"""Case 14 "Holiday pet visits" (076), US-first, a December problem people anywhere know (everyone leaves town for the
holidays and somebody has to feed the pets), built like 022/059/065: a PETS TO FEED counter from frame 0 that keeps
climbing (1 > 2 > 7), stamp + new shot at 1.4 s (A9), a new shot every 2-3 s, word-by-word captions (A8), HIS PAY in
the last ~3 s, then a seamless loop (no ask line). Action A14 (10 Dec report): a short script (6 lines, target <= 25 s
with Adrian's own pacing), untouched takes, ~0.4 s between sentences.
Facts (checked 10 Dec 2026):
- Rover, "Cat Sitting Prices" (US national averages, Rover sitter data Sept 2025, page updated Sep 23, 2026):
  drop-in visit $22 a visit (house sitting $58.33 a night, boarding $44.97 a night).
- HomeGuide, "How Much Does A Pet Sitter Cost?": pet sitters average $25 per 30-minute visit; most charge an extra
  $5 on holidays (so about $30 a holiday visit).
- Care.com, "How much should I charge for cat sitting?" (Aug 12, 2026): national average $16.43 for a one-hour visit;
  rates tend to rise over the holidays because demand is higher.
- AAA year-end holiday travel forecast (Dec 2025): a record 122.4 million Americans expected to travel 50+ miles from
  home between Dec 20 and Jan 1 (109.5 million by car, 8.03 million by air). Caption context only.
Story/fiction: the favor for 4B, the 7 pets in 7 apartments (cat, dog, parrot, black cat, fish, bunny, turtle),
twice a day = 14 visits a day, the photos every hour, 10 days (Dec 22 to Jan 1), Jonas's $15 a visit,
140 visits = $2,100."""
NARRATOR = "adrian"
GAP1, GAP2 = 0.2, 0.2          # cut after a line, next line after the cut (0.4 s between sentences)
LINES = [
    ("hook", "How one favor became 7 pets."),
    ("knock", "Then the whole building knocked, because everyone was leaving town."),
    ("visits", "Feeding each pet twice a day meant 14 visits a day."),
    ("photos", "And the owners wanted photos every hour."),
    ("idea", "So now Jonas sells feeding visits for 15 dollars each."),
    ("pay", "For 10 days, that's 2,100 dollars."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("$15", "$2,100" are one word).
CHUNKS = {
    "knock": [3, 2, 2, 3],     # Then the whole | building knocked | because everyone | was leaving town
    "visits": [3, 3, 3, 2],    # Feeding each pet | twice a day | meant 14 visits | a day
    "photos": [3, 2, 2],       # And the owners | wanted photos | every hour
    "idea": [3, 1, 2, 3],      # So now Jonas | sells | feeding visits | for $15 each
    "pay": [3, 2],             # For 10 days | that's $2,100
}
