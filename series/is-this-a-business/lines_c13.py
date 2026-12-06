"""Case 13 "Gift assembly" (065), US-first, a December chore people anywhere know (the gift that says "some assembly
required"), built like 059: a TIME counter that keeps climbing, a new shot every 2-3 s, stamp + new shot at 1.4 s (A9),
word-by-word captions (A8), target <= 22 s, HIS PAY in the last ~3 s, then a seamless loop (no ask line).
Facts (checked 5 Dec 2026):
- Taskrabbit cost guide "How Much Does Furniture Assembly Cost?" (updated Dec 1, 2026): 1 item $50-$80, national
  average $34 an hour.
- Angi "How Much Does It Cost to Assemble Furniture? [2025 Data]": normal range $50-$150 a piece (crib $100-$250).
- US bike shops, building a boxed bike: UC San Diego Campus Bike & Skate $120; Smart Cycles (Norwalk, CT) from $99;
  Aaron's Bicycle Repair (Seattle area) basic factory assembly $75.
Story/fiction: 9 PM start, "30 minutes" on the box, the 84 parts, the wordless instructions, the missing screw,
the backwards handlebars at 1 AM, the 10 apartments (40 hours), Jonas's $40 a gift = $400.
v2 (6 Dec 2026, user): re-voiced with Fish "adrian" (narrator A/B test), untouched takes and ~0.4 s between
sentences (claude/narration-rules.md); the video gets as long as the script needs."""
NARRATOR = "adrian"
GAP1, GAP2 = 0.2, 0.2          # cut after a line, next line after the cut (0.4 s between sentences)
LINES = [
    ("hook", "How one bike became 4 hours."),
    ("parts", "The box said 30 minutes, but it had 84 parts."),
    ("pics", "The instructions had no words, just pictures."),
    ("screw", "At midnight, one screw was missing."),
    ("back", "By 1 AM, the handlebars were backwards."),
    ("block", "And every apartment had a box like this."),
    ("idea", "Now Jonas builds everyone's gifts for 40 dollars each."),
    ("pay", "For 10 gifts, that's 400 dollars."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("1 AM", "$40" are one word).
CHUNKS = {
    "parts": [3, 2, 3, 2],     # The box said | 30 minutes | but it had | 84 parts
    "pics": [2, 3, 2],         # The instructions | had no words | just pictures
    "screw": [2, 2, 2],        # At midnight | one screw | was missing
    "back": [3, 2, 2],         # By 1 AM | the handlebars | were backwards
    "block": [2, 1, 3, 2],     # And every | apartment | had a box | like this
    "idea": [2, 1, 2, 3],      # Now Jonas | builds | everyone's gifts | for $40 each
    "pay": [3, 2],             # For 10 gifts | that's $400
}
