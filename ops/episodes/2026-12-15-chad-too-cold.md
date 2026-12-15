# Saw It On A Reel: Too Cold To Snow (Dec 15 2026, made by the Dec 14 make run)

7 am on a frosty driveway. Mom scrapes the windshield: "Well, at least it's too cold to snow." The chad, on the front steps in a t-shirt with his coffee: "It's never too cold to snow." "Says who?" "Cold air is just dry. It can still snow. Most big snows fall at 15 degrees or warmer." "Where'd you hear that?" "Saw it on a reel." All through it, grey clouds slide over the low sun. Tag: the sun is gone, the light goes flat and cold, and it starts to snow. Mom looks up. He keeps scrolling.

## Picking it

From the weekly plan (`ops/plan/2026-12-12.md`, episode 3), scored there 10 of 12. Moved up a day to Dec 15 at 20:30 because this run started after both Dec 14 slots; it keeps through Christmas.

| This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 2 | 2 | 2 | 10 |

## Facts

| Claim | Source |
|---|---|
| It can be too warm to snow but not too cold; very cold, very dry places get little snow because they're dry | NSIDC, https://nsidc.org/ru/node/18487 ; NWS State College, Myth Buster Monday, https://weather.gov/ctp/MythBusterMonday |
| Most heavy snowfalls happen with relatively warm air near the ground, typically -9 C (15 F) or warmer, since warmer air holds more water vapor | NSIDC (same page), quoted by Mental Floss, https://www.mentalfloss.com/science/weather/can-it-ever-be-too-cold-snow |
| Cold air holds less moisture; there's no threshold where snow becomes impossible | The Weather Network, https://www.theweathernetwork.com/en/news/science/explainers/can-it-ever-be-too-cold-to-snow |

- "Most big snows fall at 15 degrees or warmer" is the NSIDC line in our words ("most heavy snowfalls ... 15 F or warmer"). The degrees are Fahrenheit, which is what a US mom means.
- The snow in the tag is a joke, not a forecast for any place.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_toocold"]`)

1. MOM: [dry, satisfied] Well, at least it's too cold to snow.
2. CHAD: [casual] It's never too cold to snow.
3. MOM: [flat] Says who?
4. CHAD: [casual] Cold air is just dry. It can still snow.
5. CHAD: Most big snows fall at fifteen degrees or warmer.
6. MOM: [suspicious] Where'd you hear that?
7. CHAD: [casual, sure] Saw it on a reel.
8. Tag, no words: the sun goes behind the clouds and it snows.

Voices: `mom_v1`, `chad_v2`. Take 15.2 s raw. Whisper heard every word.

## Shot sheet

Look: a suburban street at sunrise in deep cold. Pink and gold sky, the sun just up behind bare trees, frost on the roofs across the street, a frosted lawn, a blue hatchback with a frosted windshield, a brick stoop. Named light: the low sun from the right, raking and warm; the clouds slide over it through the scene (the light that moves). Breath fog on every line. The big moment is the tag: the sun goes out, the light turns flat and cold, the snow starts and the camera pulls back and up.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Well, at least it's too cold to snow. | mom scraping, smug (frame one, the hook) | low sun | medium close, slow creep | hit |
| 2 | It's never too cold to snow. | the chad, coffee | sun | single, locked | hit |
| 3 | Says who? | mom, hand on hip | sun | single | breath |
| 4 | Cold air is just dry... | the chad, shrug; clouds start in | sun dimming | pull-back to the wide | the claim |
| 5 | Most big snows fall at 15 degrees... | both | dimmer | wide two-shot | settle |
| 6 | Where'd you hear that? | mom, lids down | grey | single | settle |
| 7 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 8 | (tag) | the sky, the snow, mom looking up | sun gone, flat cold | pull back and up | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: a gust of wind as the snow comes, cloth as mom looks up. No hum, no dings.

## Kit additions

- `toon_rooms.driveway()` (cover, snow), `frosty_car()`, `driveway_light()`, `_cloud()` (new set).
- `toon_cast`: mom's ice scraper (`scraper`) and gestures `scrape`, `scrape_hip`, `scrape_point`, `scrape_up`; the chad's `mug`, `mug_sip`, `mug_shrug`, `mug_scroll`.
- `toon_episode.EPISODES["toon_toocold"]`, `render_toocold`, `_breath` (breath fog from the mouth tracks).

## Scroll patrol

Skipped (two episodes in one late run). Frame one is mom mid-scrape with "mom says it's too cold to snow" on screen.

## Questions (ops/questions.md)

A1. Set: the driveway on a cold morning, where people say this. Look: 2D (Austin, Dec 5). Cast: mom and the chad. All chosen for this idea.
A2. The post before it (Dec 15 12:30) is Breakup Season: a diner, the friend. Mom was last on Dec 8 (Spiked Cocoa). New set, new opening.
A3. Outdoors on a frosty driveway at sunrise.
A4. Mom (she says the myth) and the chad.
A5. Austin's intent: 2D only, both slots filled.
A6. No reference reel.
B7. Still off: the chad sits on the stoop (the 2D chad is drawn seated). Chosen, and it fits.
B8. Likely next note: shares; the caption names who says it every winter.
B9. Follows the Dec 1 to Dec 7 notes.
B10. Someone who saw the diner at 12:30 sees daylight, mom and a driveway.
B11. Slot: Dec 15 20:30 ET, nothing else queued for it.

Caption: "It's never too cold to snow, only too dry. Send this to whoever says it every winter. #winter #snow #weather"

## QA

- `qa_final.py chad_toocold out/toon_toocold/toon_toocold.mp4`: PASS. 18.3 s, 26.6 MB, -14.1 LUFS, true peak -1.4 dBTP, no steady tones, every scripted word heard in the final MP4. Whisper read the take before any frame.
- Voice against bed, measured on the toon mix itself (qa_mix.py measures the old per-line cutscene mix, so it doesn't apply to 2D episodes): voice -24.9 dB, music and effects -40.7 dB while talking, a 15.7 dB gap.
- Rendered with `toon_chunks.py`. Watched the frame sheet, frame 0 and the tag.
- Fixed on the way: frame 0 first cut off the scraper and windshield at the left edge; the opener was reframed and the scrape raised to the glass.
