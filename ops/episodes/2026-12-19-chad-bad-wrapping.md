# Saw It On A Reel: Bad Wrapping (Dec 19 2026)

A kitchen on the last Saturday before Christmas, wrapping day. The girlfriend stands over the thing the chad wrapped: brown tape in every direction, a shoelace for ribbon, a hole torn through to the box, a sticky note saying TO: BABE. Her own neat stack sits next to it. "You wrapped that?" "People like it better sloppy." Tag, the big moment: the lump bursts open by itself, it's a WORLD'S OKAYEST GIRLFRIEND mug, and she loves it.

## Picking it

The plan left Dec 19 open for a DM remake. There was no DM check this run: one connected Chrome is signed in to Austin's personal Instagram (closed without opening a chat) and the other is logged out. So both slots go to timely moments (`ops/make.md`, rule 2).

| Candidate | This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|---|
| Bad Wrapping | 2 | 2 | 1 | 2 | 2 | 2 | 11 |
| Airport Gravy | 2 | 2 | 1 | 2 | 2 | 2 | 11 |
| Candy Cane (plan, Dec 17) | 1 | 1 | 1 | 2 | 2 | 2 | 9 |
| Solstice: sunsets already getting later | 2 | 1 | 1 | 2 | 1 | 2 | 9 |

## Facts

| Claim | Source |
|---|---|
| People given a sloppily wrapped gift liked it more than people given the same gift wrapped neatly, because neat wrapping raised expectations the gift then missed | Rixom, Mas and Rixom, "Presentation Matters: The Effect of Wrapping Neatness on Gift Attitudes", Journal of Consumer Psychology, 2019, DOI 10.1002/jcpy.1140; one of the authors explains it at https://theconversation.com/the-science-of-gift-wrapping-explains-why-sloppy-is-better-128506 |
| It holds when the gift is from a friend; from an acquaintance, people preferred neat wrapping | Same article |

Assumptions: the study compared friends and acquaintances. A boss as the acquaintance is our example. The study used US participants and small gifts (mugs with team logos), so the caption says "in a 2019 study". The mug in the tag is a nod to that.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_wrap"]`)

1. GF: [horrified] You wrapped that?
2. CHAD: [casual] People like it better sloppy.
3. GF: [flat] No they don't.
4. CHAD: [casual] There's a study. Nice wrapping gets your hopes up.
5. GF: [suspicious] So my boss gets one like that?
6. CHAD: [casual] No. It only works on friends.
7. GF: [flat] Who told you that?
8. CHAD: [casual, sure] Saw it on a reel.
9. Tag, no words: it bursts, the mug, she loves it.

The first take said "Neat paper", which Whisper heard as "Meat paper", so the line became "Nice wrapping" and the whole scene was retaken. 2.86 words a second.

## Shot sheet

Look: sage cabinets, cream tile, oak table. Named light: the window over the sink, cool snow light that drifts as clouds pass. Accent: the red of his paper.

| # | Line | Eye goes to | Lens / move | Beat |
|---|---|---|---|---|
| 1 | You wrapped that? | her face, the lump beside the neat stack (frame one) | medium, slow creep | hit |
| 2 | People like it better sloppy. | the chad, shrug | single, locked | hit |
| 3 | No they don't. | her, arms folded | single | breath |
| 4 | There's a study... | slide from the lump to the neat stack | lateral move | the claim |
| 5 | So my boss gets one like that? | her, pointing at it | single | turn |
| 6 | No. It only works on friends. | both of them, the whole table | pull to the wide | settle |
| 7 | Who told you that? | her, lids down | single | breath |
| 8 | Saw it on a reel. | the chad on his phone | push-in | punchline |
| 9 | (tag) | the burst, the mug, her grin | slow push | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: a recorded present being torn open on the burst, cloth when she clutches her hands. No hum, no dings.

## Kit additions

- `toon_rooms`: `kitchen`, `kitchen_table`, `kitchen_light`, `neat_gift`, `lump_gift`, `okayest_mug`.
- `toon_cast`: the girlfriend's indoor outfit (`"top": "home"`) and gestures `aghast`, `one_palm`, `cross`, `cheeks`.
- `toon_episode`: `EPISODES["toon_wrap"]`, `render_wrap`.

## Scroll patrol

`2026-12-19-chad-bad-wrapping-patrol.md`. Run on the storyboard, before the full render.

## Questions (ops/questions.md)

A1. 2D is Austin's rule (Dec 5). The set, cast and opening were chosen for this idea.
A2. Last posts: office party (friend) and living room (mom). New room, the girlfriend, and the chad on the left for once.
A3. Wrapping happens at the kitchen table.
A4. Him, because he wrapped it, and her, because she gets it.
A5. Austin's intent: both slots filled, 2D, things people send to someone.
A6. No reference reel.
B7. Nothing left that takes under an hour. Chosen: the chad's shrug is cropped at the hands in his single.
B8. Likely next note: shares. The caption names the person.
B9. Follows the Dec 1 to Dec 7 notes.
B10. A bright daytime kitchen after two evening rooms, so it won't look like yesterday's post.
B11. Slot: Dec 19 12:30 ET.

Caption: "In a 2019 study, people liked a gift more when the wrapping was sloppy, because neat paper raised their hopes. Send this to whoever wraps like this. #christmas #giftwrapping #funfacts"

## QA

- `qa_final.py`: PASS. 18.6 s, 32.1 MB, -14.2 LUFS, true peak -1.3 dBTP, no steady tones, every word heard in the final MP4.
- `qa_lines.py chad_wrap`: PASS before any frame. Voice 15.1 dB over the bed while anyone talks.
- Watched the frame sheet (a frame a second), frame 0 and the burst.
- Fixed on the way: captions over the sticky note (wide shot raised), the mug lettering ran to its edge, a faint grin in the tag.
