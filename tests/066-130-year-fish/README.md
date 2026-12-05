# 066 "How old is this fish?" (NEWS, daily current-affairs explainer, made 5 Dec 2026 for Sun 6 Dec)

SCIENCE tag, Neon Eclipse (`kit/brand.py`), voice A+ tightened +10 % (`vo.py`), 24.8 s, word-by-word captions (A8),
stakes beat at 1.50 s (A9). TikTok Sun 6 Dec 16:25 Berlin, IG 16:55, YouTube 18:45.

News peg: a US story that works anywhere. Blue suckers (*Cycleptus elongatus*) in Montana's Upper Missouri River live
up to about 130 years, more than three times the old estimate of about 40. The oldest hatched around two years after
Montana became a state (about 1891), roughly 20 years before the Titanic sank. Ages come from ear stones (otoliths),
counted like tree rings, and were checked with the carbon-14 spike from the 1950s-60s nuclear tests.
**Freshness:** the paper came out Nov 18, 2026 (Communications Biology) with a University of Minnesota release on Nov 20;
it went around this week (Daily Galaxy and A-Z Animals Dec 2, ScienceDaily Dec 4). The voice makes no "this week"
claim; the caption gives the dates. Picked over the strictly newer stories of Dec 3-5 because it has by far the
biggest "wait, what?" for a stranger in 2 seconds (a fish older than the Titanic) and an everyday example everyone
knows (tree rings). Looked at and not used: asteroid 2026 WZ4 passing at about half the Moon's distance on Dec 4
(routine: 2026 WA came closer on Nov 17; a fourth space story in a row after 057/060/063), WMO's record El Nino
lasting to March 2027 (Dec 3; climate, slower to grasp), the leads from earlier this week (super ice, Moon potatoes,
$325 trillion soil), the gorilla "living ladder" (Nov 17) and the "impossible" triple star (Nov 30).

Question (V1, a viewer task): how old is this fish? Answer in the last ~7 s: 130 years (on "130" at 18.10 s), then the
kicker "most fish they studied were over 90" and "So guess again:" runs into the hook.
Everyday example (041 playbook): a tree grows one ring a year > this fish does too, in a tiny stone in its ear > to
check the count, the carbon-14 spike from the nuclear tests sits in exactly the rings for those years > 130.
Running number from frame 0: AGE IN YEARS, 0 > races to 40 on the stakes beat ("40 YEARS?") > past it while the
voice says "Not even close" > climbs through the tree, the ear stone and the ring count > lands on 130 on "130" >
rewinds to 0 in the last 0.8 s (the loop).
Frame 0 = a big neon blue sucker (1,000 px, diagonal, swimming against a flowing current, tail beating) filling the
frame under the hook "HOW OLD IS / THIS FISH?". Seamless loop: "...So guess again:" > "How old is this fish?".
Build: `python3 words.py` > `python3 render.py stills` > `render.py part 0 2` + `part 1 2` (in parallel, under the
heavy lock) > `render.py concat 2` > `python3 audio.py` > `bash mux.sh`.

## Facts (checked 5 Dec 2026)
- **Up to 130 years; old estimate about 40; close to 50 fish; more than 60 % over 90; oldest hatched ~2 years after
  statehood, ~20 years before the Titanic; otolith layers counted "like the rings on a tree"; bomb-radiocarbon check.**
  Primary: University of Minnesota research brief on EurekAlert!, "A fish as old as Montana - the blue sucker
  discovered to live well over 100 years" (released Nov 20, 2026; article published Nov 18, 2026):
  "living up to 130 years", "more than triple the previous estimate of around 40 years", "samples of close to 50 fish",
  "more than 60% of the blue sucker individuals were older than 90 years of age", "the oldest one hatched around two
  years after Montana became a state", "like 20 years before the Titanic sank", "count the layers, like the rings on
  a tree", "Bomb radiocarbon dating is one of the best ways to age-validate long-lived organisms."
  https://www.eurekalert.org/news-releases/1152855
  Paper: Lackmann, Andrews, Holmquist, Haghipour, Grisak, Webb, Clark, Shattuck, "Bomb-radiocarbon validated otoliths
  reveal 130-year lifespans and declining recruitment for blue sucker Cycleptus elongatus of the Upper Missouri River,
  Montana, USA", Communications Biology (2026), DOI 10.1038/s42003-026-11219-3 (the nature.com page itself was not
  opened; title, DOI and authors from the release and ScienceDaily).
  Same numbers: ScienceDaily (Dec 4, 2026), https://www.sciencedaily.com/releases/2026/12/261201200715.htm ;
  The Daily Galaxy (Sarah Jones, Dec 2, 2026), https://dailygalaxy.com/2026/12/montana-fish-older-than-titanic/ ;
  A-Z Animals (Dec 2, 2026), https://a-z-animals.com/blog/a-montana-river-fish-was-long-believed-to-live-40-years-new-otolith-counts-put-the-oldest-blue-suckers-at-130/
