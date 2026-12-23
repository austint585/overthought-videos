# Saw It On A Reel: Grandma's Tinsel (Dec 23 2026, 20:30 ET)

An attic at night under one bare bulb that mom bumped on the way up, so it swings the whole scene. She lifts a fistful of old silver tinsel out of a box marked XMAS 1965. The chad: don't let the dog eat it, back then it could be lead, before that real silver. The big moment: on "lead" the bulb stops dead and the camera lands on her face. Tag: she lowers it back into the box at arm's length and the flaps fold shut in a puff of dust.

From the weekly plan (`ops/plan/2026-12-19.md` #3, planned for Dec 22). The laptop was off Dec 19 to 22 and the Dec 22 make run started at 6:19 pm MT, after both of that day's slots, so it moved to Dec 23 20:30. It stays current through Christmas (people are still pulling out decoration boxes).

## Picking it (ops/director.md section 2)

| Idea | This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|---|
| Grandma's Tinsel (this) | 2 | 2 | 1 | 2 | 2 | 2 | 11 |
| Jingle Bells In Space (12:30 slot) | 2 | 2 | 1 | 2 | 2 | 1 | 10 |
| Candy Cane (plan #1, Dec 20) | 1 | 1 | 1 | 2 | 2 | 2 | 9 |
| Closest To The Sun (plan #2) | 0 (the solstice was Dec 21) | 1 | 1 | 2 | 2 | 2 | 8 |

DM check: skipped. The Chrome window connected to the extension is signed in to Austin's personal Instagram, not the "hg" profile for @overthought.daily, so the run did not read that inbox.

## Facts

| Claim | Source |
|---|---|
| Tinsel was invented in Nuremberg around 1610, originally from strands of silver | Wikipedia, Tinsel, https://en.wikipedia.org/wiki/Tinsel (opened this run: "invented in Nuremberg around 1610", "originally made from extruded strands of silver") |
| Lead foil was a popular tinsel material for several decades of the 20th century | Same page: "Lead foil was a popular material for tinsel manufacture for several decades" |
| The FDA concluded in August 1971 that lead tinsel was an unnecessary risk to children and got makers and importers to stop voluntarily after Jan 1 1972; no formal ban | Same page |

Popular Science's page didn't load (the category listing came back), so everything rests on Wikipedia, which cites the FDA history. Assumptions: "could be lead" keeps the margin, since not all 1965 tinsel was lead. The script never says "banned". The dog line is a joke, not a claim. Swapping "baby" for "dog" (the stopped earlier run's script) keeps the joke and avoids a baby in a lead joke.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_tinsel"]`)

1. MOM: [fond] Grandma's tinsel. From sixty-five.
2. CHAD: [casual] Don't let the dog eat it.
3. MOM: [flat] It's tinsel.
4. CHAD: [casual] Back then, it could be lead.
5. CHAD: [casual] Before that, real silver.
6. MOM: [suspicious] Who told you that?
7. CHAD: [casual, sure] Saw it on a reel.
8. Tag, no words: back in the box at arm's length, flaps shut, dust.

The take was voiced by the stopped 01:15 UTC run; this run checked it. `qa_lines.py chad_tinsel` PASS on every line. Whisper on the scene take heard every word.

## Shot sheet

Look: warm brown attic, muted pink insulation, the bulb's yellow pool, moon-blue from the round window. Accent: the silver tinsel. Named light: the swinging bare bulb (its pool slides across them), plus the moonlight.

| # | Line | Eye goes to | Lens / move | Beat |
|---|---|---|---|---|
| 1 | Grandma's tinsel... | mom and the tinsel in her raised fist, the bulb swinging behind (frame one) | medium, slow creep | hit |
| 2 | Don't let the dog eat it. | the chad behind the old trunk | single, locked | hit |
| 3 | It's tinsel. | mom, lids down, tinsel held up | single | breath |
| 4 | Back then, it could be lead. | mom's face beside the frozen tinsel | push-in 1.6 to 2.35, the bulb stops dead | the one big moment |
| 5 | Before that, real silver. | the attic opens up, tinsel at arm's length | pull to the wide | the turn |
| 6 | Who told you that? | mom | single | breath |
| 7 | Saw it on a reel. | the chad on his phone | push-in | punchline |
| 8 | (tag) | the box flaps closing, dust | slow push | button |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45), as the last episodes. Effects: a paper rustle as the tinsel goes back in, cloth as she leans over, a short rustle on the flaps. No hum, no dings.

## Kit additions

- `toon_rooms`: `attic`, `attic_front` (the XMAS 1965 box with working flaps, the old trunk), `attic_light`, `bulb_at`, `tinsel_strands`.
- `toon_cast`: mom's `tinsel` hand and the gestures `tinsel_up`, `tinsel_fond`, `tinsel_flat`, `tinsel_freeze`, `tinsel_out`.
- `toon_episode`: `EPISODES["toon_tinsel"]`, `render_tinsel`.

## Scroll patrol

`2026-12-23-chad-tinsel-patrol.md`, run on the stills and the take before the full render.

## Questions (ops/questions.md)

A1. 2D is Austin's rule (Dec 5). The set, cast and opening come from this idea, not from the last episode.
A2. Last three: Light Bill (living room, mom), Bad Wrapping (kitchen, girlfriend), Airport Gravy (airport, mom, posts tonight), and Jingle Bells (car, girlfriend) goes at 12:30. Mom is back after one episode, but in a new place with a new opening.
A3. An attic, where the old decoration boxes live.
A4. Mom and the chad. Nobody else.
A5. Austin's intent: both slots filled with 2D things people send to someone.
A6. No reference reel.
B7. Left on purpose: the chad stays behind the trunk (no climb down), and the bulb's light is a pool, not cast shadows.
B8. Likely next note is reach. The caption names who to send it to.
B9. Follows the Dec 1 to Dec 7 notes (2D only, short notes, turn_gap 0.3, regular Reel).
B10. A dark attic under a swinging bulb after a car at dusk at 12:30, so it won't read as the same video.
B11. Slot Dec 23 20:30 ET, about 26 hours after this run.

Caption: "The first tinsel was real silver, and for decades a lot of it was lead. US makers quit lead tinsel in 1972. Send this to whoever just opened grandma's decoration box. #christmas #tinsel #funfacts"

## QA

- Stills, first pass: the attic was too bright and pink to read as one bulb, the box hid mom's hands, and the tinsel was almost invisible. Darkened the room, muted the insulation, lowered the box, thickened and lengthened the strands.
- Full render 1: `qa_final.py` PASS (15.9 s, 23.6 MB, -14.1 LUFS, -1.4 dBTP, no steady tones, every word heard). Voice 15.7 dB over the bed. On the frame sheet her arm wrapped around her head on "lead" and the tag ended stiff, so both were fixed and the video rendered again (results below).
- Full render 2: `qa_final.py` PASS (15.9 s, 23.6 MB, -14.1 LUFS, -1.4 dBTP, no steady tones, every word heard). Watched the frame sheet, frame 0, the "lead" push-in and the tag at full size: the tinsel sits beside her face, the bulb stops, the tag ends with her hands on the shut box. Captions stay off the faces.
