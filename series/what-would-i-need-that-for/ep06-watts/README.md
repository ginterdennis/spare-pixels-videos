# Episode 6: "What would I ever need watts for?" (080, made Dec 11, 2026)

Series "What would I need that for?" #6, for Sun Dec 13, 2026 (YouTube 12:35 Berlin, TikTok 16:25, Instagram 16:55).
File: `videos/080-wwintf-watts.mp4`, 58.97 s, 1080x1920, 30 fps, H.264 + AAC 48 kHz, -14 LUFS target (measured -14.7).
Voice: Fish **ethan** (narrate() printed `voice ethan`), untouched takes, 0.4 s between lines. Style: notebook.
Made by a sub-agent without the usual live script review; the series' writing rules were followed strictly.

## Topic
Electricity: power = voltage x current (P = V x I, "watts are volts times amps") and energy = power x time
("watts times hours is what you pay for"). Built on the episode-5 formula:
1. Hook "What would I ever need watts for?" on the physics homework page (WATTS circled and highlighted; a plug slides
   into the outlet and the space heater starts glowing), the narrator answers "Every time you plug something in." and the
   red stamp EVERY TIME YOU PLUG SOMETHING IN lands at 2.28 s.
2. Example 1: a 1,500 W space heater on a 120 V outlet = 12.5 A; a 1,800 W hair dryer on the same circuit = 15 A more,
   27.5 A in all; running number AMPS ON THIS CIRCUIT with a 0-30 A bar and the 15 A limit; the bedroom breaker clicks
   off; framed as a safety switch that keeps the wires in the wall from overheating.
3. Example 2: one night of the heater, 1,500 W x 8 h = 12 kWh; running number HEATER COST TONIGHT climbs with the clock
   (10 PM - 6 AM) to $2.18; x 18 cents (US average) = $2.18 a night, x 30 = $65 a month.
4. The decision: SAVES MONEY IF you turn the thermostat down and heat only your room (DOE) / JUST ADDS IF the whole house
   stays warm too (+$65 a month).
5. Adult beat: your first apartment's electric bill has your name on it (watts x hours x price).
6. Takeaway: "So next time something makes heat, check the watts before you plug it in." (a rating label, 1500 W ringed),
   which runs into the hook: seamless loop.

## Facts (checked Dec 11, 2026)
- Bedrooms and living rooms are usually on 15-amp circuits, kitchens and bathrooms on 20-amp; an overload heats the
  breaker's strip until it trips: https://www.familyhandyman.com/article/how-circuit-breakers-work/
- An overloaded circuit can overheat and start a fire; breakers cut the power when a circuit exceeds its capacity:
  https://www.ahs.com/home-matters/repair-maintenance/room-circuit-overload-how-to-fix-an-overloaded-circuit/
- Hair dryers use about 1,500-2,000 W, ~1,800 W on average:
  https://www.energysage.com/electricity/house-watts/how-many-watts-does-a-hair-dryer-use/
- Space heater 1,500 W (the usual plug-in maximum) = 12.5 A at 120 V.
- US average residential price, Sep 2026 (latest month): 18.17 cents/kWh (EIA Electric Power Monthly, Table 5.6.A):
  https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a
- Small space heaters "can be less expensive to use if you only want to heat one room"; plug them straight into the
  wall (DOE Energy Saver): https://www.energy.gov/energysaver/small-space-heaters
- US Fire Administration (ready.gov flyer): "Plug space heaters directly into wall outlets, don't use an extension
  cord or power strip": https://ready.gov/sites/default/files/2023-12/ready-gov_winterready_portable-heater-fire-safety_flyer.pdf
  (not in the video; in the captions/description).
- Simplified: a breaker trips on sustained overload (a short spike may not trip it at once); the cost leaves out
  fixed bill charges and varies by state; 30 nights a month.

## Build
```
python3 words.py                       # Fish ethan takes + Whisper word times -> words.json (cached per voice)
python3 render.py stills               # stills.jpg (look at it)
python3 render.py part 0 2 & python3 render.py part 1 2 & wait; python3 render.py concat 2
python3 audio.py                       # bed + SFX + narrator -> v080.wav (prints the voice)
bash mux.sh                            # -> videos/080-wwintf-watts.mp4 (loudnorm -14, 48 kHz)
python3 kit/hookcheck.py videos/080-wwintf-watts.mp4 --hook "What would I ever need watts for?" --reveal 2.28
python3 kit/brandcheck.py videos/080-wwintf-watts.mp4
```
(Run the heavy steps under `flock /tmp/claude-0/heavy.lock` when other agents share the machine.)
New in this episode: Kalam's "1" reads like an "I" ("15 A" looked like "IS A"), so `render.py` wraps `hand()` and
draws a small foot under every "1" (also patched into `notebook`/`epkit` for this episode only). Reusable doodles:
`outlet`, `heater` (+ periodic `heat_waves`), `hair_dryer`, `breaker_panel`, `clock` (night wedge), `house` (warm/cool
rooms), `thermostat`, `cord`, `plug`.
Checks: hookcheck H1 fails on purpose (7-word series hook), H2/H3/H4/H6 pass; brandcheck all passed (icon 1.00, loop
diff 1.0, no neon).
