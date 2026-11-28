# 044 "More solar panels than people." (NEWS, daily current-affairs explainer, 28 Nov 2026)

Energy. China's National Energy Administration (NEA) released its January-October 2026 power statistics on 25 Nov 2026:
solar capacity 13.3 亿千瓦 = **1.33 TW** at the end of October, up 16.3 % year on year (wind 710 GW, total 4.16 TW).
The video asks why "more panels than people" still makes only about 1/9 of China's electricity, and answers it with
the difference between a panel's rated watts (noon, full sun) and what it delivers over a year (~1/8).

Voice A+ (tightened +10 %, `vo.py`), Neon Eclipse look (`kit/brand.py`), seamless loop, no asks.
Build: `python3 words.py` (takes + Whisper word times) > `python3 render.py stills` > `render.py part 0 2` and
`part 1 2` in parallel > `render.py concat 2` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 28 Nov 2026)
- 1.33 TW solar, +16.3 %, end of October 2026: NEA release 25 Nov 2026 (21jingji.com, quoting NEA: "太阳能发电装机容量13.3亿千瓦，同比增长16.3%"); also SMM (news.metal.com), TaiyangNews, Mercom.
- Jan-Oct 2026 additions 123.69 GW, down 51 % on 2025 (Mercom, TaiyangNews from NEA). At 500-600 W a panel that is
  ~4.7-5.7 million panels a week (123.69 GW / 43.6 weeks = 2.84 GW a week): "about 5 million a week" (our estimate).
  The on-screen counter "panels added while you watch" runs at 5 million a week = 8.3 a second.
- Population 1,404.89 million at the end of 2025 (NBS 2025 statistical communiqué, 28 Feb 2026).
- "Even at 700 W a panel, 1.9 billion panels": 1.33e12 W / 700 W = 1.9 billion. 700 W is at the top of today's
  commercial modules, so the real count is higher; the "more panels than people" claim holds for any panel under 940 W.
- Solar's share in 2025: 1,173.2 TWh of 10,575 TWh total = 11.1 % ≈ 1 in 9 (NBS communiqué table 4; Bloomberg 28 Feb
  2026: "1.17 million gigawatt-hours ... up 40 %", solar overtook wind for the first time). Share is our division.
- ~1/8 over a year: 2025 solar output 1,173 TWh / average 2025 capacity ~1,045 GW (887 GW end-2024, 1,202 GW end-2025,
  NBS) = ~1,120 full-load hours = 12.8 % of the year. Our derivation; it includes curtailment.
- 1.33 TW x 12.8 % ≈ 170 GW average ≈ 170 one-gigawatt power stations running non-stop (our estimate).
- No politics: only capacity and generation statistics. Caption names NEA, NBS and says what is our estimate.
