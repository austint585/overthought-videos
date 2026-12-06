# Saw It On A Reel: The All-Nighter (Dec 6 2026, made Dec 5 night in chat)

3:40 am in a library study room. The friend, in a hoodie behind his laptop with an energy drink: "No sleep tonight. All-nighter." The chad, there for the vending machine: "So you'll take the exam drunk." Twenty-four hours awake is like a 0.10 blood alcohol; the legal limit is 0.08. "Who told you that?" "Saw it on a reel." "How long have you been up?" "Two days." Tag: the friend shuts the laptop and pulls the lamp chain. In the dark only the vending machine is left, glinting in the chad's sunglasses.

From the Dec 5 weekly plan (episode 2, planned for Dec 7), moved up to the Dec 6 20:30 slot: Sunday night before finals week is when the all-nighters start. Built in the 2D kit (Austin, Dec 5: "you posted a 3d animation when i thought the 2d one was better"). The plan's button (the friend lies down) became a last exchange, so the chad gets the punchline.

## Facts

| Claim | Source |
|---|---|
| Being awake for 24 hours is similar to a blood alcohol content of 0.10%, higher than the US drunk-driving level of 0.08 | CDC NIOSH, https://archive.cdc.gov/www_cdc_gov/niosh/emres/longhourstraining/impaired.html and the nurses' training module, https://www.cdc.gov/niosh/work-hour-training-for-nurses/longhours/mod3/08.html ; OSHA citing NIOSH, https://www.osha.gov/motor-vehicle-safety/drowsy-driving |
| The underlying study | Dawson D, Reid K. "Fatigue, alcohol and performance impairment." Nature 388, 235 (1997) |

- The figure is about performance, not about being drunk. "So you'll take the exam drunk" is the chad's shorthand, and his next line says "like".
- "Legal limit" without "in every state" (Utah is 0.05).
- "Two days" is the joke: by his own fact, he's the drunkest one in the room.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_allnighter"]`)

1. FRIEND: [wired] No sleep tonight. All-nighter.
2. CHAD: [casual] So you'll take the exam drunk.
3. FRIEND: [flat] I don't drink.
4. CHAD: [casual] Twenty four hours awake is like point one blood alcohol.
5. CHAD: Legal limit's point oh eight.
6. FRIEND: [suspicious] Who told you that?
7. CHAD: [casual, sure] Saw it on a reel.
8. FRIEND: [tired] How long have you been up?
9. CHAD: [casual] Two days.
10. Tag, no words: the laptop shuts, the lamp clicks off.

Lines 4 and 5 were one line in the take; they're split for the captions ("24 hours awake is like 0.10 blood alcohol." / "Legal limit's 0.08.", numerals on screen, spoken words in the voice). Voices: `friend_v1` and `chad_v2`. Take: 16.4 s raw, Whisper heard all 46 words, 2.9 words a second.

## Shot sheet

Look: a dark campus library at night. Dark oak panelling, two tall black windows with a far lamp and light snow, a wall clock at 3:40, a bookshelf, a glass door to the hall with a vending machine glowing at the end. Named lights: the green banker's lamp (warm), the laptop screen on the friend's face (cool, flickers as he scrolls), the vending machine (cyan, far right). The big light change is the tag.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | No sleep tonight. All-nighter. | the friend, eyes wide, energy drink up (frame one, the hook) | laptop glow on his face | close, slow creep | hit |
| 2 | So you'll take the exam drunk. | the chad with a bag of chips | lamp | single | settle |
| 3 | I don't drink. | the friend, hands up | laptop | single | breath |
| 4 | 24 hours awake... | the chad, hand out | lamp | pull-back, close to two-shot | big claim |
| 5 | Legal limit's 0.08. | both, the friend's brows up | lamp | two-shot | settle |
| 6 | Who told you that? | the friend, lids down | laptop | single | settle |
| 7 | Saw it on a reel. | the chad thumbing his phone | screen glow | single | hit |
| 8 | How long have you been up? | the friend, tired | laptop | single | breath |
| 9 | Two days. | the chad, deadpan | lamp | push-in | punchline |
| 10 | (tag) | the laptop shutting, then the lamp going out | everything off but the vending machine; a glint in his sunglasses | wide | the one big moment |

## Sound

Bed: the @calisthenics_arc_ bed, ducked under the voices. Effects: a latch thunk as the laptop shuts (Epic Stock Media lock kit), a light switch click as the lamp goes out (InMotionAudio USA Hotel). No dings, no hum (the vending machine is silent on purpose).

## Kit additions

- `toon_rooms.study_room()`, `study_table()` (books, open textbook with highlighter stripes, energy drink cans, the laptop from behind with a `lid` input, the lamp), `study_light()` (lamp, screen and vending machine light, with the lamp and screen able to go off), `banker_lamp()`.
- `toon_cast.friend(top="hoodie")`: a grey hoodie with hood, drawstrings and pocket instead of the puffer; gestures `type`, `can`, `hands_up`, `point_up`.
- The chad's `chips`, `eat` and `two` gestures; hands hold props (`chips`, `can`).

## QA

- `qa_final.py chad_allnighter out/toon_allnighter/toon_allnighter.mp4`: 18.77 s, 22.0 MB, -14.2 LUFS, true peak -1.5 dBTP, no steady tones. Every word heard except "limit's", which Whisper writes "limits": the same sound, only the apostrophe differs, so it passes by hand. Not added to `qa_lines.SAME`, because no pass of this take wrote it with the apostrophe (the same call as "tree's" on Tree Lot). Whisper writes ".1" and ".08" for "point one" and "point oh eight"; `qa_lines.spoken` now reads numerals as spoken words.
- Mix: voice 17.2 dB over music and effects while talking.
- Watched: the frame sheet, the hook frame (full hook from frame 0), and the dark tag at full size (the vending glow and the glint in his sunglasses read).

Caption: "Staying awake 24 hours hits like a 0.10 blood alcohol, according to the CDC. Send this to whoever's pulling an all-nighter tonight. #finals #college #sleep"

## Scroll patrol

Skipped this run (late-night chat run). The opening is a close on a face with the hook on frame one.

## Questions (ops/questions.md)

A1. Set: a library study room at 3:40 am is where the all-nighter happens. Look: 2D. Cast: the friend (the plan cast a pre-med; the friend plays him), the chad. Length about 19 s. Opening: a close on a face.
A2. The posts before it: Poinsettia (store, mom, same day 12:30), The Tree Lot (night lot, the friend), Ten Percent Of A Hat (front hall, mom). New set (indoors, night), the friend in a hoodie instead of the puffer, a new first frame.
A3. A campus library at 3:40 am on the Sunday before finals.
A4. Two people.
A5. Austin's intent: 2D, both slots filled.
A6. No reference reel.
B7. Still off: the chad's chip bag leaves his hand while he checks his phone. Chosen: the table hides everyone from the chest down.
B8. Likely next note: the scale of the chad against the friend. The chad is drawn bigger on purpose.
B9. Follows the Dec 1 to Dec 5 notes.
B10. Someone who saw Poinsettia at noon sees night, a library, the friend.
B11. Slot Dec 6 20:30 ET, nothing else queued for it.