- **Paper details (secondary, Martin Cid Magazine, Nov 21, 2026, reading the paper):** earlier studies gave maximum
  ages of 42 and 61 years; the oldest fish was 131; 42 fish aged; half were 99 or older; the radiocarbon rise appeared
  in the growth bands the counts dated to the late 1950s; in a 119-year-old fish the samples traced the whole bomb
  signal (low, peak, slow decline); Fort Peck Dam (1940), Canyon Ferry (1954), Tiber (1956).
  https://www.martincid.com/science/blue-sucker-130-year-lifespan-missouri-river-dams/
  These differ slightly from the release ("close to 50", "more than 60 % older than 90"); the video uses only the
  release's numbers (130, about 40, most over 90). The caption names the 42/61 earlier maxima.
- **Carbon-14 almost doubled by the tests:** Wikipedia "Bomb pulse": testing "followed by an almost doubling of the
  relative concentration of 14C in the atmosphere"; used "to validate otolith annuli" in many fish species,
  precision "typically within +/-2 years". https://en.wikipedia.org/wiki/Bomb_pulse
  NOAA Global Monitoring Laboratory, "The Bomb Spike": 14CO2 rose rapidly through the late 1950s and early 1960s;
  "The last tests were just before the treaty went into effect in late 1963, when the highest 14C levels are seen."
  https://gml.noaa.gov/ccgg/isotopes/bombspike.html
  Screen: "ALMOST 2X"; the chart (1930-2010, peak 1963-64, slow decline) is a schematic of the northern-hemisphere curve.
