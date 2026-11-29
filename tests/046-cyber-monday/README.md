# 046 "Is your Cyber Monday deal real?" (NEWS, daily current-affairs explainer, made 29 Nov 2026 for Mon 30 Nov)

Business. US-first (user, 29 Nov). On Cyber Monday the video asks whether "40% off" deals are real, explains the
crossed-out "was" price step by step with one TV, and answers with a real price tracker's numbers: a deal is only real
if it beats the lowest price of the last few weeks. Running number: US online spend while you watch ($175,000 a second).

Voice A+ (tightened +10 %, `vo.py`), Neon Eclipse look (`kit/brand.py`, BUSINESS tag), seamless loop ("So before you
hit buy, ask yourself:" > "Is your Cyber Monday deal actually real?"), no asks. No store names, logos or shop UIs.
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` > `render.py concat 2` >
`python3 audio.py` > `bash mux.sh`.

## Facts (checked 29 Nov 2026)
- **$15.1 billion forecast for Cyber Monday (Nov 30, 2026), +6.2 %, "the first single day to eclipse $15 billion in
  U.S. online spending"**: Adobe Digital Insights holiday report (business.adobe.com/resources/holiday-shopping-report,
  updated 25-29 Nov). Black Friday 2026: $13.1 billion, +11.1 % (Adobe; also Reuters via news reports 28-29 Nov).
  The voice says "expected to spend 15 billion dollars"; the screen shows $15,100,000,000 (forecast).
- **$175,000 a second**: $15.1e9 / 86,400 s = $174,768 (our division). The counter runs at that rate.
- **"Was" prices are the store's own reference price**: deal.ai live study ("struck-through prices are the store's
  own 'was' price"; one example "was" price "one we never saw a store charge"). The FTC's Guides Against Deceptive
  Pricing (16 CFR 233.1) say a former price is a fair basis for a comparison only if the item was offered at it "on a
  regular basis for a reasonably substantial period of time" (caption).
- **972 products, big US stores, checked daily for three weeks**: deal.ai Black Friday 2026 live study ("we froze a
  random basket of 972 products", sold at three or more big US retailers, daily checks from Nov 6; day 22 of 25 on
  Black Friday). Primary data.
- **Two in three**: "845 of the 1,283 Black Friday prices, two in three, were ones the same listing already had at some
  check in the first week of November" (deal.ai). Its final report comes after Cyber Monday; it does not call the
  deals fake, so the video doesn't either.
- Context not in the video: Forbes (26 Nov) found 10 of 22 Amazon Black Friday deals cheaper earlier in the year;
  PriceRest (17 Nov): 82 % of 1,059 US products had the same price in mid-November as in early October (stores mostly
  don't raise prices before Black Friday; the "was" price does the work).
- The TV ($899 > $499, the November price chart, "real discount $0") is an illustrative example, labelled EXAMPLE.
