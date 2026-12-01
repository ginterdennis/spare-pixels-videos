# 052 "One zombie. Times Square. Noon." (TREND slot #1, made 30 Nov 2026 for Tue 1 Dec 12:55)

First video of the daily trend slot (user, 30 Nov: "1 random trendy video" a day for data; "experiment with different
styles"). **Trend:** the animated, narrated, second-person "zombie outbreak survival story" (newengen TikTok trends, week
of 27 Nov 2026: numbered parts, cliffhangers, stick figures or AI animation). **Our twist:** the outbreak as doubling
maths, with one question ("How long until all of America?") answered at the end (29 hours).
**Variables tested:** style = whiteboard marker + stick figures (Permanent Marker font, hand-drawn line boil at 8 fps),
format = trend story; voice A+ (isAiGenerated true). Round channel icon top right; seamless loop ("And it all started
with one bite." > "At noon, one zombie bites one person in Times Square."). Checks: hookcheck +
`brandcheck.py --style free`.
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` > `render.py concat 2` >
`python3 audio.py` > `bash mux.sh`.

## Facts (checked 30 Nov 2026)
- Doubling every hour from 1 at noon: 2^10 = 1,024 at 10 PM; 2^20 = 1,048,576 at 8 AM the next day; 2^27 =
  134,217,728 at 3 PM; 2^28 = 268,435,456 at 4 PM; 2^29 = 536,870,912 at 5 PM (29 hours) > 341.8 million.
- US population 341.8 million on July 1, 2025 (Census Bureau Vintage 2025 estimates, press release 27 Jan 2026).
- Each hour adds as many as all the hours before it combined: at hour n the count goes from 2^(n-1) to 2^n, so the hour
  adds 2^(n-1), the same as the total before it.
- Caption context: the CDC's "Preparedness 101: Zombie Apocalypse" blog (May 2011) used zombies to teach emergency prep
  (NPR, 19 May 2011). The bite-one-per-hour rule is a thought experiment, not a disease model.
- No real brands: the Times Square billboards are blank marker boxes.