- **Montana statehood Nov 8, 1889** (US Senate, "Montana timeline", https://www.senate.gov/states/MT/timeline.htm ;
  Proclamation 293, https://www.presidency.ucsb.edu/documents/proclamation-293-admission-montana-into-the-union),
  so "about 1891" on screen. **Titanic sank Apr 15, 1912** (Britannica, https://www.britannica.com/topic/Titanic ;
  History.com, https://www.history.com/this-day-in-history/april-15/titanic-sinks).
- **The fish:** Wikipedia "Blue sucker": elongated body, small head, downward (inferior) mouth, long falcate dorsal fin,
  forked tail; about 30 in long on average (record 33 in). https://en.wikipedia.org/wiki/Blue_sucker (drawing only).
- **Not confirmed / our choices:** the fish, the tree slice, the ear-stone slice and the chart are drawings, not
  samples or real data plots; the slice shows 130 rings with the marked band at the rings for 1955-1966 (counted from a
  1891 hatch), schematic. "40 years, biologists thought" = the release's "previous estimate of around 40 years" (one
  earlier study had 61, said in the caption). "Nuclear tests of the 1950s" = the release's "mid-to-late 1950s and early
  1960s" (caption: 1950s-60s). "They marked everything alive" = bomb carbon entered every living thing that grew then
  (fish otoliths take it up from the water). "Most fish they studied were over 90" = more than 60 % (release). The
  AGE IN YEARS counter's pace is illustrative; only 40 (stakes beat) and 130 (answer) are data.
- No politics, no people, no logos or real UIs. Researchers (Alec Lackmann, UMN Duluth; Luke Holmquist, Montana FWP;
  Allen Andrews, University of Hawai'i at Manoa) are caption credit only.

## Script (voice A+, +10 %, pauses <= 0.24 s; the last line runs into the first)
| key | line | starts |
|---|---|---|
| hook | How old is this fish? | 0.00 |
| old | 40 years, biologists thought. Not even close. | 1.52 |
| tree | Think of a tree. It grows one ring every year. | 4.28 |
| ear | This fish does too, in a tiny stone inside its ear. | 6.91 |
| check | To check the count, scientists used the nuclear tests of the 1950s. | 10.25 |
| mark | They marked everything alive, right in the rings for those years. | 14.02 |
| answer | This fish is 130 years old. It hatched before the Titanic sank. | 17.50 |
| loop | Most fish they studied were over 90. So guess again: | 21.63 |

## Shots (every visual on its Whisper word time, `timing.A`)
- 0.00 frame 0: the fish (diagonal, 1,000 px) swimming against the current, hook "HOW OLD IS / THIS FISH?" (5 words),
  SCIENCE tag, AGE IN YEARS 0 (racing), horizon with the sun ring, icon top right. Sound hit at 0.00.
- 1.50 stakes beat (A9): punch-in on the fish, "40 YEARS?" stamp, the counter hits 40; 3.25 the stamp is struck
  through and the counter runs past 40; 3.54 "NOT EVEN CLOSE."
- 4.23 new shot: a cut tree trunk, "THINK OF A TREE."; rings grow outward one by one from "grows"; 5.66
  "1 RING EVERY YEAR".
- 6.86 new shot: the fish's head close up, x-ray (skull, spine); 8.57 the ear stone glows, sun-pink ring,
  "EAR STONE", "A TINY STONE IN ITS EAR".
- 10.20 new shot: the stone grows into its slice (130 rings, the counted ones lit cyan, a count cursor);
  "CARBON-14 IN THE AIR" chart; 12.03 "NUCLEAR TESTS" and the spike; 13.3 peak marker "ALMOST 2X";
  14.10 the rings for those years turn sun-pink, a dashed link from the spike to them; 16.10 "COUNT CONFIRMED" + check.
- 17.45 back to the fish; 18.10 "THIS FISH IS 130 YEARS OLD" (counter lands on 130); 19.64 "HATCHED ABOUT 1891";
  20.44 "TITANIC SANK IN 1912"; 21.63 "MOST FISH THEY STUDIED: OVER 90" with a ghost school behind.
- 23.90 the hook returns, the counter rewinds to 0, the zoom eases out; 24.80 = frame 0.
- Captions (A8): Inter Black, up to 90 px, 1-3 words per chunk, centered at y 1352 on a dark panel, the spoken word in
  cyan and 6 % larger; none during the hook line and none in the last 0.45 s (loop seam).

## Result (5 Dec 2026)
- `videos/066-130-year-fish.mp4`: 24.80 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14.6 LUFS integrated.
- hookcheck `--hook "HOW OLD IS THIS FISH?" --reveal 1.5`: all PASS (5 words; motion 7.9/5.4/22.9; peak -1.9 dB;
  reveal 1.5 s; contrast 45). brandcheck (neon): all PASS (border 0.01, icon 1.00, off-brand 0.0 %, loop diff 1.5).
- Whisper on the final mix hears every line as written.
- Voice notes: "used the" was heard as "use the" in 3 takes (take 4 passed); "fish does" once as "fished us".

## What this video tests
- A9/A8 again on a non-space subject: frame 0 = a big moving animal filling the frame + a 5-word question; the stakes
  beat is the wrong answer ("40 YEARS?") at 1.50 s. Judge: hold1 >= 70 %, hold3 >= 50 %, hold10 >= 25 %.
- A running number the viewer can watch climb past the old guess (VIEWS.md V3) on a news explainer.
- A US story (Montana) that needs no US knowledge: does the German-speaking test batch hold as well as on 063?
