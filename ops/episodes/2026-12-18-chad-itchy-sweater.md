# Saw It On A Reel: Itchy Sweater (Dec 18 2026, made by the Dec 17 make run)

National Ugly Christmas Sweater Day (the third Friday of December, Dec 18 this year). An office holiday party. The friend, in a loud red sweater with a reindeer on the belly, scratches his neck with both hands: "I'm allergic to wool." The chad, at the party desk with a bag of chips: "Almost nobody is." Fibers thicker than 30 microns poke your skin, and thick polyester does it too. The big moment: the friend pulls out his collar tag and the camera pushes in on it: 100% ACRYLIC. Tag: he wins the contest (a 1ST rosette, confetti) and keeps scratching; the chad gets 2ND for a plain black tee.

## Picking it

From the weekly plan (`ops/plan/2026-12-12.md`, episode 6), scored there 10 of 12. This run started at 9:37 pm, after both Dec 17 slots had passed, so it makes Dec 18's two slots. This one takes 12:30 because it is the day itself.

| This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|
| 2 | 2 | 1 | 2 | 2 | 1 (new sweater top) | 10 |

DM check skipped: the Chrome that's connected is signed in to Austin's personal Instagram, not @overthought.daily (profile "hg"), so I closed the tab without reading anything.

## Facts

| Claim | Source |
|---|---|
| Wool itch and prickle are irritation from coarse fibres (above about 30 to 32 microns), not an allergy; current evidence does not suggest wool fibre is a skin allergen | Zallmann et al., "Debunking the Myth of Wool Allergy", Acta Dermato-Venereologica 97(8), 2017, https://pubmed.ncbi.nlm.nih.gov/28350041/ ; https://www.doi.org/10.2340/00015555-2655 |
| The prickle comes from coarse fibre diameter, common across many fibre types, not something specific to wool | Same review |
| Ugly Christmas Sweater Day is the third Friday of December (timing only, not said) | National Day Calendar, https://www.nationaldaycalendar.com/national-day/national-ugly-christmas-sweater-day-third-friday-in-december |

- "Almost nobody is" rests on the review, not on Woolmark (the industry body). The Woolmark pages from the plan now 404.
- "Thick polyester does it too" is the review's "common across many fibre types" in our words. The plan's "cheap polyester" was changed to "thick", since diameter is the cause, not price.
- The 100% ACRYLIC tag is a prop joke (another synthetic). It claims nothing about acrylic.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_sweater"]`)

1. FRIEND: [miserable] I'm allergic to wool.
2. CHAD: [casual] Almost nobody is.
3. FRIEND: [confused] Then why does it itch?
4. CHAD: [casual] Fibers thicker than thirty microns poke your skin.
5. CHAD: Thick polyester does it too.
6. FRIEND: [flat] Who told you that?
7. CHAD: [casual, sure] Saw it on a reel.
8. Tag, no words: 1ST rosette and confetti for him; 2ND on the chad's black tee.

Voices: `friend_v1`, `chad_v2`. Take 14.4 s raw, 16.6 s cut. `qa_lines.py chad_sweater`: PASS.

## Shot sheet

Look: an office at 6 pm on party day. Grey-blue walls, a cubicle partition with a chasing string of cheap coloured lights (the light that moves), a city window at night, a hand-cut UGLY SWEATER CONTEST banner, a fluorescent panel. Foreground desk cluster: punch bowl, cookies, cups, a sad plant in tinsel. Accent: the sweater's red. The big moment is the label push-in.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | I'm allergic to wool. | the friend scratching, sweater front (frame one, the hook) | panel + chasing bulbs | medium close, slow creep | hit |
| 2 | Almost nobody is. | the chad, chip in hand | panel | single, locked | hit |
| 3 | Then why does it itch? | the friend, both hands at his neck | panel | single | breath |
| 4 | Fibers thicker than 30 microns... | the chad; pull back to the wide | panel | pull-back | the claim |
| 5 | Thick polyester does it too. | the 100% ACRYLIC tag | panel | push-in 1.6x to 3x | the one big moment |
| 6 | Who told you that? | the friend, lids down | panel | single | settle |
| 7 | Saw it on a reel. | the chad on his phone | phone | push-in | punchline |
| 8 | (tag) | the rosettes, confetti | panel + bulbs | wide | button |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: cloth on the tag pull, a click and cloth in the tag. No hum, no dings.

## Kit additions

- `toon_rooms.office_party()`, `office_desk()`, `office_light()`, `chase_on()` (new set).
- `toon_cast`: the friend's `"top": "sweater"` (red knit, green band with snowflakes and zigzags, reindeer with a pom-pom nose), `label()`, `rosette()`, gestures `scratch`, `scratch1`, `label`.
- `toon_episode.EPISODES["toon_sweater"]`, `render_sweater`, `_confetti`.

## Scroll patrol

Skipped (two episodes in one late run, as on Dec 14). Frame one is the friend scratching in the sweater with "ugly sweater day with the reel guy" on screen.

## Questions (ops/questions.md)

A1. Set: an office party on Ugly Sweater Day, where people wear these. Look: 2D (Austin, Dec 5). Cast: the friend and the chad. All chosen for this idea.
A2. Last posts: Dec 15 diner (friend) and driveway (mom). New set, new opening.
A3. Indoors at an office party, evening.
A4. The friend (he wears the sweater) and the chad.
A5. Austin's intent: 2D only, both slots filled.
A6. No reference reel.
B7. The chad sits (the 2D chad is drawn seated), at the desk. Chosen, and it fits.
B8. Likely next note: shares; the caption names the coworker.
B9. Follows the Dec 1 to Dec 7 notes.
B10. A viewer who saw the diner sees an office with chasing lights and a red sweater.
B11. Slot: Dec 18 12:30 ET, nothing else queued for it.

Caption: "That itch usually isn't an allergy. Fibers thicker than about 30 microns poke your skin, wool or polyester. Send this to the coworker scratching in the ugly sweater. #uglysweater #christmas #funfacts"

## QA

- `qa_final.py chad_sweater out/toon_sweater/toon_sweater.mp4`: PASS. 16.6 s, 23.3 MB, -14.1 LUFS, true peak -1.3 dBTP, no steady tones, every scripted word heard in the final MP4.
- `qa_lines.py chad_sweater`: PASS before any frame.
- Voice against bed: the same bed, gain and duck as Breakup Season and Too Cold To Snow, which measured a 15.7 dB gap. qa_mix.py measures the old per-line cutscene mix, so it doesn't apply to 2D episodes.
- Rendered with `toon_chunks.py`. Watched the frame sheet (a frame a second), frame 0 and the label push-in. Captions stay off faces; nothing bright behind the white words.
- Fixed on the way: the microns caption ran past the frame edge (now three lines), and ACRYLIC ran off its label (wider label, smaller type).
