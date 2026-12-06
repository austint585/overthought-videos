# Saw It On A Reel: Poinsettia (Dec 6 2026, made Dec 5 night in chat)

Mom pulls a potted poinsettia off the cart inside a grocery store's front doors: "The baby will eat it and die." The chad, behind the cart: a 50 pound kid would need about five hundred leaves, "then maybe a stomach ache". "Says who?" "Saw it on a reel." Mom holds the pot out to him: "Great. You go first." Tag: he studies a single red leaf while the automatic doors slide open behind them and the cold blows in.

From the Dec 5 weekly plan (episode 3, planned for Dec 8), moved up to the Dec 6 12:30 slot. Made in the 2D kit after Austin's Dec 5 message ("you posted a 3d animation when i thought the 2d one was better"). The plan cast a new aunt; mom is used instead (she already has a designed voice, and the last post had the friend, so the line-up still changes).

## Picking the idea (ops/director.md section 2)

DM check: not done this run (late-night chat run; Chrome was not opened).

| Candidate | This week | Send target | From Austin | Bit fits | One picture | Buildable tonight | Total |
|---|---|---|---|---|---|---|---|
| Poinsettia: a 50 lb kid needs about 500 leaves | 2 (poinsettias go into every house this week) | 2 (whoever moves it away from the baby) | 1 (the series he liked) | 2 | 2 (mom hugging the plant away from the cart) | 2 (mom exists in 2D) | 11 |
| All-Nighter: 24 h awake is like 0.10 BAC | 2 (finals start Monday) | 2 | 1 | 2 | 2 | 2 | 11 (made too, for 20:30) |

## Facts

| Claim | Source |
|---|---|
| Per POISINDEX (the database poison control centers use), a 50 pound child would have to eat more than 500 bracts to cross a toxic threshold | Ohio State Medical Mythbusters, https://u.osu.edu/buckmdblog/?p=1399 ; Snopes ("about 500 to 600 leaves"), https://www.snopes.com/fact-check/poinsetting-it-out/ ; Missouri Extension, https://extension.missouri.edu/news/toxic-poinsettias-a-myth |
| Swallowing some can cause mild nausea, vomiting or diarrhea; the sap can irritate skin | Poison Control, https://www.poison.org/articles/poinsettias |

