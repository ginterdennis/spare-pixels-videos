# "Worth paying for?" episode 1: "Worth $100 to build a bike?" (069)

- **File:** `videos/069-worth-ep1-bike.mp4` (1080x1920, 30 fps, H.264, AAC 48 kHz, 31.37 s, -14.7 LUFS)
- **Airs:** Tue 8 Dec 2026, TikTok 20:25 / Instagram 20:55 Berlin (the daily Business slot). The payoff to Business case 13 (065 "How one bike became 4 hours.", Mon 7 Dec).
- **Voice:** Fish "ethan" (GROWTH.md "Voice" A/B plan: Business Tue 8 = ethan). Untouched takes, 0.4 s between sentences, every line passed the Whisper word check. `isAiGenerated: true`.
- **Style: paper ledger.** Money topic, so receipts, ledger paper and price tags (brand/README.md topic table). The story beats use the Business series' warm paper world and Jonas, so viewers of case 13 meet the same neighbor and his backwards handlebars; the economics get the series' own signature on ruled ledger paper: the DIY receipt that prints, the shop's cost receipt, the vertical value ruler, the break-even card and rubber stamps. No neon, no glow; colors only via `C.*` / `nc()`.
- **Code:** shared Remotion project `series/is-this-a-business/`: `lines_w1.py` (lines + facts docstring) > `python3 measure_lines.py lines_w1.py` > `python3 timing_w1.py` (> `src/w1.json`) > `python3 caps_w1.py` (> `src/w1caps.json`) > composition `Worth1` (`src/Worth1.tsx`) > `python3 audio_w1.py` > `python3 verify_caps_w1.py` > `cp out/w1.wav out/partw1.wav && bash finish.sh w1`. Render from a private bundle when other videos build in parallel: `npx remotion bundle src/index.ts --out-dir build-w1`, `BUILD_DIR=build-w1 node stills.mjs Worth1 0 1.5 ...`, `npx remotion render build-w1 Worth1 out/partw1_silent.mp4 ...`.
- **Reusable series pieces (built here, `src/worth/`):** `DiyReceipt` (a till receipt that prints row by row; rows with notes, a dashed rule, a big total), `CostCounter` (stacked running-number cards, top right inside the safe zone), `ValueRuler` (vertical paper ruler for 9:16: marks with paper tags, the gap bracket that fills as VALUE CREATED, the price splitting it into two gains), `BreakEven` (the sum, the big break-even number, an optional stamp), plus `Ledger.tsx` (`LedgerPaper`, `Stamp`, `PriceTag`). Case 13's bike pieces are exported from `Case13P1.tsx` (`Bike`, `Wheel`, `Tube`, `BK`, `WordCaps`, ...); `SeriesPill` takes `series="WORTH PAYING FOR?"`.

