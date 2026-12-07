# Saw It On A Reel: Santa's Red Suit (Dec 7 2026, made by the Dec 7 make run)

In line for the mall Santa at dusk. The friend, proud: "Fun fact. Coca-Cola made Santa red." The chad, sitting on a planter ledge by the velvet rope: "He was red before Coke." Coke's first Santa ad was 1931, red Santas are way older, and Coke's own website says they didn't make him. "Where'd you learn that?" "Saw it on a reel." Tag: the photographer's big flash at the throne, Santa waves at them, the chad waves back.

From the Dec 5 weekly plan (episode 5, planned for Dec 10), moved up to today's second slot. Built in the 2D kit (Austin, Dec 5).

## Facts

| Claim | Source |
|---|---|
| Coca-Cola commissioned Haddon Sundblom to paint Santa for its ads in 1931 | Coca-Cola FAQ, "Did Coca-Cola create Santa Claus?", https://www.coca-cola.com/us/en/about-us/faq/did-coca-cola-create-santa-claus (loaded this run: "in 1931, Coca-Cola commissioned illustrator Haddon Sundblom to paint Santa") |
| Coca-Cola says it did not create Santa | Same FAQ: "Coca-Cola did not create the legend of Santa Claus." |
| Santa wore red decades before 1931: the red jacket in an 1868 advert, Nast's 1881 "Merry Old Santa" in Harper's Weekly, and a 1902 Puck cover that looks like today's Santa | The Public Domain Review, "A Pictorial History of Santa Claus", https://publicdomainreview.org/collection/a-pictorial-history-of-santa-claus (loaded this run) |

- The plan's line "Coke's own website says it" changed to "Coke's own website says they didn't make him": the FAQ never mentions red, so the plan's fallback wording is used, as it asked.
- "Red Santas are way older" without a year, because sources differ on the first red Santa (and in 1864 he still wore other colours, per the same page).
- Coca-Cola is only said, never shown: no logo, bottle or red-and-white script anywhere in the set. The Santa on the throne is a generic mall Santa costume drawn from scratch.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_santa"]`)

1. FRIEND: [proud] Fun fact. Coca-Cola made Santa red.
2. CHAD: [casual] He was red before Coke.
3. FRIEND: [scoffing] No he wasn't.
4. CHAD: [casual] Coke's first Santa ad was nineteen thirty one. Red Santas are way older.
5. CHAD: Coke's own website says they didn't make him.
6. FRIEND: [suspicious] Where'd you learn that?
7. CHAD: [casual, sure] Saw it on a reel.
8. Tag, no words: the big flash, Santa waves, the chad waves back.

Voices: `friend_v1`, `chad_v2`. Take: 18.8 s raw. The plan's "Coke said that?" / "They'd know." exchange is cut for length.

## Shot sheet

Look: a mall concourse at dusk. A glass skylight going dark blue overhead, two levels of storefronts with blank signs, a big ornament tree, and at the back a fake-snow stage with a blue starry backdrop, candy-cane posts and Santa's throne, behind a brass-and-velvet rope line. The chad sits on a tiled planter ledge full of poinsettias. Named lights: the stage spot (warm), the photographer's flash (white, pops every 3.4 s: the light that moves), the dusk skylight (cold). The biggest flash lands on the tag.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Fun fact. Coca-Cola made Santa red. | the friend, pointing, proud (frame one, the hook) | stage spot, a flash pop | close, slow creep | hit |
| 2 | He was red before Coke. | the chad on the ledge | skylight | single, locked | hit |
| 3 | No he wasn't. | the friend, palms out | spot | single | breath |
| 4 | Coke's first Santa ad was 1931... | the chad, shrug | mixed | pull-back to the wide, the throne revealed | the claim |
| 5 | Coke's own website... | both, the friend's brows up | mixed | wide two-shot | settle |
| 6 | Where'd you learn that? | the friend, lids down | spot | single | settle |
| 7 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 8 | (tag) | the throne: the big flash, Santa waving | white flash washes the frame | wide, push toward the stage | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed, ducked under the voices. Effects: cloth as the chad waves. No dings, no hum, no flash whine.

## Kit additions

- `toon_rooms.mall_concourse()`, `santa_far()`, `mall_planter()`, `mall_planter_front()`, `mall_light()`, `flash_level()`.
- `toon_episode.EPISODES["toon_santa"]`, `render_santa`.

## Scroll patrol

Skipped this run (two episodes in one run). The opening is a close on the friend's face with the hook on frame one.

## Questions (ops/questions.md)

A1. Set: a mall Santa line, where the "Coke made Santa red" fact gets said out loud. Look: 2D (Austin, Dec 5). Cast: the friend (he says the wrong fact) and the chad. Opening: a close on a face.
A2. The last three posts: All-Nighter (library, the friend in a hoodie), The Gävle Goat (collage), Poinsettia (store, mom). Mistletoe goes up before it today (party hallway, the girlfriend). New set, the friend back in his puffer, a new first frame.
A3. A mall at dusk in December, in the Santa line.
A4. Two people, plus a far Santa as part of the set.
A5. Austin's intent: 2D only, both slots filled.
A6. No reference reel.
B7. Still off: the chad sits on a planter while the friend stands in line (the 2D chad is drawn seated). Chosen on purpose.
B8. Likely next note: the friend was in the last two 2D episodes with the chad; today's Mistletoe has the girlfriend, so the line-up still changes post to post.
B9. Follows the Dec 1 to Dec 5 notes.
B10. Someone who saw the party hallway at 12:30 sees a mall at dusk, the friend and a flash.
B11. Slot: 20:30 ET, nothing else queued for it.

## QA

- `qa_final.py chad_santa out/toon_santa/toon_santa.mp4`: PASS. 21.3 s, 28.5 MB, -14.0 LUFS, true peak -1.4 dBTP, no steady tones, every scripted word heard (Whisper writes "1931"; `qa_lines.spoken` now reads 1100 to 1999 as years, "nineteen thirty one").
- Mix: the same bed gain and duck as All-Nighter and Mistletoe (0.045, duck 0.45). Effects: a light-switch click as the flash's shutter (no camera shutter in the Sonniss pack), cloth on the wave.
- Watched: the frame sheet, the hook on frame 0, and the tag frame by frame (the flash washes the frame white at 19.0 s and fades by 19.4 s, then Santa waves).
- Fixed on the way: the caption sat over a pale planter face (white on pale), so the planter is dark stone now. Santa waves with his far-side glove, because the chad's hair hid the other one.
- **Found, not fixed kit-wide:** in every 2D room's light pass, a fill called with `a=0.0` and a gradient shader draws nothing (skia multiplies the shader by the paint's alpha). So the lamp pools, screen glows and vignettes in `study_light`, `party_light`, `grocery_light` and the rest have never shown; only the multiply grade does. Only this episode's flash uses `a=1.0`. Turning all of them on washed the frame out, so the look stays as posted until someone retunes the lights on purpose.

Caption: "Santa wore red decades before Coca-Cola's first Santa ad in 1931. Send this to the friend who says Coke made him red. #christmas #santa #funfacts"