- The script says "like five hundred", inside the 500 to 600 range.
- "Then maybe a stomach ache" is the honest margin (Poison Control's mild symptoms).
- Pets are left out on purpose: vet sites call it mildly toxic to cats and dogs.
- "Great. You go first." is the joke; he never eats it on screen.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_poinsettia"]`)

1. MOM: [sharp] Not that one. The baby will eat it and die.
2. CHAD: [casual] He'd need like five hundred leaves.
3. MOM: [skeptical] Five hundred?
4. CHAD: [casual] For a fifty pound kid. Then maybe a stomach ache.
5. MOM: [suspicious] Says who?
6. CHAD: [casual, sure] Saw it on a reel.
7. MOM: [dry] Great. You go first.
8. Tag, no words: he holds a single leaf up and studies it; the doors slide open and the cold comes in.

Voices: `mom_v1` and `chad_v2`. Take: 15.1 s raw, Whisper heard every word (it writes "stomachache" as "stomach ache", so the script line says it that way). Turn gaps cut 1.4 s of dead air.

## Shot sheet

Look: inside a grocery store's front doors at dusk. Cool fluorescent ceiling panels, sage walls, a red HOLIDAY FLOWERS banner, a tiered green stand of poinsettias in foil pots, checkout lanes glowing on the right, a snowy parking lot through the glass. The red plants are the one hot colour. Named lights: the ceiling panels and the cold dusk light through the automatic doors (it grows when they open).

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Not that one... | mom hugging the plant, eyes wide (frame one, the hook) | ceiling panels, door light behind | close, slow creep | hit |
| 2 | He'd need like five hundred leaves. | the chad behind the cart, a shrug | panels | single | settle |
| 3 | Five hundred? | mom looking down at the plant | panels | single | breath |
| 4 | For a fifty pound kid... | the chad holding one red leaf up beside his head | panels | the one pull-back, close to wide | big moment |
| 5 | Says who? | mom, lids down | panels | single | settle |
| 6 | Saw it on a reel. | the chad thumbing his phone | screen glow | single | hit |
| 7 | Great. You go first. | mom holding the pot out to him | panels | push-in | punchline |
| 8 | (tag) | the chad and his leaf; the doors part behind them | cold light floods in, snow blows past | wide, slow push | button |

## Sound

Bed: the @calisthenics_arc_ bed (from a reel Austin sent), ducked under the voices. Effects: a strong wind gust (Sonniss, Epic Stock Media park wind) as the doors open, cloth foley on the tag. No dings, no hum.

## Kit additions

- `toon_rooms.poinsettia()` (a potted poinsettia: foil pot, leaves, three rings of red bracts), `bract()` (one leaf), `grocery_front()` / `grocery_light()` with a `door` input for the sliding doors.
- `toon_episode.cart()`: a shopping cart from the front, full of groceries, the handle drawn over his fists.
- `toon_cast`: mom holds a pot (`"pot"` hand, gestures `snatch`, `pot_hip`, `pot_up`, `pot_out`); the chad's `cart`, `cart_shrug` and `leaf` gestures; hands can hold props (`chips`, `can`, `leaf`).
- `toon_episode.build_timeline` now reads numbers the way they're said ("500" is two words, ".08" three), so a script with numbers lines up with Whisper. A beat's `"cap"` can override the caption text.

## QA

- `qa_final.py chad_poinsettia out/toon_poinsettia/toon_poinsettia.mp4`: PASS. 17.83 s, 29.7 MB, -14.2 LUFS, true peak -1.5 dBTP, no steady tones, every word heard.
- Mix: voice 17.1 dB over music and effects while talking (want 12+).
- Found and fixed on the way: the first render's Whisper pass heard "Five hund-". The turn-gap cut trusted Whisper's end time, which ran 0.5 s early on mom's drawn-out "hundred?", and cut the end off. `tighten_turns` now finds where each line really ends from the audio. Also, the hook used to fade in from nothing, so frame 0 (the cover) had no hook text. It's now full from frame 0.
- Watched: the frame sheet (a frame a second), the hook frame, and the leaf beat at full size. Captions sit on chests and the cart, never on faces. The leaf reads beside his head (it was hidden behind his head and then off frame in the first stills; both fixed).

Caption: "A 50 pound kid would have to eat about 500 poinsettia leaves to reach a toxic dose. Send this to whoever moves it away from the baby every year. #christmas #poinsettia #funfacts"

## Scroll patrol

Skipped this run (late-night chat run). The opening follows the weekly report's finding: a close on a face, the hook on frame one.

## Questions (ops/questions.md)

A1. Set: a store's holiday flower display is where a poinsettia gets picked up and put back. Look: 2D (Austin, Dec 3 and Dec 5). Cast: mom, because the line is a parent's line and she has a designed voice. Length about 18 s. Opening: a close on a face.
A2. The last three posts: The Tree Lot (2D night tree lot, the friend), Ten Percent Of A Hat (2D front hall, mom), Sugar Is In Your Head (figurine kitchen). New set (a store), new first frame (mom with the plant hugged to her chest).
A3. A grocery store's front doors in December.
A4. Two people: mom and the chad.
A5. Austin's intent: 2D, both slots filled, the series he liked.
A6. No reference reel; the reference is the 2D Hat and Tree Lot posts.
B7. Still off: mom's slippers in a store (kept, it reads as a quick run out). Chosen: no baby on screen, so the joke stays on the chad.
B8. Likely next note: more motion. The doors opening with snow on the tag is this episode's moving light.
B9. Follows the Dec 1 to Dec 5 notes: designed voices, one take, short notes, 0.3 s gaps, 2D only, regular Reel.
B10. Someone who saw Tree Lot sees a store in daylight colours, mom instead of the friend, a plant instead of a price tag.
B11. Slot Dec 6 12:30 ET, nothing else queued for it.