## Beats (from `src/w1.json`)
| s | Shot | Running number |
|---|---|---|
| 0.0 | Frame 0: 9 PM, Jonas wrenches at a half-built bike, the open box with a swinging "SHOP BUILD $100" tag; hook card "WORTH $100 TO BUILD A BIKE?" (voice reads it at 0.00) | HIS COST $0 ticking |
| 1.4 | Stakes stamp "OR 4 HOURS?" + cut to the time-lapse (big clock 9 PM to 1 AM, poses jump, hour tags) | HIS COST climbs $30 an hour |
| 3.5 | Zoom on the backwards handlebars (sad trombone) | $120 |
| 4.3 | Ledger: the DIY receipt prints (time 4 hours, if his time is worth $30/h, handlebars backwards, HIS COST $120 on "120"), a photo of the bike | |
| 9.5 | The bike shop: a mechanic builds it fast on a repair stand; PRACTICE stamp on the "bikes built" tally; 45 MIN stopwatch | THE SHOP'S COST joins, $15 |
| 12.9 | Ledger: "BIKE SHOP, ONE BUILD" receipt (her 45 minutes $15, BLS median $20.57/h; stand, tools, rent $25, our estimate; THE SHOP'S COST $40) | $40 |
| 15.5 | The value ruler: HIS COST $120, THE SHOP'S COST $40, the gap fills as VALUE CREATED $80, THE PRICE $100 drops in and splits it: SHOP +$60, JONAS +$20 | |
| 21.9 | HIS BREAK-EVEN HOUR: $100 ÷ 4 hours = $25 | |
| 24.3 | Next time: Jonas pays at the shop counter, stamp "PAY IF HIS HOUR > $25" | |
| 26.9 | A neighbor builds it right in 1 hour (green check on the handlebars) | |
| 29.3 | YOUR BREAK-EVEN HOUR: $100 ÷ 1 hour = $100, stamp "DO IT YOURSELF" | |
| 30.9 | Loop pre-roll: frame 0's scene and hook card; the last line runs into the hook, the bed (14 bars) resolves into the frame-0 hit | HIS COST $0 |

## Narration (6 lines, Fish ethan)
1. "Is it worth 100 dollars to build a bike?"
2. "Jonas took 4 hours, so if his time is worth 30 dollars an hour, his cost was 120 dollars."
3. "Practice lets a bike mechanic do it in about 45 minutes, so the shop's cost is about 40 dollars."
4. "The 80 dollars between his cost and the shop's cost is value created, and the price splits it between them."
5. "His break-even hour is 25 dollars, so he should pay if his hour is worth more."
6. "But if you can build it right in an hour, it's cheaper to do it yourself." (runs into line 1)

Named measures, the same in voice and on screen: his cost, the shop's cost, the price, value created, the break-even hour; lever PRACTICE. "His hour is worth" was dropped from line 2 because Ethan's "hour is worth" kept being heard as "hours were" (10 takes); "his time is worth 30 dollars an hour" passes and reads clearly.

## Facts (checked 6 Dec 2026, US sources)
- **The price ($100):** US shops charge about $75-$120 to build a boxed bike. Aaron's Bicycle Repair (Seattle area): "Factory Assembly" $75 for mountain-type bars, $100 for a road bike (https://www.rideyourbike.com/bikeassembly.shtml). Smart Cycles (Norwalk, CT): "starting at $99" (https://www.smartcycles.com/bicycleassembly). UC San Diego Campus Bike & Skate: "Service - Assemble Boxed Bike" $120 (https://campusbikeandskate.ucsd.edu/products/service-assemble-boxed-bike).
- **Time:** BikeTips, "How To Assemble A Bike in 6 Steps" (updated May 6, 2026): "typically takes 30-45 minutes for an experienced mechanic or 60-90 minutes for a beginner" (https://biketips.com/how-to-assemble-a-bike/). The mechanic gets 45 minutes (the slow end, so the shop's cost is not understated); the twist uses 1 hour (the fast end for a beginner).
- **Her pay:** BLS OEWS May 2025, bicycle repairers (49-3091): median $20.57 an hour, $42,780 a year (O*NET OnLine 49-3091.00, "Median wages (2025)", source BLS, https://www.onetonline.org/link/summary/49-3091.00; wagedex.com/jobs/bicycle-repairers, May 2025). The bls.gov page fetched in this run was a stored May 2023 copy ($18.42). 45 minutes x $20.57 = $15.43, shown as $15.
- **The shop's cost (~$40):** her pay ~$15 + our stated estimate of ~$25 for her share of the stand, tools, rent and insurance ("our estimate" on screen, "about" in the voice). Not any real shop's books.
- **His time ($30 an hour):** BLS, The Economics Daily, "Median weekly earnings were $1,204 in 2025" (Feb 27, 2026): full-time wage and salary workers, about $30 an hour over 40 hours (https://www.bls.gov/opub/ted/2026/median-weekly-earnings-were-1204-in-2025.htm). Said as an assumption ("if his time is worth 30 dollars an hour").
- **Story (fiction):** Jonas's 4 hours and the backwards handlebars (case 13), the neighbor's 1-hour build, the shop and the mechanic (no real business named).
- **Math:** his cost 4 x $30 = $120; the shop's cost ~$40; value created $80; at $100 the shop gains $60 and Jonas $20; his break-even hour $100 / 4 h = $25 (so at $30 he should pay); built right in 1 hour, the break-even hour is $100 (so at $30, doing it yourself is cheaper). Not financial advice.

## Checks (6 Dec 2026)
- hookcheck `--hook "Worth $100 to build a bike?" --reveal 1.4`: PASS H1 6 words, H2 motion 16.3/23.2/47.8, H3 peak -2.5 dB, H4 1.4 s, H6 luma std 59.
- brandcheck: PASS B2 icon 1.00, B5 no neon 0 of 4, B4 loop 2.7 (max 14).
- A8 captions vs Whisper on the final narration: 84 words matched, mean |offset| 0.04 s; the outliers (max 0.84 s) are Whisper placing line-start words early after a pause; the waveform confirms the caption times ("and" after "value created," starts at 19.95 s, the caption at 20.0 s).
- No €, kilos, meters, °C or DD.MM anywhere; text inside x 90-930, y 220-1500 (series row at x 48 as in the Business series).
