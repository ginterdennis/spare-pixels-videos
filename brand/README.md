# Sigmoid Horizon: brand rules for every video (updated 5 Dec 2026)

> **5 Dec 2026 (user): the neon look is halted.** "We gotta halt the neon look for now. It's synonymous with AI slop content ... Instead, we will be using a style which fits the video the best. The topic of the video. We will avoid this neon style ... we'll keep experimenting." This file replaces the Neon Eclipse spec of 28 Nov. Where an older rule (CLAUDE.md, GROWTH.md, VIEWS.md, HOOKS.md, the series README, a scheduled task's prompt, the design system or the brand kit canvas) still says neon, this file wins.

The account is **Sigmoid Horizon**, tagline "The shape of what's next." Topics stay the same (maths, technology, business, science, energy; AI low-key; no politics). What changed is the look: there is no house style for videos any more. Each video is drawn in the style that fits its topic, and we keep testing styles against the numbers.

- Brand decisions: Claude project doc `claude/brand-sigmoid-horizon.md`.
- Here: `logo/` (the generic channel icon since 5 Dec, SVG + a 1000 px profile PNG; `logo/profile-options/` has the other candidates), `retired-neon/` (the old Neon Eclipse logo, graphics and reference frames, for re-renders of old videos only), `tokens.json` (the old neon tokens; not a palette for new videos).
- The design system (https://claude.ai/artifact/PTiYzXYNhYDdL9zgrxrLk6) and the brand kit canvas (https://claude.ai/artifact/Dz6MBS8h84uteSxtT7Eu4Y) still show the Neon Eclipse identity. Don't copy their video look; the new icon is in the canvas's profile pictures page.

## Never (new videos, captions, thumbnails)
- **The Neon Eclipse look:** a void/near-black ground with sparse stars, glowing magenta / ultraviolet / cyan lines, the eclipse gradient (`#FF2FD0` > `#B05CFF` > `#22E6FF`), the pink sun ring, the glowing S-curve trajectory, the horizon arc, gradient hook words, the Business series' neon night theme (`LOOK = 'neon'`).
- **Anything else that reads as "AI aesthetic":** neon glow and bloom, lens flares, purple-blue space gradients, holographic or chrome text, circuit-board patterns, sci-fi HUDs (the cockpit look of 042 stays retired), glowing particles as decoration, glossy generic 3D "tech" scenes.
- Still: pixel looks (user, 22 Nov), the old navy-and-gold look, copyrighted characters, real brand UIs, real people's faces, emoji or arrows inside the video (the fonts are Latin subsets).

## The rule: the topic picks the look
Before the script turns into scenes, decide the style from the subject: what would this story look like if a good illustrator drew it for a magazine, a museum or a classroom? Write the choice and the reason in the video's `tests/<id>-<slug>/README.md` and in `posts.csv` (style column / notes).

Starting points (not a fixed list; pick, combine, invent):

| Topic | Style ideas |
|---|---|
| Wildlife, biology, nature | field-journal ink and watercolor, natural-history plate, museum diorama |
| Space, astronomy | vintage star-atlas print, observatory chart, mission-patch flat graphics, paper planetarium (no neon glow) |
| Money, business, prices | receipts, ledgers, price tags, paper cut-out, the Business paper look |
| Engineering, physics, how things work | blueprint, workshop/technical drawing, cutaway illustration, clean 3D with real materials |
| Maths, logic, puzzles | chalkboard, graph paper, whiteboard marker, puzzle-book print |
| Energy, weather, climate data | bold flat infographic colour, newspaper weather page |
| Tech, gadgets, the internet | flat product illustration, exploded-view diagram, 90s manual |
| Everyday life, food, holidays | paper cut-out, flat illustration, comic panels, stop-motion look |
| Big numbers, records, history | newspaper / archive print, almanac page, museum label |

Styles already tried and their numbers: GROWTH.md format scoreboard (style column). Whiteboard 052, flat rainbow sim 054, bold flat colour 055, chalkboard 058, clean 3D 061, blueprint 064, paper cut-out 067, Business paper look (022, 047-065), homework notebook (068; the fixed look of the YouTube series "What would I need that for?", `series/what-would-i-need-that-for/notebook.py`).

## Keep experimenting (the data decides)
- Every video logs its style. Each report compares styles on hold1 / hold3 / hold10, average watch, full watch and views against the 5,000 bar.
- A style that clearly loses people early gets dropped; one that wins gets reused for that kind of topic, not for everything. No style becomes the new house look just because it worked once.
- The "Is this a business?" series stays in its warm paper look (`LOOK = 'paper'`) because it holds best; a case may try another style if it fits that story better, logged as a test.

## What stays the same on every video
1. **The channel icon** (since 5 Dec 2026: the generic icon, a flat charcoal disc with a white S-curve rising off a horizon line, `logo/sh-icon.svg`, `kit/brand.py` `icon` / `watermark`): top right at x 862, y 236, 128 px on every frame (`brand.watermark(cv)`), or at the start of the series row in the Business series (x 48, y 196, 76 px, `public/sh-icon.svg`). `light=True` gives ink on paper if the dark disc fights the style. No other logo or brand graphic in the video.
2. **Safe zone:** text inside x 90-930 and y 220-1500 (platform UI covers the rest).
3. **Seamless loop** (VIEWS.md V6): the last frame is frame 0; anything that moves on its own is periodic over the length.
4. **Type:** readable first. Pick fonts that fit the style from `kit/fonts` (Inter for captions and body, JetBrains Mono for numbers; Permanent Marker for marker/whiteboard, Pacifico sparingly; Unbounded only where its wide shapes suit the style). Add a free (OFL) font to `kit/fonts` if a style needs one, with its licence noted in `kit/fonts/README.md`.
5. **Frame 0, hooks and pacing:** HOOKS.md and VIEWS.md (a moving subject on frame 0, max 6 hook words, a new shot every ~3 s, one question answered at the end). The hook no longer has a "gradient word"; emphasise one word in a way that suits the style (colour, underline, circle, stamp).
6. **Topics:** maths, technology, business, science and energy. AI stays low-key. No politics. No asks (no like, follow, share, save or subscribe).
7. **American audience first** (next section).
8. **Before scheduling:** `python3 kit/brandcheck.py videos/<file>.mp4` must pass (B2 icon, B4 loop, B5 no neon), next to `kit/hookcheck.py`. `--style free` is still accepted and means the same; `--style neon` is retired and refuses to run.

## American audience first (user, 29 Nov 2026)
The user: "Make sure the videos are catered towards an American audience first ... we use dollars, we use the imperial system ... the U.S. stuff first." Every new video, caption and YouTube description follows this.
- **Money:** US dollars (`$`), with US prices and amounts that feel real to an American (rent, wages, store prices, US-style businesses). Convert, don't just swap the symbol: a 10 euro part becomes a realistic US price, and checked prices come from US sources. Write `$1,000.50`. The voice says "dollars". No `€`, `EUR` or "euros" anywhere.
- **Units:** imperial first: feet, inches, miles, pounds, ounces, gallons, `°F`, mph, square feet, miles per gallon. Metric or SI only where it is the science standard (nanometers, joules, watts, kWh, volts), and then add an everyday US comparison (football fields, school buses, gallons of milk). No kilos, meters, litres or `°C` as the main unit on screen or in the voiceover.
- **Dates and time:** month/day/year (`11/29/2026`, "Nov 29"), 12-hour clock with AM/PM, US time zones (ET, CT, PT) when a time is named.
- **Words and spelling:** American English (color, center, apartment not flat, elevator not lift, sidewalk, trash, gas, cell phone, soccer; the first floor is the ground floor). Short plain sentences as before.
- **References:** US places, brands, stores, sports, holidays (Thanksgiving, Black Friday), school and work life. Pick current-affairs explainers that matter to Americans first, still with no politics.
- **Numbers:** short scale (billion = 1,000 million), commas for thousands. Spell numbers and units out the way an American says them ("sixty-eight degrees Fahrenheit"); the Whisper check must hear them.
- **Fact checks:** prefer US sources (US agencies, US price data) for prices, laws and rules of thumb; say when a number is a US figure.
- **Queue audit:** before a video that is already made goes out, check it for `€`, kilos, meters, `°C`, `DD.MM` dates and non-US wording; re-render it if it fails. Already published videos stay as they are. Posting times are still on the Berlin clock until the user says otherwise.

## How, per engine
- **skia-python / PIL videos** (explainers, trend videos): draw the style yourself in the video's own `render.py` with its own palette. From `kit/brand.py` use only the neutral pieces: `watermark` / `icon`, `text` / `label` (pass `rgb=`), `SAFE`, `new_frame`, `to_pil` / `to_rgb`, `sigmoid_pts` / `path_of` / `circle_path`. Its neon pieces (`ground`, `horizon`, `trajectory`, `eclipse_ring`, `glow_stroke`, `gradient_text`, `hook`, `frame0`, `data_frame`, `chapter_frame`, `sponsor_frame`, `icon_neon`) are for re-rendering old videos only. `kit/hook.py` (`stamp`, `countdown`, `hook_sfx`) still works; restyle its panel colours to the video's palette instead of the night panel.
- **041 / 042 explainer engine** (`tests/041-p-vs-np/`): the scene and camera code can be reused; its neon 3D style and the cockpit HUD are retired, so give it a new style.
- **"Is this a business?" (Remotion):** `LOOK = 'paper'` in `series/is-this-a-business/src/theme.ts`. Never `'neon'` for a new case. In new scenes use only `C.*`, `BRAND.*` or `nc(paperHex, neonHex)`, never a bare hex (see the series README); copy the newest case as the template.
- **Blender:** real materials and lighting that fit the story (wood, metal, paper, water, daylight); no emissive neon worlds. The icon goes on as an overlay (`kit/brand.py` `watermark`).

## Videos made before 5 Dec 2026
- Published videos stay as they are.
- Already queued: 066 "How old is this fish?" (neon) goes out as queued by the user's call (5 Dec). 062, 064, 065 and 067 are non-neon but carry the old neon icon in the corner; they go out as queued and are not re-checked.
- YouTube backlog: don't send neon-look videos (040, 041, 042's neon 3D version, 044, 046, 050, 053, 057, 060, 063, 066, the neon Business cases 034/038/043/045/048 and the neon-only versions of 047/049/051) to YouTube any more; pick non-neon videos instead.
