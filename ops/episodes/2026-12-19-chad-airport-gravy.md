# Saw It On A Reel: Airport Gravy (Dec 19 2026)

A security line on the last Saturday before Christmas. Mom hugs a quart jar of gravy while a blue glove reaches in for it: "They're taking my gravy." "Gravy's a liquid." "It's a side dish." The pie goes through, orange on the X-ray monitor. Tag, the big moment: rather than give it up, she drinks the gravy.

## Picking it

Scored 11 of 12 in `2026-12-19-chad-bad-wrapping.md`, next to the other candidates. People are flying home with food this weekend. There was no DM check this run (same file).

## Facts

| Claim | Source |
|---|---|
| Gravy in a carry-on only in 3.4 oz (100 ml) or less | https://www.tsa.gov/travel/security-screening/whatcanibring/items/gravy |
| Pies are allowed in a carry-on | https://www.tsa.gov/travel/security-screening/whatcanibring/items/pies-and-cakes |
| TSA's food test: if you can spill it, spread it, spray it, pump it or pour it and it's over 3.4 oz, it goes in a checked bag | Quoted from TSA by NBC News, https://www.nbcnews.com/news/us-news/thanksgiving-food-dishes-will-tsa-allow-flights-rcna181946 (read through search results; the wording wasn't on the tsa.gov pages we opened) |

Assumptions: the jar is a quart, far over 3.4 oz. The script shortens TSA's list to spill, spread and pour. "Pie's a solid" is the chad's reason. TSA just says pies are fine, and an officer can still give one a second look. Drinking the gravy is the joke. The departures board is made up.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_gravy"]`)

1. MOM: [offended] They're taking my gravy.
2. CHAD: [casual] Gravy's a liquid.
3. MOM: [firm] It's a side dish.
4. CHAD: [casual] If you can spill it, spread it or pour it, it's a liquid.
5. MOM: [worried] What about my pie?
6. CHAD: [casual] Pie's fine. Pie's a solid.
7. MOM: [suspicious] Who told you that?
8. CHAD: [casual, sure] Saw it on a reel.
9. Tag, no words: she drinks the gravy.

Whisper heard every word of the scene take. In the separate line takes it wrote "Pi is" for "Pie's", so that pair went into `qa_lines.SAME`. 2.76 words a second.

## Shot sheet

Look: cold checkpoint greys against a blue and peach snowy dawn. Named lights: the dawn through the glass wall and the flickering X-ray monitor. Accent: the gravy's amber. The belt rolls bins past in every shot.

| # | Line | Eye goes to | Lens / move | Beat |
|---|---|---|---|---|
| 1 | They're taking my gravy. | the jar, the blue glove coming in (frame one) | medium, slow creep | hit |
| 2 | Gravy's a liquid. | the chad, deadpan | single, locked | hit |
| 3 | It's a side dish. | the jar, held up | single | breath |
| 4 | If you can spill it... | both of them, the hall | pull to the wide | the rule |
| 5 | What about my pie? | the pie rolling past her | single | turn |
| 6 | Pie's fine. Pie's a solid. | the X-ray monitor, PIE: OK | push-in | the answer |
| 7 | Who told you that? | mom, lids down | single | breath |
| 8 | Saw it on a reel. | the chad on his phone | push-in | punchline |
| 9 | (tag) | the gravy level dropping | slow push | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: cloth as she lifts the jar, then six short bubble gulps in time with her head. No hum, no dings.

## Kit additions

- `toon_rooms`: `security_hall`, `scan_monitor`, `belt_front`, `security_light`, `gravy_jar` (the gravy stays level when it tips), `a_pie`, `gloved_hand`.
- `toon_cast`: mom's `jar` hand and gestures `jar_hug`, `jar_up`, `jar_point`, `chug`.
- `toon_episode`: `EPISODES["toon_gravy"]`, `render_gravy`.

## Scroll patrol

`2026-12-19-chad-airport-gravy-patrol.md`. Run on the storyboard, before the full render.

## Questions (ops/questions.md)

A1. 2D is Austin's rule (Dec 5). The set, cast and opening were chosen for this idea.
A2. Last posts: kitchen (girlfriend, earlier today), living room (mom, Light Bill). Mom repeats one post later because it's her food; the place, the props and the opening are new.
A3. Airport security, where the gravy gets taken.
A4. Mom and the chad. The officer is only a glove.
A5. Austin's intent: both slots filled, 2D, things people send to someone.
A6. No reference reel.
B7. Nothing left that takes under an hour. Chosen: the officer stays off screen.
B8. Likely next note: shares. The caption names the person.
B9. Follows the Dec 1 to Dec 7 notes.
B10. A blue airport after a warm kitchen, so it won't look like the same video.
B11. Slot: Dec 19 20:30 ET.

Caption: "Gravy over 3.4 ounces can't go in your carry-on, but pie can. Send this to whoever's flying home with food. #christmas #airport #travel"

## QA

- `qa_final.py`: PASS. 19.5 s, 29.0 MB, -14.3 LUFS, true peak -1.4 dBTP, no steady tones, every word heard in the final MP4.
- `qa_lines.py chad_gravy`: every line passed except line 6, where Whisper wrote "Pi" for "Pie". The homophone pair was added after that run. The scene take and the final MP4 both read "Pie's". Voice 17.1 dB over the bed while anyone talks.
- Watched the frame sheet (a frame a second), frame 0 and the chug.
- Fixed on the way: a bin hid the jar on frame one, her arm bent behind her head in the chug, the jar's outline had spikes.
