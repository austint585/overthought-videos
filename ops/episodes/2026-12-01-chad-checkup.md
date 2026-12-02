# Checkup (2026-12-01-chad-checkup)

**Why now:** Austin DMed @calisthenics_arc_'s "POV: Calisthenics athletes at a doctor's appointment" on Wed Nov 25 (https://www.instagram.com/p/DgKiBS2othU/, 18.8 s, about 3.3K likes in six days), and it was never logged or made. On Dec 1 he asked in chat for "something based off of what I've been DMing" and said there should already be a DMed idea to "either copy or build off of". His Nov 27 DM notes say to focus on what goes viral, that episodes don't have to be educational, and to use a different background audio from one of the reels he sent.

**Format:** game cutscene in the PS2-FMV look of the career-day kit (`career_scene.py` people, full-resolution render, crunchy textures). There's a new set, `pipeline/checkup_scene.py`, a small exam room, run by `render_cutscene.py chad_checkup`. The music is the reference reel's own bed, split with Demucs and cut to a 4.57 s loop (`out/ref/calisthenics/bed_loop.wav`, never committed). There are no stat tags and no UI dings.

## The reference, beat by beat (watched with watch.py)

| t (s) | Who | Their line | Shot |
|---|---|---|---|
| 0.0 | Doctor | "Your BMI says you're overweight." (keyword yellow) | old doctor on a stool, clipboard, exam room, hook text on top |
| 2.0 | Athlete | "It's muscle." | doctor close |
| 3.0 | Doctor | "That's what they all say. Any physical activity?" | doctor close, writing |
| 6.0 | Athlete | "Calisthenics." | |
| 7.0 | Doctor | "So, none." | |
| ~8.5 | (stunt) | | nurse frozen in the doorway, clipboard and papers on the floor, his feet at the top of frame |
| ~11 | Doctor | "...I'm changing it to built different." (yellow) | doctor writing |
| 13.5 | Athlete | "You met me at a very calisthenics time in my life." (yellow word) | the athlete close, black tee, cap, chain |

The joke is the BMI-versus-muscle argument everyone in the gym niche has had, then a stunt that proves him right, then a riff on a famous movie line.

## Questions (`ops/questions.md`, part A)

1. **Where the big choices come from:**
   - The idea is Austin's Nov 25 DM, picked on his Dec 1 word ("copy or build off of").
   - The beats and their order are the reference's.
   - The look is his Nov 27 DMs (@unemployed_corp, @retirdclub).
   - The music is his Nov 27 DM ("use one of the ones I've sent you").
   - Regular Reel, not trial: his Nov 27 DM, confirmed in chat on Dec 1.
   - Ending on "Saw it on a reel" is a habit from our hit (Saw It On A Reel: Turkey, 27.6K). I kept it on purpose: it's the answer to the stunt, and the series line.
2. **Last three posts:**
   - Career Day: classroom, fifteen people.
   - Rudolph: living room, low-poly.
   - Full Price: line art.

   The exam room, the doctor and the nurse are all new. The first frame (an old doctor on a stool, clipboard, scale behind him) is new.
3. **Where it happens:** a small, slightly dated GP exam room, the same as the reference. Exam table with paper, a balance-beam scale with a height rod, a beige CRT, an anatomy poster, cabinets, cool fluorescent light.
4. **Who's on screen:** the doctor, our chad as the patient (the uncle spec: blond, shades, black tee, track pants) and a nurse who only appears for the stunt. Nobody else.
5. **Austin's intent:** a reel he already saw doing well in this exact look, made ours so it can travel the same way. Our chad and our words, the same beats and pacing, no lecture.
6. **Side by side:** the reference frame sheet is in `pipeline/out/watch/DgKiBS2othU/sheet.png`; ours goes next to it in `pipeline/out/chad_checkup/compare/` before the full render.

## Script

| Who | Line | Notes |
|---|---|---|
| Hook (frame 0) | "pov: unc's first checkup in six years" | |
| Doctor | "Your BMI says you're overweight." | "overweight" yellow, like the reference |
| Chad | "That's aura." | |
| Doctor | "They all say that." | not looking up |
| Doctor | "Any exercise?" | "exercise" yellow |
| Chad | "I watch gym reels." | |
| Doctor | "So, none." | writing it down |
| (stunt) | | hard cut: the chad is in a human flag on the scale's height rod, papers in the air, the nurse frozen in the doorway |
| Doctor | "Where did you learn that?" | staring up |
| Chad | "Saw it on a reel." | orange punchline, still horizontal |

Our words throughout. Theirs are "It's muscle", "That's what they all say", "Any physical activity?", "Calisthenics", "So, none", "built different" and the movie line. "So, none." stays because it's two plain words and the beat the joke turns on. Every other line is rewritten.

## Facts

None claimed. It's a bit. BMI calling muscular people overweight is common knowledge and isn't stated as a fact on screen.

## Shot sheet

Look: cool fluorescent exam room (blue-grey walls, white coat, pale vinyl), one warm practical (the CRT glow), the chad in black. The accent is the orange punchline, and yellow only marks the doctor's two keywords.
Big moment: the hard cut to the human flag (the stunt beat), with the biggest sound (whoosh, metal creak, papers) after the still beat of "So, none."

