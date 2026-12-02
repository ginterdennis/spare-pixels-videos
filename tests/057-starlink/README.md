# 057 "2 of 3 satellites: one company." (NEWS, daily current-affairs explainer, made 2 Dec 2026 for Thu 3 Dec)

TECH tag, Neon Eclipse (`kit/brand.py`), voice A+ tightened +10 % (`vo.py`), ~29 s (2 Dec report action A6: explainers <= 30 s).
Question: why does one internet company need ~11,000 satellites? Answer at the end: they fly so low that each one sees
only a small circle and races past, so keeping one above everyone all the time takes thousands. Running number: miles
one Starlink flies while you watch (17,000 mph = 4.7 miles a second). Frame 0 = a moving subject (a swarm orbiting
Earth; 2 of 3 dots turn cyan at the 2-3 s beat). A story that works anywhere, in US units (2 Dec action A5).
Seamless loop: "...you need thousands." / "That's why" > "2 of every 3 working satellites belong to one company."
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 1` > `render.py concat 1` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 2 Dec 2026)
- **News peg (caption):** SpaceX launched no Falcon 9 Starlink mission in November 2026, the first such month since
  November 2022, as it moves Starlink launches to Starship (Space.com, Mike Wall, Dec 1, 2026, using planet4589.org and
  spacexnow.com data).
- **~11,000 working Starlinks, ~2 in 3 working satellites:** Space.com (Dec 1, 2026): "nearly 11,200 functional
  satellites, about 65% of all operational spacecraft" (Jonathan McDowell's catalog). AeroCorner ("How Many Satellites
  Are in Space in 2026?"): 11,148 of 17,099 active satellites on Oct 26, 2026 = 65 %, per planet4589.org.
- **22,000 miles up, a third of Earth:** geostationary orbit is 22,236 miles above the equator (standard value); one
  geostationary satellite sees roughly 40 % of Earth's surface (the video says "a third", conservative).
- **Lag:** Ookla median latency Q1 2025: HughesNet 683 ms, Viasat 684 ms (geostationary), Starlink 45 ms (Light
  Reading, July 18, 2025). Video: "LAG: 0.68 SECONDS" vs "LAG: 0.045 SECONDS".
- **~340 miles, 60 times lower:** most Starlinks fly around 340 miles (~550 km); 22,236 / 340 = 65.
- **17,000 mph:** orbital speed at ~550 km is ~7.6 km/s = ~17,000 mph.
- No politics, no people named in the video; Starlink/SpaceX named as the subject only. No logos or real UIs.
