# 050 "3 million people. One day." (NEWS, daily current-affairs explainer, made 30 Nov 2026 for Tue 1 Dec)

MATH tag (US spelling; `kit/brand.py` TOPIC now has "MATH" as an alias of "MATHS"). US-first. On Sunday, Nov 29, 2026,
TSA screened 3,043,874 people at US airport checkpoints, the busiest day of 2026. The video asks why that Sunday, and
answers with the week as bars: people fly out Tuesday and Wednesday to make Thursday dinner, far fewer fly on
Thanksgiving itself (1,394,436, less than half of Sunday), and everyone flies home over the weekend before work and
school on Monday, so Sunday is the last chance. Running number: people through US airport security while you watch,
at Sunday's pace (3,043,874 / 86,400 s = 35.2 a second).

Frame 0 is a moving subject (travellers streaming through a glowing security gate), not a text slide: 046's text-slide
opening lost 69% of TikTok viewers in the first second (hold1 31%).

Voice A+ (tightened +10 %, `vo.py`), Neon Eclipse look (`kit/brand.py`), seamless loop ("That's why, on the Sunday
after Thanksgiving," > "3 million people went through airport security in one day."), no asks. No airline or airport
names or logos. Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` >
`render.py concat 2` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 30 Nov 2026)
- **3,043,874 on Sun Nov 29, 2026; busiest day of 2026; first 3-million day of 2026**: TSA daily checkpoint counts as
  reported by Loungefrog ("TSA screened 3,043,874 people on Nov. 29, its first 3 million day this year"), The Contrail
  ("The TSA screened 3,043,874 people at checkpoints on Sunday, Nov. 29") and JBizNews citing Reuters ("3.04 million").
  TSA's own page (tsa.gov/travel/passenger-volumes) could not be fetched from the run (permission timeout), so the
  numbers rest on three secondary reports that all cite TSA's daily count; the caption says "TSA counts".
- **Record (not in the video, caption only)**: 3,134,613 on Sun Nov 30, 2025 (Loungefrog, The Contrail): this year's
  Sunday was about 90,700 short.
- **Week (Loungefrog table, TSA daily counts; 2025 in brackets)**: Tue 2,727,681 (2,675,261), Wed 2,818,714
  (2,753,036), Thu 1,394,436 (1,559,165), Fri 2,370,651 (2,392,036), Sat 2,739,418 (2,696,816), Sun 3,043,874
  (3,134,613). Thu / Sun = 45.8 % ("not even half as many").
- **35 a second**: 3,043,874 / 86,400 = 35.2 (our division; screening is not spread evenly over the day, so the voice
  says "That's 35 people every second, from midnight to midnight" as an average).
- **Why Sunday**: the video describes the bars (out Tue/Wed, few on Thursday, home over the weekend, Monday = work and
  school). It is the usual explanation for the Sunday-after-Thanksgiving peak; no single primary source states it.
