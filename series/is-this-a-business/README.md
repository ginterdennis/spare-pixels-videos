# "Is this a business?" (story series in cases, one new case a day since 26 Nov; case 1 = laundry, Parts 1-5; case 2 = the parcel; case 3 = locked out). Case list: `CASES.md`

Inspired by the format of an illustrated "would anyone pay for this?" story series the user sent on 20 Nov 2026. Our story, character, art and music are original.
How it works: Part 1 tells an everyday problem as a micro-story, Part 2 shows a small fix, Part 3 asks whether people would pay for it. Each part ends on a "Next · Part n" card.

**Story:** Jonas lives on floor 4. The house's only washing machine is in the basement (80 stairs each way, 16 per floor).

| Part | File | Length | Hook on frame 0 | Ends with |
|---|---|---|---|---|
| 1 | `videos/022-biz-part1-laundry-stairs.mp4` | 27.0 s | "How one load of laundry became 640 stairs." (counter 0 → 640) | Next · Part 2: "Could a tiny sensor end the stair trips?" |
| 2 | `videos/023-biz-part2-sensor.mp4` | 25.4 s | "A €10 box on the washer. It feels the shaking." | Next · Part 3: "Would 10 flats pay €1 a month for it?" |
| 3 | `videos/024-biz-part3-would-they-pay.mp4` | 22.8 s | "Would 10 flats pay €1 a month for this?" | "Comment YES or NO. If YES wins, Jonas builds it." (sets up a Part 4) |
| 4 | `videos/030-biz-part4-wifi.mp4` | 25.6 s | "Jonas built it. Day one: silence." (voiced A+) | Next · Part 5: "The landlord found out." |
| 5 | `videos/033-biz-part5-landlord.mp4` | 25.2 s | "The landlord found the box." (voiced A+) | CASE 1 · CLOSED: "Next: a new problem. Is THAT a business?" |
| C2 P1 | `videos/034-biz-case2-parcel.mp4` | 26.5 s | "How one parcel visited 7 flats." (voiced A+) | Next · Part 2: "One box by the front door?" |
| C3 | `videos/038-biz-case3-locked-out.mp4` | 26.7 s | "How one door click became €240." (voiced A+) | CASE 3 · YOUR CALL: "Is this a business? YES or NO?" + "New case tomorrow. Follow." |

Part 1 beats: taken (no idea how long) → back an hour later: done, but someone's wet laundry is inside → waits 20 min → moves it out, starts his load → 10 minutes late, someone moved HIS laundry ("was in my way!") → 4 trips, 640 stairs → "Now picture 10 flats. One machine."
Part 2 beats: sensor feels shaking = running, still = done → Jonas checks the app first (BUSY → FREE) → loads and scans the QR sticker so the load is his → phone buzzes when done, nudges again if he is slow → 2 trips, 320 stairs.
Part 3 beats: receipt (Wi-Fi chip €6.25, motion sensor €3.40, ~€10; 10 flats × €1 = €10/month, paid off in month 1) → the house votes from their doors (7 yes, 2 no, 1 "can it find my lost sock?") → "Would YOU pay €1?"

