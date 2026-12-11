# Series "What would I need that for?" (user, 5-6 Dec 2026; YouTube-only test)

**The idea (user, 5 Dec):** the question a kid asks in class ("Why would I go to school and learn multiplication? ...
Why would I want to learn about the sigmoid curve?"), answered with what the topic lets us do in real life. The user
wants to motivate people, teens first, to study this stuff. Refined with the user the same evening:

- **Lead with "you", end with "us".** The personal angle comes first, because "someone else will invent it" kills the
  "humanity" angle on its own. The promise is not "you'll use this someday" but "this is already being used on you"
  (the store, the credit card company, your car, your earbuds); nobody else can drive or shop for you. The "what
  humanity built with it" angle is one beat near the end.
- **Be honest.** Teens can smell a "stay in school" lecture. Every episode ends on the same verdict stamp, with an honest
  answer: "YOU'LL USE IT: EVERY TIME YOU DRIVE / EVERY WEEK / ONCE A YEAR / ONLY IF YOU BUILD ROCKETS". If a topic is
  rarely used in daily life, say so; that honesty is the point and gives people something to argue about in comments.

## Where and how often (user, 6 Dec 2026; ALL channels since 10 Dec)
- **10 Dec (user): "please upload these to all my channels"**: the series now goes to TikTok, Instagram and YouTube (TikTok 16:25 / IG 16:55 for 070-072; captions like 070's).
- **YouTube Shorts only, for now** ("let's post this series on YouTube for now and see if it catches on, and then we
  can extend it"). Not on TikTok or Instagram until the user says so.
- **One episode a day in YouTube slot A** (the slot that used to go to puzzles and the backlog; guessing games are
  retired on every channel since 6 Dec). Slot B stays the day's current-affairs explainer. Slots drift +10 min a day
  (Buffer Free's rolling 24 h limit, GROWTH.md "Publishing").
- **When it has "caught on" (proposal, the user decides):** after 5-7 episodes, compare their YouTube views at 48 h
  with the channel's best Shorts (018 1,917; 029 v2 1,399; 022 v2 1,201; 057 1,182). If the median episode reaches
  1,000+ or any episode passes 5,000, tell the user in the next report and propose extending the series to TikTok and
  Instagram. Don't extend it on your own.

## Two real-world examples per topic (user, 10 Dec 2026)
"Give 2 real world examples per Math topic." Every episode since ep02 shows the topic doing its job in TWO everyday
situations (e.g. percentages: a stacked store discount AND a 50% drop + 50% gain), each with its own running number,
then one line on why it works. The "what humanity built" beat is optional now; drop it if the video runs long.
Shared code: `epkit.py` (timing, the frame-0 homework page, counters, CLI, sound bed) + `notebook.py`; copy ep02-ep04.

## The episode formula from episode 5 (user, 10 Dec 2026; replaces the one below)
1. **Official hook:** "What would I ever need [TOPIC] for?" on the homework page (topic circled, something moving),
   then the narrator answers "Every time you [everyday action]." and a red stamp says **"EVERY TIME YOU [ACTION]"** by
   ~3 s. The hook is 8+ words (hookcheck H1 fails on purpose; the user's formula wins).
2. **Two real-world examples** a teen understands, each with a running number.
3. **The more realistic, useful example goes further** into two decisions (when you'd decide one way, when the other;
   e.g. risk management for insurance). This is where the episode gives real advice; each side gets its own payoff.
4. **Adult-life beat:** the series is for teens but school prepares you for adulthood, so one line shows where the
   same maths comes back as an adult with bigger stakes.
5. **Clear takeaway:** "So next time ..." with a simple rule, then a seamless loop to frame 0.
- Length follows the script (ep05: 89.7 s). Facts checked with a web search; sources in each episode's lines.py.
- The user reviews the script before it is produced.

## Writing rules from the user's script reviews (10 Dec 2026)
- **Every example must visibly use the topic.** Say the topic's name in each example and show its calculation on
  screen (ep05 v1's laptop example only gave the store's margin, and the user said the link to expected value wasn't
  clear; v2 writes EXPECTED VALUE = CHANCE IT BREAKS x REPAIR COST and calls the result "the plan's expected value").
- **Name things clearly, never abstractly.** "an insurance plan on your laptop", not "a plan"; every number with its
  unit ("100 dollars", never "a hundred"); no "this number" or "that".
- **Plain, natural sentences**, the way you'd explain it to a friend. No clever or squeezed phrasing (rejected:
  "you're buying away a disaster", "Stores keep half or more, so under one-twenty comes back").
- **Questions in their full, natural form** ("Does that mean you should never buy one?", not "So never buy one?").
- **Realistic, sourced, round numbers** a viewer can picture (a plan costs about 25% of the price: $250 on $1,000).
- **Each side of a decision gets its reason and its payoff**, including the long view (skipping plans on cheap things
  is annoying when one breaks, but over time you come out ahead).
- **Teen examples, adult payoff** (see the formula, step 4).

## The episode formula for episodes 1-4 (35-50 s; the length follows the script)
1. **Frame 0:** the kid's question in 6 words or fewer, handwritten on a homework page, one word circled in red pen
   and highlighted ("WHY WOULD I NEED SQUARES?"), with something already moving (the doodle car in the margin).
   The narrator reads the question at 0.00 s.
2. **By ~2.5 s:** the stakes, not the answer (a red stamp: "STOP IN TIME?").
3. **The middle:** one everyday example, step by step, with a running number (SPEED / BRAKING DISTANCE counter).
   The 041 playbook: every visual lands on its word, a new beat every 2-4 s.
4. **Why it works,** in one plain sentence (twice the speed = four times the energy).
5. **Zoom out, one beat:** what humanity built with it (road engineers' sight-distance rule).
6. **Verdict stamp** + the last line runs into the first ("...Remember that the next time someone asks." >
   "Why would I ever need squares?"): a seamless loop back to frame 0.
- Narration: claude/narration-rules.md (full connected sentences, name each measure once and keep the name, don't read
  out arithmetic the screen shows, no tightening or tempo-up, ~0.4 s between sentences).
- US first: dollars, imperial units, US school words ("Algebra 1", "AP Bio", "a learner's permit"), US sources.
- No politics (an episode on tax brackets explains the mechanism only, never whether rates should change).
- No asks. At most one comment question in the description ("Would you have guessed 90 feet?").

## The look: a homework notebook (`notebook.py`)
Cream notebook paper with blue rules, a red margin line and binder holes (graph paper for the maths scenes), blue
ballpoint handwriting (Kalam, `kit/fonts`, OFL), pencil grey, the teacher's red pen (rings, check marks, the stamp) and
a yellow highlighter; everything wobbles slightly at 8 fps like a hand drawing (periodic, so the loop never jumps).
The pencil series tag "WHAT WOULD I NEED THAT FOR? #N" sits top left; the generic channel icon top right
(`brand.watermark`). It fits the brand rule "maths = graph paper / chalkboard" and is the series' fixed look, like the
Business series' paper look. Log the style as "notebook" in posts.csv.

## Voice
- **Series voice: "ethan"** (Fish Audio, "a curious explainer") when the Fish key works; **A+ as the fallback**
  (episode 1 = 068 v2 is ethan). If the user picks a winner of the narrator A/B
  test, the series switches to the winner. `NARRATOR = "..."` in each episode's `lines.py`; every script calls
  `voice.use(NARRATOR)` first.

## How to make an episode (copy ep01)
`series/what-would-i-need-that-for/epNN-<slug>/`: `lines.py` (NARRATOR + LINES) > `python3 words.py` (takes + Whisper
word times > words.json) > `timing.py` (T, A anchors) > `python3 render.py stills` (look at it) > `render.py part K 2`
for K = 0, 1 (in parallel) > `render.py concat 2` > `python3 audio.py` > `bash mux.sh` > `kit/hookcheck.py` +
`kit/brandcheck.py` > `videos/<id>-wwintf-<slug>.mp4`, commit, push, Buffer.
- **YouTube post** (CLAUDE.md step 8): channel `6b0a92b68541f09ecbd07cf2`, title = the hook question (e.g. "Why would I
  ever need squares?"), categoryId "27" (Education), madeForKids false, isAiGenerated false (user, 11 Dec 2026; true until 10 Dec), description
  = hook line + 1-3 lines of context with the sources and caveats + at most one comment question + 4-5 hashtags ending
  with #shorts (e.g. #math #whatwouldineedthatfor #learnontiktok is TikTok-only: don't use it here).
- **Log:** posts.csv series `WWINTF`, part = episode number, notes: style notebook, voice, YouTube Buffer id, sources.

## Episodes (used and queued; pick the next unused one, best first)
| # | Topic (school) | You (the stakes) | Us (zoom out) | Verdict | Status |
|---|---|---|---|---|---|
| 1 | Squares (pre-algebra) | Braking distance: 45 ft at 30 mph, ~180 ft at 60 (4x, not 2x) | Road engineers' sight-distance rule (AASHTO: 1.075 V² / a) | Every time you drive | **068 v2 (ethan), YouTube Sun 6 Dec 12:15** |
| 2 | Percentages | (1) "40% off, then 20% off" on a $100 jacket = you pay $48 (52% off, not 60%); (2) $1,000 drops 50% then climbs 50% = $750 | - | Every time you shop | **070, made 10 Dec** |
| 3 | Exponents | (1) $1,000 on a card at ~22% APR (Fed G.19, accounts assessed interest, Q3 2026: 22.36%) doubles in ~38 months; (2) $1,000 at 16 at ~10% a year (S&P 500 average since 1957, before inflation) = ~$106,700 at 65 | - | Every time you borrow | **072, made 10 Dec** |
| 4 | Algebra 1 | "Should I turn down a raise so I don't jump a tax bracket?" No: only the dollars above the line pay the higher rate (IRS brackets for the year) | How every paycheck's withholding is computed | Every paycheck | queued |
| 5 | Logarithms | Earbuds at 100 dB vs 85 dB: every +3 dB halves the safe listening time (NIOSH: 85 dBA for 8 h, so 100 dB is ~15 min) | Earthquake magnitudes, pH | Every time you turn it up | queued |
| 6 | Area (pi r²) | (1) one 18-inch pizza (~254 sq in) beats two 12-inch (~226); (2) a 65-inch TV has ~40% more screen than a 55-inch | - | Every pizza night | **071, made 10 Dec** (covers row 7's TV example too) |
| 7 | Pythagorean theorem | needs two new examples (the TV went into 071): e.g. will the couch fit through the door diagonally; a carpenter squaring a corner with 3-4-5 | - | Only if you build | queued |
| 8 | Probability (Bayes) | Why a positive test for a rare condition can still probably be a false alarm | Spam filters | Rarely, but it matters when it does | queued |
| 9 | Electricity (P = V x I) | (1) 1,500 W space heater (12.5 A) + 1,800 W hair dryer (15 A) on one 15-amp bedroom circuit = 27.5 A, the breaker trips to protect the wires; (2) one night of the heater: 1.5 kW x 8 h = 12 kWh x 18.17 cents (EIA, Sep 2026) = $2.18, ~$65 a month; SAVES if the thermostat goes down and you heat one room (DOE), JUST ADDS if the house stays warm | First apartment's electric bill | Every time you plug something in | **080, made Dec 11** (ep06-watts, ethan, 59.0 s; for Sun Dec 13) |
| 10 | Slope | Wheelchair ramps: 1 inch of rise per foot of ramp (ADA 1:12) | Road grades, roofs | Only if you build | queued |
| 11 | Mean vs median | "Average salary" jumps when one billionaire walks in; the median doesn't | How the Census reports household income | Every time you read a headline | queued |
| 12 | Big numbers | A million seconds is 11.6 days; a billion is 31.7 years | Distances in space | Every time a headline says billion | queued |
| 13 | The sigmoid curve (flagship; the channel's name) | Learning guitar or lifting feels flat, then takes off, then levels off; most people quit right before the bend | How phones and EVs spread | Every time you start something new | queued (save for when the format has proven itself) |
| 14 | Expected value (AP Stats) | (1) $2 Powerball ticket: smaller prizes x odds = ~32 cents, jackpot 1 in 292,201,338; (2) insurance plan on a $1,000 laptop ~25% = $250, stores keep >= half; BUY IT if you couldn't replace it, SKIP IT on cheap things (10 skipped $10 plans = $100 kept, one $40 breakage = still $60 ahead) | Car warranty, rental car insurance, insurance deductible | Every time you check out | **073 v2, Thu 10 Dec: YouTube 12:11 (live), TikTok 20:25, IG 20:55** |

Every number above must be checked with a web search (US sources) before it goes into an episode.
