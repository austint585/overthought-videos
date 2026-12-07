# Saw It On A Reel: Mistletoe (Dec 7 2026, made by the Dec 7 make run)

A hallway at a holiday party. His girlfriend stops him under the mistletoe hanging in the party room's doorway: "Look up." The chad, from behind the drinks table: "Bird poop." Birds eat the berries and poop the seeds onto branches, and that's how mistletoe grows. "So I'm standing under poop." "Pretty much." "Who told you that?" "Saw it on a reel." Tag: she walks back into the party, the door shuts, the warm light goes with her, and he's left in the stairwell's blue, looking up at the sprig.

From the Dec 5 weekly plan (episode 4, planned for Dec 9), moved up to today: Tree Lot, All-Nighter and Poinsettia are already posted, and holiday parties start this week. Built in the 2D kit (Austin, Dec 5: "you posted a 3d animation when i thought the 2d one was better"). The girlfriend is new to the 2D cast, with a new designed voice.

## Picking it (ops/director.md section 2)

| Idea | This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|---|
| Mistletoe | 2 | 2 | 1 | 2 | 2 | 1 (new character and voice) | 10 |
| Santa's Red Suit | 2 | 2 | 1 | 2 | 1 | 1 | 9 |

No DM check this run: the Chrome profile signed in to @overthought.daily wasn't signed in to Instagram (the other connected Chrome is Austin's personal account, which I left alone).

## Facts

| Claim | Source |
|---|---|
| Birds eat mistletoe berries and the seeds pass through whole; the sticky seeds stick to "any branch they're pooped out on", where the plant grows | Audubon, "Mistletoe: What's It For? Birds", https://www.audubon.org/news/mistletoe-whats-it-birds (loaded and read this run) |

- **Cut from the plan:** "The name means dung on a twig." Audubon says it plainly, but Wiktionary gives Old English *mistel* as "mistletoe; birdlime" and Etymonline (per the plan) calls it uncertain. A disputed etymology stated as fact breaks the "no fake facts" line, so the joke rests only on the growth fact, which is solid.
- Some birds also wipe the sticky seeds off their beaks onto branches. "Poop the seeds onto branches" is the main route Audubon describes, and the chad's line doesn't say it's the only one.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_mistletoe"]`)

1. GF: [soft, smiling] Look up.
2. CHAD: [casual] Bird poop.
3. GF: [confused] What?
4. CHAD: [casual] Birds eat the berries, then poop the seeds onto branches.
5. CHAD: That's how it grows.
6. GF: [flat] So I'm standing under poop.
7. CHAD: [casual] Pretty much.
8. GF: [suspicious] Who told you that?
9. CHAD: [casual, sure] Saw it on a reel.
10. Tag, no words: she walks into the party; the door shuts on the warm light.

Voices: `gf_v1` (new, designed Dec 7 with `design_voice.py`: "a woman in her mid twenties, warm, clear voice, a little dry"; kept candidate 1 of 4, median pitch about 259 Hz, -31 dB at 12 to 16 kHz) and `chad_v2`. Take: 14.4 s raw, 1.2 s of dead air cut by `turn_gap`.

## Shot sheet

