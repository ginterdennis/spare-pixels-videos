# 060 "To reach Jupiter, it came back." (NEWS, daily current-affairs explainer, made 3 Dec 2026 for Fri 4 Dec)

SCIENCE tag, Neon Eclipse (`kit/brand.py`), voice A+ tightened +10 % (`vo.py`), <= 30 s (2 Dec report action A6).
News peg: NASA's Europa Clipper flew past Earth on Thu Dec 3, 2026 (closest approach about 3:14 PM EST, about
2,000 miles up, over the Atlantic west of Africa) for its last gravity assist before Jupiter.
Question: why would a spacecraft headed for Jupiter come back past Earth? Answer at the end: to steal some of Earth's
speed for free (a gravity assist), because its fuel (almost half its launch weight) is saved for braking at Jupiter.
Everyday example: a ball thrown at the front of a truck driving toward you bounces back much faster (ideal bounce:
30 mph in, truck 50 mph, 130 mph out = 30 + 2 x 50). Earth is the truck, racing around the Sun at about 67,000 mph.
Running number: miles Earth travels around the Sun while you watch (67,000 mph = 18.6 miles a second).
Frame 0 = a moving subject (the spacecraft slinging around a glowing Earth on its cyan trajectory).
Seamless loop: "...for free." / "That's why" > "To reach Jupiter, this spacecraft first came back to Earth."
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` (sequential, under the
heavy lock) > `render.py concat 2` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 3 Dec 2026)
- **Flyby date and time:** Thu Dec 3, 2026, closest approach 3:14 p.m. EST, west of Africa (JPL news "NASA's Europa
  Clipper Zooming by Earth on Way to Jupiter's Icy Moon",
  https://www.jpl.nasa.gov/news/nasas-europa-clipper-zooming-by-earth-on-way-to-jupiters-icy-moon/ ; Universe Today
  "Slingshot Earth..."; Tech Times Nov 25, 2026: 3:14 p.m. ET = 20:14 UTC; Martin Cid Magazine Nov 27, 2026: over the
  Atlantic, west of Africa). Wikipedia's infobox says 4:15 PM EST; NASA's 3:14 PM is used (caption only).
- **Altitude:** "about 1,951 to 2,144 miles (about 3,140 to 3,450 kilometers) above the surface" (JPL press kit,
  mission overview, https://www.jpl.nasa.gov/press-kits/europa-clipper/mission/ ; range because the exact flyby
  point is tuned in the last weeks); "about 2,000 miles (3,200 kilometers) from Earth" (NASA Science Earth-flyby page
  https://science.nasa.gov/mission/europa-clipper/earth-flyby/ and mission timeline). JPL news: 1,950 to 2,133 miles.
  Video: "about 2,000 miles up". On screen the flyby path is drawn to scale: periapsis = 1.5 Earth radii
  (3,959 + 2,000 miles).
- **Closer than GPS satellites:** GPS satellites orbit "at an altitude of approximately 20,200 km (12,550 miles)"
  (gps.gov Space Segment, https://www.gps.gov/systems/gps/space ; NOAA NGS "What is GPS?": "approximately 12,550 miles").
- **Gravity assist = faster, no NASA number:** NASA says the flyby will "change its path and increase its speed" and
  gives a "propellant-saving boost" (NASA Science, JPL news). JPL press kit: gravity assists "increase Europa
  Clipper's own speed and change its direction". **NASA publishes no speed-gain figure.** Martin Cid Magazine
  (Nov 27) computed ~35.3 to ~39.0 km/s relative to the Sun (+3.7 km/s, ~8,300 mph) from JPL Horizons data; only one
  secondary source, so it is NOT in the video (the voice says "steal some of that speed").
- **Earth's speed around the Sun, about 67,000 mph:** NASA "It's Surprisingly Hard to Go to the Sun"
  (https://www.nasa.gov/solar-system/its-surprisingly-hard-to-go-to-the-sun/): "about 67,000 miles per hour";
  NASA Imagine the Universe "Ask an Astrophysicist" (https://imagine.gsfc.nasa.gov/ask_astro/earth.html): "about
  67,000 mph" / 30 km/s. Running number: 67,000 / 3,600 = 18.6 miles a second.
- **Almost half fuel at launch:** JPL press kit quick facts (https://www.jpl.nasa.gov/press-kits/europa-clipper/quick-facts/):
  "approximately 12,800 pounds ... including about 6,060 pounds ... of propellant" = 47 %. NASA Science "Europa
  Clipper by the numbers" (Oct 14, 2024): ~13,000 pounds with "nearly 6,000 pounds" of propellant. Universe Today:
  "about half of the Clipper's launch mass is propellant". JPL news (Mars flyby, 2025) gives 12,750 pounds.
- **Braking at Jupiter:** NASA Science mission timeline (https://science.nasa.gov/mission/europa-clipper/mission-timeline):
  in April 2030 Europa Clipper "will use its engines as brakes to slow the spacecraft down to match Jupiter's orbit"
  (a ~6-hour burn). JPL press kit: orbit insertion April 11, 2030. "By the numbers": "will fire its engines to enter
  orbit around Jupiter in 2030". Without the Mars and Earth assists it "would require additional propellant ... or it
  would take much longer to get to Jupiter" (JPL "NASA's Europa Clipper Uses Mars to Go the Distance").
- **Total trip about 1.8 billion miles; Mars flyby March 1, 2025, ~550 miles up:** NASA Science Earth-flyby page,
  JPL news, Wikipedia (caption only).
- **Truck example (physics, ideal elastic bounce off a much heavier truck):** relative speed 30 + 50 = 80 mph, the ball
  leaves at 80 mph relative to the truck = 130 mph relative to the road. A gravity assist is the same in the Sun's
  frame: same speed relative to Earth in and out, but Earth's motion adds to it; Earth slows by an unmeasurably tiny
  amount. Shown as an idealized example.
- No politics, no people, no logos or real UIs; NASA named as the operator only (voice: none; screen: "NASA'S EUROPA
  CLIPPER" label). Names of people (none used) would go in the caption.

## Result (3 Dec 2026)
- `videos/060-europa-clipper.mp4`: 28.47 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14.6 LUFS integrated.
- Hook on screen: "TO REACH / JUPITER, / IT CAME BACK." (6 words); voice: "To reach Jupiter, this spacecraft first came back
  to Earth." Stakes beat 2.8 s (punch-in, "THURSDAY, DEC 3", "NASA'S EUROPA CLIPPER"); new shots at 4.4 (2,000 MILES UP),
  6.0 (GPS ring), 7.7 (truck), 10.8 (bounce, 130 MPH), 14.4 (Earth is the truck), 17.1 (67,000 MPH), 19.3 (fuel),
  24.3 (the swing, the answer), 27.6 (hook back = frame 0).
- hookcheck: all PASS (reveal 2.8). brandcheck (neon): all PASS (loop diff 1.7).
- Whisper on the final mix hears every line as written.
- Voice note: "braking" and "breaking" sound the same, so the fuel line used all 5 retakes and kept the best take
  (heard as "saved for breaking at Jupiter", 0.92); the screen says "SAVED FOR BRAKING". Avoid homophones in lines.
