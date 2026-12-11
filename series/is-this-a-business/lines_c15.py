"""Case 15 "Holiday shipping" (079), US-first, a December problem every American knows (the post office line out the
door in the busiest shipping week of the year), built like 022/059/065/076: a TIME IN LINE counter from frame 0 that
keeps climbing (0h > 1h > 2h > 20h), stamp + new shot at 1.4 s (A9), a new shot every 2-3 s, word-by-word captions
(A8), HIS PAY in the last ~3 s, then a seamless loop (no ask line). Action A14: a short script (6 lines, target
<= 25 s with Adrian's own pacing), untouched takes, ~0.4 s between sentences.
Facts (checked 11 Dec 2026):
- USPS newsroom, "USPS Is Ready for the Busiest Week of 2026" (Dec 8, 2026): the week of Dec 14 is expected to be the
  busiest week of the year; recommended ship-by dates for Christmas (contiguous US): USPS Ground Advantage and
  First-Class Mail Dec 17, Priority Mail Dec 18, Priority Mail Express Dec 19.
  https://about.usps.com/newsroom/national-releases/2026/1208-usps-is-ready-for-the-busiest-week-of-2026.htm
- USPS Click-N-Ship (usps.com/ship/online-shipping.htm): buy postage online, print the labels at home, drop the
  packages off or schedule a free Package Pickup (restrictions may apply).
- ThePricer, "How Much Does UPS Pack And Ship Cost?" (updated Dec 8, 2026): The UPS Store publishes no national packing
  price list (franchises set their own); basic packing about $10-$25 a box (planning estimate); FedEx Office (Miami)
  lists $5.49 for ordinary packing in an 8-inch cube. Hence "Stores (US) $5-$25" to pack a box.
  https://www.thepricer.org/how-much-does-ups-pack-and-ship-cost/
Story/fiction: Dec 14, the hour in line, the wrong box size, the second hour, the 10 apartments (20 hours), Jonas's
$4 a box, 10 apartments x 5 boxes = 50 boxes = $200 (postage extra)."""
NARRATOR = "adrian"
GAP1, GAP2 = 0.2, 0.2          # cut after a line, next line after the cut (0.4 s between sentences)
LINES = [
    ("hook", "How one box became 2 hours."),
    ("wrong", "After an hour in line, his box was the wrong size."),
    ("again", "He repacked it and started the line again."),
    ("all", "And his whole building had gifts to ship."),
    ("idea", "So now Jonas packs and labels everyone's boxes for 4 dollars each."),
    ("pay", "For 50 boxes, that's 200 dollars."),
]
# A8 caption chunks: display words per chunk (1-3), in the order Whisper hears them ("$4", "$200" are one word).
CHUNKS = {
    "wrong": [3, 2, 3, 3],     # After an hour | in line | his box was | the wrong size
    "again": [3, 2, 3],        # He repacked it | and started | the line again
    "all": [3, 2, 3],          # And his whole | building had | gifts to ship
    "idea": [3, 3, 2, 3],      # So now Jonas | packs and labels | everyone's boxes | for $4 each
    "pay": [3, 2],             # For 50 boxes | that's $200
}
