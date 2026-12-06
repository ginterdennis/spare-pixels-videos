"""Episode 1 "Why would I need squares?" narration. Full, connected sentences (claude/narration-rules.md); the measure
is named BRAKING DISTANCE and keeps that name in the voice and on screen; the last line runs into the first (loop)."""
NARRATOR = "A+"   # "ethan" when the Fish key is available (series voice); A+ is the fallback

LINES = [
    ("hook", "Why would I ever need squares?"),
    ("stakes", "Because once you drive, a square decides if your car stops in time."),
    ("thirty", "At 30 miles an hour, a car's braking distance is about 45 feet."),
    ("sixty", "Double the speed to 60, and you'd guess 90 feet, but the braking distance is about 180."),
    ("why", "That's four times as far, because braking distance grows with the square of your speed."),
    ("energy", "Twice the speed packs four times the energy, and the brakes have to burn off all of it."),
    ("roads", "Road engineers use that same square to decide how far ahead you need to see around every curve."),
    ("verdict", "So you'll use squares every time you drive. Remember that the next time someone asks."),
]
