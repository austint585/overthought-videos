# Career Day (2026-11-27-chad-career-day)

**Why now:** Austin DMed @unemployed_corp's "pov: your nephew at career day" at 8:31 pm on Nov 27 (https://www.instagram.com/p/DgQrcRtAejh/), three hours after it went up. It had 6K likes, 883 sends and 182 reposts by then. His notes were "like this" and "relate this with the same dialogue pacing". Earlier that day, at 10:53 am, he sent @retirdclub with "why can't you make your guy look like this", minutes after the low-poly Black Friday posted. Every one of our hits was a remake of a reel he DMed (`ops/make.md`, "Pick the idea").

**Format:** a game cutscene in a new look and a new kit, `pipeline/career_scene.py`. MakeHuman people are rendered at full resolution with low-resolution, unsmoothed textures and warm window light, in a code-built classroom. It's run by `pipeline/render_cutscene.py chad_career`. Our chad is the uncle, in the reference uncle's look: shaggy blond chin-length hair, sunglasses, black tee, black track pants and white sneakers. Built in code, not AI video (Austin's Nov 24 call).

## Questions (`ops/questions.md`)

1. **Sources of the big choices:**
   - The remake comes from Austin's DM. The look comes from his two DMs that day.
   - The classroom, the cast (a strict old teacher, the nephew, a doctor, a lawyer, a cop, the uncle and the class) and the shot order are all the reference's.
   - The line timings are the reference's: Austin asked for "the same dialogue pacing". I took them from a word-level transcript of the reel.
   - The words are ours.
   - The hook is the reference's own premise. It starts with "pov:", which our last three hooks did too (a habit), but here it names the trend the viewer already knows.
   - Comparing the uncle to the doctor, lawyer and cop is the reference's beat, not our table formula. There are no salary tags and no phone search.
   - The music is the same bed as before; Austin said background audio can repeat.
2. **Last three posts:**
   - Rudolph: a living room with the chad and his girlfriend, low-poly.
   - He Wanna Pay Full Price.
   - Black Friday: the patio table, low-poly.

   The classroom, the look and a cast of fifteen are all new.
3. **Where it happens:** a primary school classroom on career day. A cork board covered in crayon drawings, a CAREER DAY banner, lockers, a chalkboard, low sun through the windows.
4. **Who's on screen:** the reference's people. The chad sits at the end of the parents' row on a kid's chair with a bag of chips.
5. **Intent:** Austin wants this reel in our version, at its pacing, with our guy looking like theirs.
6. **References, side by side:** compared frame by frame in `pipeline/out/chad_career/compare/` (see "Iterations").

## Iterations (against the reference, side by side)

1. **First look test:**
   - The kids read as teenagers.
   - The glasses sat inside the faces.
   - The salute looked like a wave, and the cap floated.
   - The track-pants stripe came out as blotches.
   - The over-the-shoulder shot lost the teacher.
   - The light was flat white.
2. **Round two:**
   - The kids got younger and lost the logo tees.
   - A window went into the front wall, so the teacher's close-ups have one behind her, like the reference.
   - The light went warmer, and the cop got a belt.
   - The salute reads now. The teacher's hand still went to her mouth, and the cap now covered the eyes.
3. **Round three:**
   - The glasses are placed from the face surface, with real rims: the teacher's are cat-eye, like the reference.
   - The teacher wears a beige suit over a blouse instead of a tight sweater.
   - The stripe follows the angle around each leg.
   - The chip bag reads the right way round.
4. **Version 1 rendered** (`pipeline/out/chad_career/compare/`). Every line lands within 0.1 s of its pinned time, and the shot order matches the reference's. Three gaps were left:
   - their class is packed and ours looked empty
   - their grade is warmer and darker
   - our CAREER DAY banner crowded the top of several shots
5. **Version 2:**
   - Five more kids, so fourteen in all.
   - A smaller banner.
   - A warmer, slightly darker grade.
   - A throwaway warm-up render, because the first frame of each Blender session came out washed out while twenty people's shaders compiled.

What's left is on purpose:
- Our people are MakeHuman people, cleaner than the reference's.
- The shirt is plain black, with no shop shirt (no merch until traction).
- The kids' close-ups are seated, not standing in costume.

## Questions, part B (before the queue)

7. **What's still off:**
   - The kids' faces are a little doll-like.
   - The uncle's hair is straighter than the reference's.
   - The cop is leaner than theirs.

   None of these stop the bit.
8. **Predictable next note:** "make the class fuller" (done in version 2), or "his shirt should say something". The series shirt would be the answer once Austin picks its colour.
9. **Earlier notes:**
   - the uncle's face isn't long
   - new scenery
   - no link-in-bio, merch or shop end card (the reference ends on a shirt ad; ours doesn't)
   - no em dashes
   - quoting: the pacing is copied, the words aren't
10. **Same video as yesterday's?** No. A new look, a new set, a new cast and a new structure.
11. **Slot:** tonight's 22:30 was reachable. Tomorrow 10:30 am was picked instead, so Austin sees the new look before it posts. Nothing is queued in that slot, and the poster runs at :40.

## Script

| t (s) | Who | Line | Shot |
|---|---|---|---|
| 0.0 | hook | "pov: your nephew at career day" (until 3.75 s) | |
| 0.1 | Teacher | "A doctor," | close on a girl at her desk |
| 1.4 | Teacher | "a lawyer," | close on a boy in glasses |
| 2.8 | Teacher | "a cop," | the cop salutes |
| 3.85 | Teacher | "Aaand..." | over her shoulder to the nephew |
| 5.75 | Teacher | "you?" | same |
| 6.5 | Nephew | "Jobless. Like my uncle." | same |
| 9.6 | Teacher | "Is your uncle..." (touches her glasses) | close on the teacher |
| 10.95 | Teacher | "here?" | same |
| 11.9 | | (pan along the parents) | pan |
| 15.2 | Uncle | "Present." (orange, two-finger salute) | the cop and the uncle |
| 16.65 | Teacher | "And what does he do all day?" | close on the teacher |
| 18.85 | Nephew | "Watches reels." | stays on the teacher, who squints |
| 20.55 | The class | "Whoaaa..." | wide over the kids |
| 23.0 | | (the cop takes out a notepad) | the cop and the uncle |
| 24.6 | Uncle | "It's research, officer." (orange) | same |

26.9 s. The reference's line starts: 0.0, 1.3, 2.8, 3.9, 5.8, 6.5, 9.9, 10.8, 15.25, 16.7, 18.9, 24.7.

The reference's own words are "Unemployed, like my uncle", "Whatever he wants" and "Tutto passa, officer". Ours turn it into the reel-educated chad: "jobless", "watches reels", "it's research".

## Facts and sources

None claimed. It's a bit, not a fact video.

## Caption

"Reels count as continuing education. #careerday #uncle #funny"

The patrol's Caption Skimmer left on the first draft ("Every family has one uncle at career day"), which only repeated the hook. The second draft opened with "Tag the...", like He Wanna Pay Full Price two posts back (a habit), so it's a new joke on top of "It's research" instead.

## Slot

Planned for Sat Nov 28, 10:30 am ET, but the v2 render stopped at frame 610 of 808 on Nov 27 and nothing was queued. The Nov 28 make run resumed it from the cached frames (the seam at 610/611 is clean), passed QA (26.9 s, -13.7 LUFS, no steady tones, transcript matches) and queued it for Sat Nov 28, 8:30 pm ET, with the video sent to Austin first.
