# 074 "Sleep math" (made with the user in chat, 5 Dec 2026; posted Thu 10 Dec, TikTok 22:55 Berlin right after 073)

A sleep explainer the user asked for, made in chat. Per the user it ignores the account's style rules: a cute, happy look
with a round mascot in a nightcap and a sky that keeps changing between day and night behind every scene. Narrator: Fish Official "Ethan" (user's pick on 10 Dec, after hearing Gregory, Sawyer, Jordan and Ethan; v2 had A+),
phrase captions and one script of 16 full sentences (`lines.py`, approved by the user). v1 had keyword-style
lines and squeezed pauses, so the user had it rewritten; the rules that came out of that are in the Claude project doc
`claude/narration-rules.md`. No channel icon and no seamless loop (the user waived the style guidelines for this video),
so `kit/brandcheck.py` B2/B4 do not apply.

Scenes:
1. Hook: the mascot wakes up at sunrise; a counter shows "WAKING HOURS PER HOUR OF SLEEP 1.7".
2. A 24-hour ring: sleep from 10 PM to 7 AM and awake for 15 h. A token spins around the ring and the sky follows its
   hour (time-lapse). Bedtime then slides to 1 AM, so the counter goes from 1.7 to 3.0, with suns per moon in a card below.
3. Guidelines: a 4-11 h ruler (too little / sweet spot / fine for some), AASM/SRS 7+ h, NSF ranges by age on the same
   scale, and the health risks under 7 h.
4. A ringing alarm clock at 7:00 AM and a Mon-Sun strip; "anchors your body clock".
5. A week chart (clock time vs fixed 7 AM wake line). Nights fill as the sky goes dark and back to dawn, the
   sleep-pressure meter fills by day, and the bedtimes swing 5 h, 8 h 30 m, 7 h, 7 h 45 m, 7 h 15 m, 7 h 30 m, 7 h 30 m
   (labelled "simplified model").
6. End: the mascot stretches at sunrise, with sources and "Not medical advice".

## Build
```bash
bash ../../setup.sh                       # voice A+
python3 words.py                          # Fish ethan takes via vo.py (voice.use("ethan"), untouched takes) -> words.json
python3 timing.py                         # -> rm/src/timing.json (line times, script words aligned to Whisper, captions)
cd rm && mkdir -p public && cp <fredoka 500/600/700 + nunito 700/800/900 woff2 from @fontsource> public/ && npm ci
npx remotion bundle src/index.ts --out-dir build && node stills.mjs 0 10 20 30 40
npx remotion render build SleepMath out/silent.mp4 --browser-executable=$CHS --concurrency=2 --crf=16 --x264-preset=veryfast
cd .. && python3 audio.py                 # music (C G Am F, 100 bpm, plucks + glockenspiel), SFX, narrator -> score.wav
# then the Remotion full-range -> tv-range conversion and the mux at 48 kHz, -14 LUFS (tests/015-no-yellow/README.md)
```

## Facts (checked 5 Dec 2026)
- 9 h of sleep leaves 15 h awake: 15 / 9 = 1.67, about 1.7 waking hours per hour of sleep. 6 h leaves 18 h: 18 / 6 = 3.
  That is 1.8 times as many, so the script says "almost doubled", not "doubled".
- Adults should sleep 7 or more hours a night on a regular basis. Sleeping less than 7 h regularly is associated with
  weight gain and obesity, diabetes, hypertension, heart disease and stroke, depression and a higher risk of death.
  AASM and SRS consensus statement, J Clin Sleep Med 2015;11(6):591-592, https://aasm.org/resources/pdf/adultsleepdurationconsensus.pdf
- NSF recommended ranges: teens 14-17: 8-10 h, young adults 18-25 and adults 26-64: 7-9 h, 65+: 7-8 h. NSF's 10-year
  review (June 10, 2026) reaffirmed them with no changes. https://www.thensf.org/sleep-duration
- The body clock is guided by the wake-up time rather than the bedtime (Dr. Jason Ong, Headspace sleep course). A
  wake-up time that is the same every day, work days and days off alike, drives the brain to feel sleepy around the same time each
  evening (Cleveland Clinic, Jan 2025). Waking at the same time builds sleep pressure, so you get sleepy around the same
  time (NPR, Nov 30, 2026).
- Sleep pressure (homeostatic sleep drive) builds up the longer we are awake and goes down during sleep (CDC NIOSH
  training for nurses, module 2).
- The week of swings that settle down is an illustration of that mechanism, not measured data; it is labelled on screen.
