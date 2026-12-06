# "Worth paying for?" (series since 8 Dec 2026; TikTok 20:25 / IG 20:55 Berlin every other day, alternating with "Is this a business?")

Episode list (used and planned): `EPISODES.md`. Project doc for the user: `claude/series-worth-paying-for.md` (Claude project "TikTok Account").

The user asked for this series on 5 Dec 2026 (US evening; 6 Dec Berlin) and picked the name and the cadence:
> "I want some more focus on creating value. Like, why is it economical for someone to hire someone to assemble their bike instead of doing it themselves, you know? I need that why, like, where's the value created? Where are we getting the net positive in value? Why is it worth for me to pay someone to do this instead of doing it myself, you know? Kind of this internal cost versus outsourcing it ... in personal finance, I want to explore that more ... And I want to show like how the business creates value for people as well."
> "Make it a new series ... and really focus on ... these economic factors."

## The question every episode answers
**Is this job worth paying someone for, or should you do it yourself? And when you pay, where does the extra value come from?** One everyday job per episode. The viewer leaves with one number they can use for themselves: **the break-even hour**.

"Is this a business?" asks whether a small business idea could work. "Worth paying for?" asks why paying a business can leave *both* sides better off, and when it doesn't.

## The economics (the engine of every episode)
1. **Value created = your cost to do the job − their cost to do the same job.** The price lands somewhere between the two, so the gap is split:
   - **your gain** = your cost − the price
   - **their gain** = the price − their cost
   - Nobody had to lose. That's the net positive, and it's the point of the series.
   - Price above your cost: do it yourself. Price below their cost: the business can't exist. Their cost not below yours: there is no gap, so paying only buys convenience.
2. **Your cost (the DIY bill):** your hours × what your hour is worth, plus the tools and supplies you'd have to buy (say "you'd use it once" when that's true), plus the expected cost of mistakes (redo, damage, injury, a second trip), plus hassle.
3. **Their cost:** their (shorter) time × their wage, plus supplies (often cheaper in bulk), plus their share of tools, machines, space, insurance and travel.
4. **Where the gap comes from: the four levers.** Each episode names ONE main lever, on screen and in the voice, and keeps that exact name (narration rule 2):
   - **PRACTICE**: they've done it hundreds of times, so it takes them minutes, not hours.
   - **SCALE**: their tools, machines and supplies are spread over thousands of jobs and bought in bulk.
   - **GETTING IT RIGHT**: they carry the risk of mistakes (safety, damage, the redo).
   - **YOUR HOUR**: your time has other uses (work, family, rest).
5. **Friction (why we don't pay someone for everything; make vs buy):** finding someone, trusting them, getting the thing to them, waiting, scheduling. Friction sits on the price side. If price + friction is more than your cost, you keep the job in-house.
6. **When doing it yourself wins (the twists).** At least 1 episode in 3 ends as a DIY win or an "it depends":
   - You enjoy it, so the hours aren't a cost.
   - You'll do it again, so the learning (or the tool) pays back.
   - Your spare hour can't actually earn anything (a free Saturday hour isn't a paid hour).
   - The price sits above your own cost (the business adds little beyond convenience).
