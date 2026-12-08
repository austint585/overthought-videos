# Saw It On A Reel: Santa's Reindeer (Dec 8 2026, made by the Dec 8 make run)

A Christmas market at nightfall, at the reindeer pen. His girlfriend: "Aww. Santa's boys." The chad, sitting on a log by the fence: "Those are girls." Boy reindeer drop their antlers in early winter and girls keep theirs till spring. "So Rudolph's a girl." "Or a neutered boy." "Who told you that?" "Saw it on a reel." Tag: the big reindeer leans over the fence, stares at him and licks his hair. He doesn't move.

## Picking it

Scored with Spiked Cocoa in `2026-12-08-chad-cocoa.md` (8 of 12, the second-best timely idea). No DM check: the Chrome the extension drives wasn't signed in to Instagram.

## Facts

| Claim | Source |
|---|---|
| Male reindeer drop their antlers in late autumn or early winter, after the rut; females keep theirs through the winter until after calving in spring | PBS NewsHour, "7 things you didn't know about reindeer", https://www.pbs.org/newshour/science/7-things-didnt-know-reindeer; Discover Wildlife, "Why do female reindeer grow antlers?", https://www.discoverwildlife.com/mammals/why-do-female-reindeer-grow-antlers |
| Castrated males (most working sled reindeer) keep their antlers on a cycle like the females' | PBS NewsHour, same page (the reason the "Rudolph is a girl" argument isn't airtight) |

- That second fact is why the script says "Or a neutered boy." It keeps the joke honest: a reindeer with antlers at Christmas is a female or a castrated male.
- "Those are girls" is said about the two reindeer in the pen, which both have antlers in December. No claim about any real animal or farm.
- The reindeer is drawn from scratch: brown coat, white bib, black nose (not a red one), a plain red collar with a brass bell. No character art.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_reindeer"]`)

1. GF: [soft, smiling] Aww. Santa's boys.
2. CHAD: [casual] Those are girls.
3. GF: [confused] What?
4. CHAD: [casual] Boy reindeer drop their antlers in early winter.
5. CHAD: Girls keep theirs till spring.
6. GF: [flat] So Rudolph's a girl.
7. CHAD: [casual] Or a neutered boy.
8. GF: [suspicious] Who told you that?
9. CHAD: [casual, sure] Saw it on a reel.
10. Tag, no words: the reindeer leans over the fence and licks his hair.

Voices: `gf_v1`, `chad_v2`. Take: 16.7 s raw (lines 4 and 5 were one line in the first take, too long for a caption, so it was split and retaken).

## Shot sheet

Look: a Christmas market at nightfall. Purple dusk sky, wooden huts with snowy peaked roofs, lit counters and garlands, string lights zigzagging overhead, a straw-floored pen behind a split-rail fence with two reindeer, a fire barrel front left. Named lights: the fire barrel (warm, flickering: the light that moves), the huts' counters behind. The big moment is the tag: the camera pushes in as the reindeer's head comes over the fence into his close-up.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Aww. Santa's boys. | her face and the reindeer's antlers behind (frame one, the hook) | fire barrel | medium close, slow creep | hit |
| 2 | Those are girls. | the chad on the log | fire, flicker | single, locked | hit |
| 3 | What? | her, palm out | fire | single | breath |
| 4 | Boy reindeer drop their antlers... | the chad, shrug | mixed | pull-back to the wide, the pen revealed | the claim |
| 5 | Girls keep theirs till spring. | both, the reindeer between them | mixed | wide two-shot | settle |
| 6 | So Rudolph's a girl. | her, hands on hips | fire | single | breath |
| 7 | Or a neutered boy. | the chad | fire | single | hit |
| 8 | Who told you that? | her, lids down | fire | single | settle |
| 9 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 10 | (tag) | the reindeer's head over his shoulder, the lick | fire | push-in from the two-shot | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: cloth as the reindeer leans in, a soft cloth rub for the lick. No dings, no hum, no bell jingle loop.

## Kit additions

- `toon_rooms.reindeer()` (lean, look, tongue, blink), `reindeer_pen()`, `pen_log_front()`, `pen_light()`, `fire_level()`.
- `toon_episode.EPISODES["toon_reindeer"]`, `render_reindeer`.

## Scroll patrol

Skipped this run (two episodes in one run). Frame one is her cooing with the antlers behind her and the hook on screen.

## Questions (ops/questions.md)

A1. Set: a reindeer pen at a Christmas market, where people see live reindeer in December. Look: 2D (Austin, Dec 5). Cast: the girlfriend and the chad. Opening: her and the antlers.
A2. The last three posts before today: Santa's Red Suit (mall, the friend), Mistletoe (party hallway, the girlfriend), All-Nighter (library). Today's 12:30 is Spiked Cocoa (town square, mom). New set; the girlfriend was in Mistletoe yesterday, but not in the post before this one.
A3. Outdoors at a holiday market at nightfall.
A4. The girlfriend, the chad and the reindeer, which is the joke.
A5. Austin's intent: 2D only, both slots filled.
A6. No reference reel.
B7. Still off: the chad sits on a log while she stands (the 2D chad is drawn seated). Chosen.
B8. Likely next note: comments are near zero, so the caption asks an easy question.
B9. Follows the Dec 1 to Dec 7 notes.
B10. Someone who saw the tree lighting at 12:30 sees a market, the girlfriend and a reindeer.
B11. Slot: 20:30 ET, nothing else queued for it.

## QA

- `qa_final.py chad_reindeer out/toon_reindeer/toon_reindeer.mp4`: PASS. 18.9 s, 28.8 MB, -14.1 LUFS, true peak -1.3 dBTP, no steady tones, every scripted word heard in the final MP4. Whisper also read the whole take before any frame.
- Rendered with `pipeline/toon_chunks.py` (the laptop's commit was nearly full; see the Spiked Cocoa pack).
- Watched: the frame sheet, the hook on frame 0, and the tag frame by frame (the reindeer leans over from about 16.2 s and licks his hair at about 17.6 s; he keeps scrolling).
- Fixed on the way: the first build put the reindeer's white bib and a wide red collar next to his shoulder as one blob, and its head hid behind his. The bib is slimmer now, the collar is a thin strap with a bell, the reindeer stands further left so its head shows between them, and in the tag its head is drawn a second time over him (clipped above the fence) so the lick reads.

Caption: "Male reindeer drop their antlers in early winter, so the ones with antlers at Christmas are girls (or neutered boys). Send this to whoever says Rudolph is a boy. Boy or girl? #christmas #reindeer #funfacts"