Look: a hallway at night during a party. Muted green-grey wallpaper, a white doorway on the left into the party room (warm amber light, guests out of focus, a tree with lights), string lights stapled around its frame in a slow chase, the mistletoe on a red ribbon from the top of the frame, coats piled on hooks, and a frosted stairwell window on the right letting in cold blue light. The chad stands behind a folding drinks table with a red cloth (punch bowl, red cups). Named lights: the party doorway (warm), the stairwell window (cold), the string lights (moving colour). The big light change is the tag.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Look up. | her face, pointing up, the mistletoe right above her (frame one, the hook) | doorway warm on her | close, low, slow creep | hit |
| 2 | Bird poop. | the chad behind the punch bowl | window cold on him | single, locked | hit |
| 3 | What? | her, brows up, palm out | warm | single | breath |
| 4 | Birds eat the berries... | the chad, shrug hand | mixed | pull-back to the wide | the claim |
| 5 | That's how it grows. | both, she looks up | mixed | wide two-shot | settle |
| 6 | So I'm standing under poop. | her, looking up, the sprig over her | warm | tilt-and-push up toward the mistletoe | hit |
| 7 | Pretty much. | the chad | cold | single | settle |
| 8 | Who told you that? | her, lids down, hands on hips | warm | single | settle |
| 9 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 10 | (tag) | her walking out, the door swinging shut, him looking up at the sprig | the warm light cuts, the hall goes blue and darker | wide, slow push | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed, ducked under the voices (as on the last posts; Austin allowed repeating music on Nov 27). Effects: cloth as she turns to go, a door closing as the party door shuts (InMotionAudio USA Hotel stairwell door). No dings, no hum.

## Kit additions

- `toon_cast.gf()`: the girlfriend (long dark hair off a centre part, gold hoops, a camel coat open over a red sweater, a cream knit scarf, jeans, ankle boots), `gf_face`, `gf_arm`, gestures `GEST_GF` (`rest`, `point_up`, `palm`, `hip`, `clasp`), and a `walk` pose value for her exit.
- `toon_cast.GEST["up"]`: the chad's one hand raised behind a table.
- `toon_rooms.party_hall()`, `party_table()`, `party_light()`, `mistletoe()`.
- `toon_episode.EPISODES["toon_mistletoe"]`, `render_mistletoe`.

## Scroll patrol

Skipped this run (two episodes in one run; the plan's weekly limit). The opening is a close on her face with the mistletoe right above it and the hook on frame one.

## Questions (ops/questions.md)

A1. Set: a party hallway, because that's where mistletoe gets hung and where people get stopped under it. Look: 2D (Austin, Dec 5). Cast: the girlfriend, because the joke needs someone who wants the kiss. Length about 17 s. Opening: a close on a face (the plan's rule from the Cookies skip rate).
A2. The last three posts: All-Nighter (library at night, the friend), The Gävle Goat (collage), Poinsettia (store, mom). New set, a new character, a new first frame.
A3. A hallway at a holiday party, in the doorway.
A4. Two people: her and him.
A5. Austin's intent: 2D only, both slots filled, the Turkey recipe (a belief or ritual everyone has that week, corrected by the chad).
A6. No reference reel.
B7. Still off: the chad stands behind a table (the 2D chad is drawn seated, so a table hides his legs, as the cart did on Poinsettia). Chosen on purpose.
B8. Likely next note: the girlfriend's design. She's new, so it's the first thing he'll look at.
B9. Follows the Dec 1 to Dec 5 notes (2D, one-take voice, short acting notes, turn_gap 0.3).
B10. Someone who saw last night's library sees a party hallway, a new character and warm-and-cold light.
B11. Slot: the next free slot ahead when it's queued; nothing else is queued today.

## QA

- `qa_final.py chad_mistletoe out/toon_mistletoe/toon_mistletoe.mp4`: PASS. 16.4 s, 27.2 MB, -14.2 LUFS, true peak -1.4 dBTP, no steady tones, every scripted word heard in the final MP4.
- Mix: the same bed gain and duck as All-Nighter (0.045, duck 0.45), which measured 17.2 dB of voice over music. `qa_mix.py` only reads render_cutscene episodes, so it wasn't rerun.
- Watched: the frame sheet (a frame a second), the hook on frame 0, and the tag (the door shuts, the warm light goes, he's left in blue). Captions sit on her coat or the red table cloth, never over a bright light.
- Render note: the first two full renders ran out of commit memory near the end (the laptop had about 2.5 GB free; the x264 encoder took about 1 GB). `toon_episode.py` now encodes with 4 threads and a 20-frame lookahead, and the third render went through.

Caption: "Mistletoe grows from seeds that birds poop onto tree branches. Send this to whoever hung it up this year. #christmas #mistletoe #funfacts"
