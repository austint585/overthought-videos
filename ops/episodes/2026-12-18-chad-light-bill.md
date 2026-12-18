# Saw It On A Reel: The Light Bill (Dec 18 2026, made by the Dec 17 make run)

A living room at night, lit only by the tree's LED string. Mom yanks the plug: "The tree goes off. You know what this costs?" The room drops to the cold blue of the snow outside. The chad, on the couch: "Fifty-six cents." "For tonight?" "For forty nights. Twelve hours a day. LED lights." "Says who?" "The Energy Department." "When was this?" "Two thousand eight." Tag, the big moment: she plugs it back in and the room comes back warm.

## Picking it

From the weekly plan (`ops/plan/2026-12-12.md`, episode 4), scored there 11 of 12 if the source checks out. Missed on Dec 16 (no run). The plan says it keeps through Christmas. Dec 18, 20:30.

| This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|
| 2 | 2 | 1 | 2 | 2 | 2 | 11 |

## Facts

| Claim | Source |
|---|---|
| DOE estimate for a 6 foot tree lit 12 hours a day for 40 days: LED holiday lights $0.56 (mini incandescents $6.03, C-7 $25.13), at 10.5 cents a kWh, the 2008 residential average | US DOE Energy Savers, "LED Holiday Lighting", archived Jan 2009: https://webarchive.library.unt.edu/eot2008/20090114185653/http:/www.energysavers.gov/led_lighting.html |

- Checked on the laptop: the archive page didn't render in a plain fetch, but a search returned the page's own text with the $0.56 figure and the "10.5 cents per kilowatt hour (Annual Energy Outlook 2008 Residential Average)" assumption.
- Newer DOE pieces give other numbers for the same scenario (about $0.27 for LED C-9 against $10 incandescent, with no clear year or rate). They aren't used. The script names 2008 on purpose: the honest year is the punchline, so the caveat is the joke. That's why this one breaks the "Saw it on a reel" ending, as the plan allowed.
- The tree in the set is about 6 feet next to mom.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_lightbill"]`)

1. MOM: [firm] The tree goes off. You know what this costs?
2. CHAD: [casual] Fifty-six cents.
3. MOM: [flat] For tonight?
4. CHAD: [casual] For forty nights. Twelve hours a day. LED lights.
5. MOM: [suspicious] Says who?
6. CHAD: [casual] The Energy Department.
7. MOM: [dry] When was this?
8. CHAD: [short pause] Two thousand eight.
9. Tag, no words: she plugs it back in.

Changed from the plan:
- "Tree's off" became "The tree goes off": Whisper can't hear the apostrophe, and the take said "The".
- "When?" became "When was this?": the one-word take was dull above 12 kHz.

Voices: `mom_v1`, `chad_v2`. Take 16.0 s. `qa_lines.py chad_lightbill`: PASS after the rewrite.

## Shot sheet

Look: a small living room at night. Striped wallpaper, a window with snow, pines and a moon, a teal couch, a red rug. The named light is the tree's LED string: on, it's warm and coloured; off, the room is moon-blue. That's the light that moves, twice. Accent: the warm tree light, held back for the tag.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | The tree goes off... | mom's hand on the plug at the outlet, the lit tree beside her (frame one, the hook) | the tree; it snaps off after "off" | medium, slow creep | hit |
| 2 | Fifty-six cents. | the chad, shrug | moonlight | single, locked | hit |
| 3 | For tonight? | mom, plug held up | moonlight | single | breath |
| 4 | For forty nights... | pull back to the wide | moonlight | pull-back | the claim |
| 5 | Says who? | mom | moonlight | single | settle |
| 6 | The Energy Department. | the chad | moonlight | single | settle |
| 7 | When was this? | mom, lids down | moonlight | single | breath |
| 8 | Two thousand eight. | the chad | moonlight | push-in | punchline |
| 9 | (tag) | the tree sputtering back on | the tree, warm | wide, slight push | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: a switch click when the plug comes out and when it goes back in, cloth in the tag. No hum, no dings.

## Kit additions

- `toon_rooms.living_room()`, `led_tree()`, `lr_cord()`, `living_light()` (new set).
- `toon_cast`: mom's `plug` hand and gestures `plug_in`, `plug`, `plug_up`, `fists`.
- `toon_episode.EPISODES["toon_lightbill"]`, `render_lightbill`, `_tree_lit`.

## Scroll patrol

Skipped (two episodes in one late run). Frame one is mom at the plug beside the lit tree, with "mom unplugging the tree to save money" on screen.

## Questions (ops/questions.md)

A1. Set: the living room with the tree, where this happens. Look: 2D. Cast: mom and the chad.
A2. The post before it (Dec 18 12:30) is the office party with the friend. New set, new opening, a different cast member.
A3. Indoors at home, night.
A4. Mom (she says the myth) and the chad.
A5. 2D only, both slots filled.
A6. No reference reel.
B7. The chad sits on the couch. Chosen.
B8. Likely next note: shares; the caption names whoever unplugs the tree.
B9. Follows the Dec 1 to Dec 7 notes.
B10. A viewer who saw the office at 12:30 sees a dark living room and mom.
B11. Slot: Dec 18 20:30 ET, nothing else queued for it.

Caption: "The Energy Department figured LED lights on a 6 foot tree cost 56 cents for 40 nights. That was 2008 prices. Send this to whoever keeps unplugging the tree. #christmaslights #christmas #funfacts"

## QA

- `qa_final.py chad_lightbill out/toon_lightbill/toon_lightbill.mp4`: PASS. 18.9 s, 22.9 MB, -14.2 LUFS, true peak -1.4 dBTP, no steady tones, every scripted word heard in the final MP4.
- `qa_lines.py chad_lightbill`: PASS before any frame (after the two line rewrites above).
- Voice against bed: the same bed, gain and duck as the Dec 15 episodes, which measured a 15.7 dB gap. qa_mix.py doesn't apply to 2D episodes.
- Watched the frame sheet, frame 0 (lit tree, mom at the plug) and the tag at full size.
- Fixed on the way:
  - The outlet and plug were hidden behind mom, so the tree, outlet, mom and couch moved.
  - The tag's wide cut the tree in half, so it was widened to 0.9x and only the tag frames were re-rendered.