7. **The break-even hour (every episode's payoff number):** (the price − what doing it yourself costs you in money) ÷ the hours you'd save. On screen and in the voice: "Pay if your hour is worth more than $X." Each viewer sorts themselves, which is also the comment prompt (PAY or DIY?).

## Honesty rules (it's personal finance)
- Every price, time and wage comes from a US source, checked with a web search in the run that makes the episode. Write the facts and sources in the docstring of the episode's lines file and in `EPISODES.md`. Ranges are fine; the voice says "about".
- **Your hour, default $30:** US median weekly earnings of full-time wage and salary workers were $1,204 in 2025 (BLS, "Usual Weekly Earnings", annual 2025), about $30 an hour over 40 hours. Show it as an assumption ("if your hour is worth 30 dollars"), never as a fact about the viewer. It is before tax, and a free evening hour is often worth less to people; the break-even hour lets everyone plug in their own number.
- **Their cost** is built from sourced parts (a BLS wage for that job × a sourced time) plus a stated, conservative estimate for tools, space and insurance, said with "about". Never claim a precise profit for real businesses, and never name a real business in the video.
- **Jonas's own numbers are his story** (e.g. his 4 hours in case 13). Say them as his ("Jonas took 4 hours"), never as typical. When the typical number differs, say so; that's often the twist.
- Not financial advice. No investing angle, no politics (no tax-policy or minimum-wage fights). Never mock either choice.

## The episode (beats; the length follows the script, about 22-32 s)
| about | Beat |
|---|---|
| 0.0 s | **Hook**, at most 6 words on screen, a doubt question with the price ("Worth $100 to build a bike?"). The job is already happening on frame 0 (a moving subject, never a text slide). The voice reads the hook at 0.00 s. |
| 1.4 s | **Stakes** (A9): a stamp + a cut, and the running number **YOUR COST** starts (hours × your hour, ticking like 059/065's TIME counter). |
| 3-10 s | **The DIY bill** prints on a receipt: the hours, the tools, the mistake. A new shot every 2-3 s. |
| 10-16 s | **The pro** does the same job fast. **THEIR COST** card. The episode's lever, named in one sentence. |
| 16-22 s | **The value ruler** (the series' signature): their cost · the price · your cost on a paper ruler; the gap fills in as **VALUE CREATED**, then splits into the two slices (the business's gain, your gain). |
| last 3-5 s | **The verdict**: the break-even stamp "PAY IF YOUR HOUR > $X", plus the twist when DIY wins, then the seamless loop (the last line runs into the hook, the last frame is frame 0). |

No asks (no like/follow/share/save). The comment question lives in the caption only.

## Look
Money topic, so the **paper ledger look** (brand/README.md topic table: receipts, ledgers, price tags). The story beats use the Business series' warm paper world and cast (Jonas, the house; `LOOK = 'paper'`), so viewers of both series meet the same neighbor. The economics get the series' own signature: a receipt that prints the DIY bill, the paper value ruler on ledger paper, price tags. The series pill says **WORTH PAYING FOR?** (`SeriesPill label`), with the generic channel icon at the start of the series row. Colors only from `C.*`, `BRAND.*` or `nc()`, never a bare hex. No neon, no glow. Log the style as **paper ledger**.

## Narration
claude/narration-rules.md applies in full: full, connected sentences; give each measure its name once and keep it ("your cost", "their cost", "the price", "value created", "the break-even hour"), with the on-screen labels saying exactly the same; don't read out arithmetic the screen shows; no tightening or tempo-up, about 0.4 s between sentences. Narrator by the GROWTH.md "Voice" plan (the 20:25 slot's voice, whichever series it is).

When an episode follows Jonas, "your cost" / "their cost" become "his cost" / "the shop's cost" (or the pro's): pick the names once per episode and use them everywhere, voice and labels alike.

**Draft lines for episode 1** (the run checks the facts and may rewrite):
1. "Is it worth 100 dollars to build a bike?" (on screen: "Worth $100 to build a bike?")
2. "Jonas built his own, and it took him 4 hours."
3. "If his hour is worth 30 dollars, his cost for that build was 120 dollars, and the handlebars were still backwards."
4. "A bike mechanic does the same build in about 45 minutes, because she has done hundreds of them."
5. "With her time, the stand and the tools, the shop's cost is about 40 dollars."
6. "So the 80 dollars between the shop's cost and his cost is value created, and the price splits it between them."
7. "Jonas should pay if his hour is worth more than 25 dollars."
8. "But if you can build it in an hour, it's cheaper to do it yourself." (loops into line 1)

## Measure
The same numbers as every format (hold1/hold3/hold10, average watch %, full-watch rate, views at 24 h/48 h against 5,000, For You share), plus comments per 1,000 views (the PAY or DIY? question). Report runs compare the two 20:25 series side by side. The user decides the cadence: if "Worth paying for?" clearly trails "Is this a business?" after 4+ episodes, say so in a report with the numbers; don't drop or move it on your own.

## Build
The code lives in the shared Remotion project `series/is-this-a-business/` (same theme, cast, fonts, `narrator.py`, `finish.sh`). Per episode N: `lines_wN.py` (NARRATOR, GAP1/GAP2 = 0.2/0.2, LINES, CHUNKS, the facts docstring) > `python3 measure_lines.py lines_wN.py` > `timing_wN.py` > `src/wN.json` > `caps_wN.py` (> `src/wNcaps.json`) > composition `WorthN` (`src/WorthN.tsx`) > `audio_wN.py` > `verify_caps_wN.py` > `cp out/wN.wav out/partwN.wav && bash finish.sh wN`. Copy case 13 v2 (`src/Case13P1.tsx`, `lines_c13.py`) as the template.
Episode 1 builds the reusable pieces in `src/worth/`: `ValueRuler` (three marks, the gap bracket, the two slices animating in), `DiyReceipt` (a receipt that prints line by line), `CostCounter` (YOUR COST / THEIR COST), `BreakEven` (the stamp). Later episodes reuse them.
**Done 6 Dec (069):** the pieces exist (plus `src/worth/Ledger.tsx`: `LedgerPaper`, `Stamp`, `PriceTag`); copy `src/Worth1.tsx` + `*_w1.py` as the template; beats, facts and checks in `ep01-bike/README.md`, post fields in `series/is-this-a-business/w1-post.json`. When other videos build in parallel, bundle privately (`npx remotion bundle src/index.ts --out-dir build-wN`, `BUILD_DIR=build-wN node stills.mjs WorthN ...`, `npx remotion render build-wN WorthN ...`).
Output `videos/<id>-worth-epN-<slug>.mp4` (ids continue from `posts.csv`). Before scheduling: `kit/hookcheck.py` and `kit/brandcheck.py` must pass. posts.csv: series `WORTH-EN`, style "paper ledger". YouTube: the backlog like a Business opener, category 27.

## Captions
Line 1 the hook words; line 2 the break-even ("Pay if your hour is worth more than $25."); line 3 "PAY or DIY?"; 4-5 hashtags, e.g. #personalfinance #moneytips #diyvspro #worthit. Instagram drops #fyp and #learnontiktok.