| Shot | Eye | Light | Lens and move | Beat |
|---|---|---|---|---|
| 1. Doctor on the stool, low three-quarter, scale and CRT behind, hook text | the hook, then his face | ceiling panel above him, CRT warm behind | 28 mm, slow push | breath |
| 2. The chad on the exam table, over the doctor's shoulder | his face, shades | the panel, a cool edge from the window | 35 mm, still | hit |
| 3. Doctor close, eyes on the clipboard | his face | panel key | 40 mm, slow push | breath |
| 4. The chad close | his face | | 40 mm, still | hit |
| 5. Doctor close, writing | the pen | | 40 mm | settle (a beat of stillness before the cut) |
| 6. Wide: the flag along the back wall, papers falling, the nurse in the doorway, the doctor turning | the flag | everything lit; the biggest change of the video | 22 mm, small push-in | the big moment |
| 7. Doctor close, looking up | his face | | 40 mm | breath |
| 8. The chad in the flag, medium | his face, sideways | | 32 mm, still | hit, orange |

## Iterations (stills against the reference)

1. **First stills:**
   - the doctor's code-built lab coat didn't render (the mask kept zero vertices: MakeHuman's "Left/Right/Mid" groups weigh 1.0 on every vertex and won the dominant-bone test)
   - the tie read as a strip of skin
   - frame one was mostly the chad's back
   - the doctor's close-ups cut off his head
   - the flag's legs blocked the "Where did you learn that?" shot
   - the punchline shot was a black blur
2. **Round two:**
   - The coat works: a shell over the body that bends with the pose, open in a V over a light blue shirt and a brown tie, with the stethoscope.
   - The flag pose checked out bone by bone (body level at 1.02 m, hands on the rod at 0.21 and 1.83 m); the camera had just been too close.
   - The wide moved to the front-right corner at 18 mm, so the whole flag, the doctor, the papers and the nurse fit. The exam table is hidden for that one shot so it doesn't fill the bottom of the frame.
3. **Round three:**
   - Frame one is the "pov" of the hook: from the chad's eyes, down at the doctor reading his chart, CRT behind him. That's the same opening as the reference. The patrol's idea of showing the chad in frame one hid the doctor every way I framed it, so it's dropped.
   - The coat got a solid edge and a narrower V.
   - The hook breaks into two even lines.
   - The calendar and the hand-wash sign moved onto the wall behind the chad.

## Questions, part B (before the queue)

7. **What's still off against the reference:**
   - Their doctor is older and more lined; ours reads late fifties.
   - Their athlete is jacked; ours is the series chad (a chadlite build, as Austin's note on this reel said).
   - Their stunt is offscreen (feet at the top of frame); ours shows the whole flag, on purpose, because it's the one big moment.
   - Our strand hair doesn't fall with gravity in the flag, so it sticks out sideways.
   - Their nurse moves; ours is a frozen pose in the doorway for two seconds.
8. **Predictable next note:** "the hair should hang down in the flag", or "make the doctor older". Both are small; I'd take them on a re-render if he asks.
9. **Earlier notes still followed:**
   - no stat tags and no coin dings
   - the music bed is from a reel he sent
   - regular Reel
   - new scenery
   - no em dashes
   - our own words
   - no merch end card
10. **Same as yesterday's post?** No. The last post was Career Day (classroom). This is an exam room with a new cast and a new structure.
11. **Slot:** checked against the clock before queueing (see Slot).

## Caption

"Send this to the friend who calls watching gym reels a workout. #gym #calisthenics #funny"

Patrol (`2026-12-01-chad-checkup-patrol.md`, 7 then 8 of 10): I took the new caption (the first draft gave the turn away) and frame one with the chad visible on the table behind the doctor, so the original's viewers see a different reel at 0:00. I skipped swapping "aura" back to "muscle": that's the original's line, and "aura" is the target viewer's own word.

## Version 2 (overnight, Dec 1)

- **Voices:**
  - Re-voiced with the designed full-band voices (`chad_v2` for the chad, `gp_v1` for the doctor).
  - Every line passed `qa_lines` (words, no repeats, top end), after retakes: "Jim Reales", a doubled line, and two dull doctor takes that his acting notes had caused.
  - Before, every take was cut off at 11 kHz.
- **Mix:**
  - Per-line EQ and loudness matching.
  - The music 12 dB under the dialogue (it had been 1.5 dB).
  - Mastered to -14.9 LUFS with a -1.4 dBTP true peak.
  - No steady tones, and the transcript of the MP4 is word-perfect.
- **Picture:** the doctor's close-ups moved down to chest height, so his face reads while he looks at the chart. That was the main gap in the side-by-side with the reference (`pipeline/out/chad_checkup/compare/side_by_side.png`).

## Final checks (Dec 2, 03:30 ET)

- Re-rendered only the two doctor shots with the lowered cameras (173 frames, `render_cutscene.py chad_checkup shots doc,doc_write`, 8 minutes), then compared side by side with the reference again. His face reads in every close-up now, with the captions on his chest.
- "They all say that." had its caption across his mouth, so on that line it moved down (`cap_bottom` 1480).
- `qa_final` PASS: 18.7 s, -14.9 LUFS, -1.4 dBTP, no steady tones, every scripted word heard. `qa_mix`: 12.0 dB between voice and music.
- File: `videos/2026-12-2_Checkup.mp4`.

## Slot

Wed Dec 2, 20:30 ET, after Wrapped at 12:30. Austin, Dec 1: fewer posts a day is fine. This is his DM, so it goes out the same day as the timely one.