## Look
**Since 28 Nov 2026: the neon night version (user's choice), `LOOK = 'neon'` in `src/theme.ts`.** The same house and cast at night: lavender line art on dark walls, Jonas in cyan, the brand UI (night caption cards with a violet glow, the brand icon starting the series row, mint and cyan pills in JetBrains Mono, a mono counter with the eclipse gradient, sun-pink tags, a night end card in Unbounded). In new scenes use only `C.*`, `BRAND.*` or `nc(paperHex, neonHex)`; `C.white` is a night panel, `C.ink` the light line/text colour, `C.shade` dims. Rules: `brand/README.md`; references: `brand/reference/business-neon-*.jpg`. `public/night.png` is the background, `public/sh-icon.svg` the icon.

034 (case 2) and 038 (case 3) were re-rendered in the neon look on 28 Nov before they went out (`videos/034-biz-case2-parcel-neon.mp4`, `videos/038-biz-case3-locked-out-neon.mp4`; same timeline, v3 audio stream-copied). On a night panel use `nc(C.navy, BRAND.haze)` for secondary text, and `nc('Npx Npx 0 ${C.ink}', HARD_SHADOW)` instead of a hard ink shadow.

The original look (parts 1-5 as posted; `LOOK = 'paper'`): warm paper background, navy ink outlines (6 px), gold/teal/coral accents, Inter ExtraBold captions in white cards with a hard shadow, Silkscreen for the series pill, stairs counter and labels. Palette in `src/theme.ts`. Cast: Jonas (gold hoodie, curly hair) and 9 neighbours (`NEIGHBOURS` in `src/Part1.tsx`; the pink one in 4B is whose laundry Jonas moved).

## Facts (checked 20 Nov 2026)
- A flight of stairs between floors typically has 13–18 steps; we use 16 per floor (angi.com, gambrick.com).
- DIY washer-done detectors use an accelerometer/vibration sensor on top of the machine plus an ESP32 (Instructables "Washing Machine Notification Sensor", Hackaday, Home Assistant community).
- Prices: ESP32 dev board €6.25–8.93 (Waveshare); MPU-6050 module €3.40 (openelab) / €4.28 (joy-iT). Hence "~€10 in parts".
- The vote in Part 3 is fiction (Jonas's house), not survey data.
- Part 4 (checked 24 Nov 2026): concrete floors and slabs absorb a lot of 2.4 GHz Wi-Fi (Keenetic's attenuation table: concrete floor/ceiling ~15-25 dB, reinforced slab ~20-25 dB, approximate), which is why basements often have no signal. ESP-NOW lets ESP32 boards talk to each other directly without a router (Espressif developer blog, "ESP-NOW for outdoor applications"), so a second ESP32 with Wi-Fi reach can pass the message on. The video names no protocol or dB number, only "a second €6 chip passes the message upstairs".

## Build
```bash
cd series/is-this-a-business
cp ../../kit/fonts/{Inter-Black,Inter-ExtraBold,Inter-Bold,Silkscreen,Silkscreen-Bold,Pacifico,JBMono-Bold,JBMono-SemiBold,Unbounded-ExtraBold,Unbounded-Black}.ttf public/
npm ci
npx remotion bundle src/index.ts --out-dir build
node stills.mjs Part1 0 3.6 15 20        # check frames first (stills/)
CHS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render build Part1 out/part1_silent.mp4 --browser-executable=$CHS --concurrency=2 --crf=16 --x264-preset=slow
python3 audio1.py                         # score + sfx from the kit, synced to src/part1.json (Part 4: audio4.py, voiced)
bash finish.sh 1                          # full -> standard range, mux at 48 kHz, -14 LUFS -> out/part1.mp4
```
Each part renders in under a minute on the 2-CPU box. All scene times live in `src/part<n>.json`, read by both the video and `audio<n>.py`.

**Narrator (from Part 4, 22 Nov 2026):** voice A via `kit/voice.py`. Write the lines first, `python3 ../../kit/voice.py measure "..."`, set the `part<n>.json` scene times so each line fits its scene, and call `narrate(m, cues)` last in `audio<n>.py`. Parts 1-3 were timed for silence and stay as they are. Upload with `isAiGenerated: true`.

## Suggested captions
- Part 1: "One load of laundry. 640 stairs. Which neighbour are you: 1, 2 or 3? (1 leaves it in, 2 moves it out, 3 writes the note) #laundry #apartmentlife #relatable #startupideas #isthisabusiness"
- Part 2: "A €10 sensor vs 640 stairs. Would you use it? YES or NO #laundry #smarthome #esp32 #startupideas #isthisabusiness"
- Part 3: "7 of 10 flats said yes. Would YOU pay €1 a month? Comment YES or NO. If YES wins, Jonas builds it. #startupideas #buildinpublic #laundry #apartmentlife #isthisabusiness"

Part 4 beats (voiced, A+): DAY 1, the box goes on the running washer, phone: NO SIGNAL (2.35 s) → the app said FREE, 4B walks down (WASTED STAIRS counter), "BUSY?!", walks back up: 160 stairs for nothing → Jonas walks down from 4A, the Wi-Fi bars die floor by floor, "Concrete eats it." (slabs flash) → a second €6 chip above the basement door, the signal hops up, bars back to 4, "+1 LOST SOCK FOUND" (Part 3 callback) → first ping goes to 1A, who voted NO → end card "NEXT · PART 5: The landlord found out." Loops into the basement.
Part 4 uses `LabelFont` = 'sans' everywhere (pill, tags, door/floor labels, washer display in JBMono, phone header): no pixel font (user rule 22 Nov). Parts 1-3 are unchanged (the context defaults to the pixel font).

## Part 4 (promised in Part 3; done 24 Nov as 030)
If the comments lean YES: "Jonas builds it": the box being put together (ESP32 + accelerometer), a test run, the first real ping, and the first month's numbers. Reuse `Washer` (sensor + QR props), `Phone` and the overview.

## Part 5 (done 25 Nov as 033): finale of case 1
Beats (voiced A+, timing `src/part5.json`, code `src/Part5.tsx`, `audio5.py`): notice taped on the running washer, "BY FRIDAY!" stamp (1.95 s) → overview: STAIRS PER LOAD rolls 320 → 640, six neighbours at their doors ("NOT the stairs!", "Told you." from 1A who voted NO) → hallway: the landlord (`LANDLORD` look: bald, grey tufts, glasses, moustache) "Who said you could?!", Jonas's phone: 14 angry notes last month → 0 since the box → "I own 12 houses." → 12 houses each get a box (BOXES ORDERED 12; 12 × 10 flats × €1 = €120 a month) → the notice is crossed out, new note "Make me 12." → end card CASE 1 · CLOSED. Loops into the basement.

## Why cases (25 Nov data)
Part 1 got 7,066 TikTok views (hold3 69%); Part 2 290 (hold3 53%), Part 3 69 in its first hour (hold3 32%). With no followers, every part is a cold video, and only openings with a relatable problem hold strangers. So each case = a new everyday problem in the same house, and every part opens on a problem or conflict, never on the product or the maths.

## Case 2: the parcel (Part 1 done 25 Nov as 034)
Beats (voiced A+, `src/c2p1.json`, `src/Case2P1.tsx`, `audio_c2p1.py`): banner "Your parcel was delivered", 4A's door opens, empty doormat, "DELIVERED?" stamp (2.65 s) → delivery photo shows door 2A → overview: 2A > 3B > 1A > 0B > 2B > 3A > 4B (FLATS VISITED + stairs, dotted coral trail, one bubble per neighbour) → floor-4 landing: 4B (the pink neighbour from Part 1) opens: "Oh, that's yours? Since Tuesday!" → December: parcels pile up at every door → "Where does YOUR parcel end up?" → Next · Part 2 "One box by the front door?". Pill `SeriesPill label="CASE 2 · PART 1"`.
Part 2 idea: a shared parcel box at the entrance that pings the owner; open on a new problem (the box is full on day one / someone takes the wrong parcel), not on the box itself.

**Voice gotcha:** write numbers above 10 as digits ("640", "12", "160") and use US spelling ("neighbor") in the voice lines, or Whisper's word check burns 5 retakes per line.

## Case 3: locked out (done 27 Nov as 038, one-video case)
Beats (voiced A+, `src/c3p1.json`, `src/Case3P1.tsx`, `audio_c3p1.py`; composition `Case3`; `bash finish.sh c3` after copying `out/c3p1.wav` to `out/partc3.wav`): Jonas steps out in socks with the trash, the door falls shut behind him (keys visible on the hook while it is still open), LOCKED OUT stamp (2.85 s), x-ray of the keys inside → the call: "Door opening €120", "Saturday night × 2", TOTAL €240 (THE BILL counter 0 → 120 → 240) → 70 minutes on a parcel box on the landing, clock 23:10 → 00:20, battery 4% → 2% → 1% → DEAD → the locksmith (coral cap, `LOCKSMITH` look) opens it right away: NOT EVEN LOCKED, invoice €240, PAID → the kiosk downstairs (night street, KIOSK 24/7, SPARE KEYS board with 10 flat keys; owner `KIOSK` look) hands Jonas his spare key → receipt: Locksmith Sat night €240 | Kiosk keeps a key €2/mo | 1 lockout = 10 years → end card "CASE 3 · YOUR CALL: Is this a business? YES or NO? New case tomorrow. Follow." Loops back to the open door.
Facts (checked 27 Nov 2026): ADAC "Schlüsseldienst-Kosten" (June 2026): a simple door opening by day usually costs 80-150 euros incl. travel; night, weekend or holiday 150-250 euros, surcharges 50-100 % on the day price; a door that only fell shut can often be opened without damage. Stiftung Warentest (2019) found 65 to 415 euros for the same fallen-shut door. KeyNest (UK) already stores spare keys at 24/7 shops for £9 a month per key (ex VAT). The €2 kiosk price is Jonas's pitch (fiction).
Voice gotchas: "€240, please." became "240, euros please." (the comma is read into the number; write "240 euros, please."); Whisper heard "cost" as "costs" (used "became"); a sentence-initial "240 euros" was heard as "200 euros" (start with "That's").

## Case 4: the Christmas tree (done 28 Nov as 043, neon, one-video case)
Beats (voiced A+ tightened +10 % via `vo_tight.py`, `src/c4p1.json`, `src/Case4P1.tsx`, `audio_c4p1.py`; composition `Case4`; `bash finish.sh c4` after copying `out/c4p1.wav` to `out/partc4.wav`): frame 0 = Jonas hauling a 2 m fir up the stairwell (new `Stairwell` scene, exported), big Unbounded hook "HOW ONE TREE BECAME / 20,000 NEEDLES." (gradient line; `BigHook`), NEEDLES counter from 0 → STUCK! at 2.6 s (the crown jams at the ceiling) → floor 4: the tree blocks 4B ("I can't get out!"), he twists it, needle burst (2,400 → 6,000) → 3 WEEKS LATER: the dry tree back down 4 floors (overview, needle trail, 20,000) → the yard: TREE PICKUP JAN 9 / YESTERDAY, FEBRUARY: the tree is grey → the tree taxi (courier in mint with the tree in a net bag; counter back to 0, TREE TAXI) → receipt Tree 2 m €60 | Taxi up + down €15 | 10 flats = €150 → CASE 4 · YOUR CALL. Loops into the stairwell.
Facts (checked 28 Nov 2026): Nordmann fir 25-33 euros per metre in 2026 (growers' association, nord24.de 17 Nov and netz-trends.de 20 Nov), so a 2 m tree is ~€50-66; cities collect trees on fixed January days (Berlin BSR: 10-24 Jan 2026, two dates per district, the tree at the roadside the evening before). The €15 taxi is Jonas's pitch (fiction). New: `Person` has `hideBasket` (carry pose without the laundry basket); `Landing` takes `labels`.

## Case 5: water crates (done 28 Nov as 045, neon, one-video case)
Beats (voiced A+ tightened, `src/c5p1.json`, `src/Case5P1.tsx`, `audio_c5p1.py`; composition `Case5`; `bash finish.sh c5`): Jonas climbs with a crate (KILOS CARRIED UP 0, STAIR n / 80), 80 STAIRS stamp at 2.6 s, 15 KG tag → overview: 6 trips a month, the empties go back down (15 → 90) → ONE YEAR: 72 crates stack up next to a small car (1,080 KG) → floor 3: the neighbour can't lift one → SATURDAY, 9:00: Jonas runs a sack truck of crates up for the whole house (a crate and a tick at every door) → receipt €2 a crate | 10 flats × 6 a month | €120 a month (counter HIS PAY / MONTH) → CASE 5 · YOUR CALL. Loops into the stairwell.
Facts (checked 28 Nov 2026): 12 × 0.7 l of water alone is 8.4 kg; a full 12 × 0.75 l glass crate weighs ~17 kg (alleantworten.de), so "about 15 kilos" is conservative; 6 crates a month × 12 × 15 kg = 1,080 kg a year. €2 a crate is Jonas's pitch (fiction).

## Case 8: snow duty (done 30 Nov as 049, neon, US-first, one-video case)
Beats (voiced A+ tightened via `vo_tight.py`; `lines_c8.py` > `python3 measure_lines.py lines_c8.py` > `python3 timing_c8.py` > `src/c8p1.json`; composition `Case8`; `audio_c8p1.py`; `cp out/c8p1.wav out/partc8.wav && bash finish.sh c8`): snow falls on No. 14 (periodic `Flakes`, `SnowBand` piles), the 4 HOURS! stamp + a countdown `Clock` at 2.6 s, Jonas leaves for work → door close-up, ticket 1 $100 slaps on (`Ticket`) → storm 2, ticket $150, a neighbor slips → floor 4: the landlord's note "SNOW FINES = YOUR RENT!", ticket $250 (SNOW FINES $500) → 5:30 AM: Jonas shovels the block (snow ahead, clear behind) → receipt (pros $30-$70 a visit | Jonas $25 | 10 buildings $250) → CASE 8 · YOUR CALL. A new shot about every 3 s in the first 10 s (30 Nov finding).
Facts (checked 30 Nov 2026): NYC DSNY "Snow and Ice Removal from Sidewalks": snowfall ending 7 AM-4:59 PM, clear within 4 hours (14 hours if it ends 5-8:59 PM; by 11 AM if it ends overnight); fines $100 first offense, $150 second, $250 third and later. HomeGuide snow removal cost guide: $30-$70 per visit for shoveling. Jonas's $25 is fiction.

## Case 9: street sweeping (done 30 Nov as 051, neon, US-first, one-video case)
Same build with `lines_c9.py`, `timing_c9.py`, `src/c9p1.json`, composition `Case9`, `audio_c9p1.py`, `finish.sh c9`. Beats: the street with Jonas's car and a NO PARKING TUESDAY 9-10:30 AM sign, the `Sweeper` rolls in, MOVE IT! at 2.6 s → windshield close-up, $65 ticket → top-down block map, Jonas circles for 40 minutes, every curb full → a calendar, a $65 ticket every month = $780 → sweeping day: Jonas moves every car across the street → receipt (a ticket $65 | Jonas $30 a car a month | 20 cars $600) → CASE 9 · YOUR CALL. `Car` is exported for reuse.
Facts (checked 30 Nov 2026): NYC Department of Finance violation code 21 (street cleaning): $65 citywide, effective 2/20/2020 (also ABC7 NY, 19 Feb 2020). The 40 minutes, the once-a-month forgetting and Jonas's $30 are fiction. Whisper hears "780" as "$7.80": `timing_c9.py` looks the word up as "7".

## Case 11: gift wrapping (done 3 Dec as 059, paper, US numbers, universal problem, one-video case, 20.9 s)
Same build with `lines_c11.py` > `python3 measure_lines.py lines_c11.py` > `python3 timing_c11.py` > `src/c11p1.json`, composition `Case11` (`src/Case11P1.tsx`), `audio_c11p1.py`, `cp out/c11p1.wav out/partc11.wav && bash finish.sh c11`. Beats: Jonas wraps the first of 12 presents (TIME WRAPPING counter from frame 0, wall clock from 8 PM), the paper ends 2 INCHES SHORT! at 2.6 s (zoom on the bare strip) > tape dispenser close-up, OUT OF TAPE! at 9:30 PM, 9 to go > 11 PM, Jonas on a moving box next to a crumpled, patched present (zoom on the corner), 3h 00m > the building at night, all 10 windows light up with the same pile (30h 00m) > Sunday in the lobby: Jonas wraps a present every 0.6 s, the queue with bare boxes, HIS PAY ticks up $4 a gift > receipt (Stores (US) $4-$10 | Jonas $4 | 120 gifts $480), HIS PAY $480 lands 3.0 s before the end > CASE 11 · YOUR CALL > loops into the living room. The bed is stretched to exactly 10 bars (`audio_lib.BT = end / 40`), so the last bar (C) resolves into the F of frame 0. New reusable pieces: `Box` (3/4-view present: bare, half-wrapped with `cover`, or wrapped with ribbon and bow), `GiftDefs` (4 gift-paper patterns), `GiftTag`, `PlateCounter` (counter on a small card, readable over night skies).
Facts (checked 3 Dec 2026): Consumer Reports holiday poll (Nov 2010, 1,015 US adults): Americans planned to spend about 3 hours wrapping gifts, about 1 in 4 four hours or more. GOBankingRates (29 Nov 2023): store gift wrap $3.99-$5.99 (Amazon), $4.99 (Barnes & Noble), $5 (Bloomingdale's), $8.50 a package (Pottery Barn); "most cost about $3.99 to $10". Taskrabbit: gift wrappers average $33 an hour. Slickdeals/OnePoll (Oct 2021, 2,000 US adults): 52% call wrapping the worst part of the holidays, 51% would rather pay a pro. The 2 inches, the tape, the 10 apartments and Jonas's $4 / $480 are the story (fiction). Voice gotcha: Whisper hears "presents" as "presence" after "everyone's" and "120"; the voice says "gifts" there (the hook keeps "12 presents", which passes).
