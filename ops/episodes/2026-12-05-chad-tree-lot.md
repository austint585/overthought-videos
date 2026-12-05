# Saw It On A Reel: The Tree Lot (Dec 5 2026, make run)

The employed friend balks at a $90 tree at a night tree lot. The chad, in a tee on a hay bale, says the tree is about seven years old, and some take fifteen. "Where'd you even learn that?" "Saw it on a reel." The friend: "So the tree's had a job longer than you." Tag: the chad puts a hand on his heart for the tree.

From the Dec 5 weekly plan (episode 1, planned for Dec 6), moved up to today's 20:30 slot: today is the first full weekend of December, peak tree buying, and nothing was queued for today. Built in the 2D kit (Austin, Dec 3: "Keep improving that 2d animation"), not the plan's MakeHuman kit; the plan says its scripts don't depend on the kit.

## Picking the idea (ops/director.md section 2)

DM check: skipped. The Claude in Chrome extension had no connected browser this run, so the @overthought.daily inbox was not read.

| Candidate | This week | Send target | From Austin | Bit fits | One picture | Buildable today | Total |
|---|---|---|---|---|---|---|---|
| Tree Lot (plan #1): a $90 tree is about 7 years old | 2 (this weekend) | 2 (whoever complains about the price) | 1 (the series he liked) | 2 | 2 (the $90 tag in his face) | 2 (one new set, the friend redrawn in 2D) | 11 |
| All-Nighter (plan #2): 24 h awake is like 0.10 BAC | 1 (finals start Monday) | 2 | 1 | 2 | 2 | 2 | 10 |

## Facts

| Claim | Source |
|---|---|
| A Christmas tree takes about 7 years on average to reach a typical 6 to 7 ft, as few as 4 and as many as 15 (National Christmas Tree Association) | Old Farmer's Almanac, citing the NCTA: https://cdn.almanac.com/how-do-christmas-trees-grow ; Mental Floss: https://www.mentalfloss.com/holidays/christmas/how-long-does-it-take-to-grow-a-christmas-tree ; Fox Business: https://www.foxbusiness.com/lifestyle/25-30-million-christmas-trees-cut-down-annually-displayed-homes-businesses-across-us |

- The script says "like seven years" and "some take fifteen", both inside the NCTA range. One outlet says 7 to 10 years; "like seven" stays true either way.
- "Ninety bucks" is the price on our own board and tag, not a claim about tree prices.
- "The tree's had a job longer than you" is the joke (the chad is jobless in the series).

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_treelot"]`)

1. FRIEND: [shocked] Ninety bucks for a tree?
2. CHAD: [casual] It's like seven years old.
3. FRIEND: [flat] It's a tree.
4. CHAD: [casual] Seven years on a farm. Some take fifteen.
5. FRIEND: [suspicious] Where'd you even learn that?
6. CHAD: [casual, sure] Saw it on a reel.
7. FRIEND: [dry] So the tree's had a job longer than you.
8. Tag, no words: the chad, hand on heart, turned toward the trees; the friend side-eyes him.

Voices: `friend_v1` and `chad_v2` (designed, full band). Take: 14.7 s raw, Whisper heard all 40 words, 2.8 words a second; turn gaps cut 1.0 s of dead air. 12 to 16 kHz at -33 dB relative to the voice band (the hat take was -32).

## Shot sheet

Look: a tree lot at night. Navy sky, packed snow, olive puffer, black tee, the warm bulbs as the accent and the red "$90" as the one hot color. Named lights: the bare-bulb strings overhead (they sway, so the light moves) and the hut's lit price board.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | Ninety bucks for a tree? | the friend's wide eyes and the $90 tag he holds up (frame one, the hook) | bulb bokeh behind him | close, slow creep | hit |
| 2 | It's like seven years old. | the chad on the hay bale, deadpan | bulbs, hut board behind | single | settle |
| 3 | It's a tree. | the friend, palms out | bulbs | single | breath |
| 4 | Seven years on a farm. Some take fifteen. | the chad waving at the rows | a gust: the bulb strings swing, the glow swings with them | the one pull-back, close to wide | big moment |
| 5 | Where'd you even learn that? | the friend, lids down | bulbs | single | settle |
| 6 | Saw it on a reel. | the chad thumbing his phone, screen glow | bulbs | single | hit |
| 7 | So the tree's had a job longer than you. | the friend, pointing at him | bulbs | push-in | punchline |
| 8 | (tag) | the chad, hand on heart | bulbs, snow | wide, slow push | button |

## Sound

Bed: the @calisthenics_arc_ bed (from a reel Austin sent), ducked under the voices, the same as the last 2D post (allowed). Effects: a strong wind gust (Sonniss, Epic Stock Media park wind) under the big moment; cloth foley on the tag. No dings, no hum.

## Kit additions (`pipeline/toon_cast.py`, `toon_rooms.py`, `toon_episode.py`)

- `friend()`: the employed friend in 2D. Short dark hair with a side part, trimmed beard, rectangular glasses, olive puffer with quilted baffles, charcoal scarf, jeans, boots. Gestures `GEST_FRIEND`: tag, palms, rest, point.
- `price_tag()`: a manila tag on a string with a hand-written price.
- `tree_lot()` / `tree_lot_light()`: far fir row, netted trees leaning on rails, a hut with a lit price board, a hay bale, three swaying bulb strings with a `gust` input.
- `toon_episode.mix()` now plays a beat's own `"sfx"` list, not only stunt effects.

## QA

- `qa_final.py chad_treelot out/toon_treelot/toon_treelot.mp4`: 16.17 s, 22.5 MB, -14.1 LUFS, true peak -1.4 dBTP, no steady tones. Every word heard except "tree's", which Whisper writes "trees": the same sound, only the apostrophe differs, so it passes by hand (not added to `qa_lines.SAME`, since no pass of this take wrote it with the apostrophe).
- Mix: voice 18.1 dB over music and effects while talking (want 12+). The first render had the wind gust over "Seven years on a farm" at 0.32 and the voice fell under it; re-rendered with the gust at 0.07.
- Watched: the frame sheet (a frame a second) and every beat at full size. Captions sit on chests, never on faces; nothing bright behind white words (the bulbs sit above the caption band). The $90 tag reads in frame one.

Caption: "Your Christmas tree spent about seven years on a farm. Send this to whoever's complaining about the price. #christmas #christmastree #funfacts"

## Scroll patrol

`ops/episodes/2026-12-05-chad-tree-lot-patrol.md`: 6 of 10, 7 of 10 on re-test. Took: the $90 tag in frame one, 0.3 s turn gaps, a roast for the last line instead of a fact. Skipped: a payoff-first opening, since it gives the fact away.

## Questions (ops/questions.md)

A1. Set: a tree lot is where "ninety bucks for a tree?" gets said (the plan's call, kept). Look: 2D, from Austin's Dec 3 message. Cast: the friend, because the plan cast him and the line is a buyer's line; the chad as always. Length about 17 s, inside the director's 15 to 25. Opening: a close on a face, from the weekly report (wide openings had the worst skip).
A2. The last three posts: Ten Percent Of A Hat (2D front hall and porch, mom and chad), Sugar Is In Your Head (figurine kitchen), Checkup (MakeHuman exam room). New set (outdoors), new line-up (the friend instead of mom), new first frame (a close on a face instead of a wide hall).
A3. A tree lot at night, on the first full weekend of December.
A4. Two people: the buyer who balks and the chad. The lot worker was cut.
A5. Austin's intent: the series he liked, in the 2D look he chose, with posts that go out on both slots.
A6. No reference reel for this episode; the reference is the 2D hat episode's look and pace.
B7. Still off: the friend's puffer arms read a little stiff when raised, and his neck is hidden by the scarf. Chosen: the chad in a tee in the snow (his look, and part of the joke).
B8. Likely next note: more motion in the wide. The gust on the big moment is the answer this time.
B9. Follows Dec 1 to Dec 3 notes: designed voices, one take, short acting notes, 0.3 s gaps, 2D, no MakeHuman, regular Reel.
B10. Someone who saw the hat post would see a different place, a different person and a different opening.
B11. Slot 20:30 ET today; the render and QA finish hours before it.
