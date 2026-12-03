# Cookies (Dec 3 2026, make run)

Grandpa guards the Christmas cookie tray because "he'll be bouncing off the walls". The chad, mid-cookie, cites the 1994 sugar-placebo study. It ends on "It's in your head." Then grandpa quietly takes a cookie.

First episode on the stop-motion figurine kit, with a new kitchen set. Austin hasn't picked a look yet (ops/director.md section 0). This one is made on the kit because it's the lead candidate and MakeHuman is ruled out. If he rejects the look, this episode goes with it.

## Picking the idea (ops/director.md section 2)

DM check: the newest message in the thread is the Dec 2, 9:20 pm style note, which is already logged. Nothing new to remake.

| Candidate | This week | Send target | From Austin | Bit fits | One picture | Buildable tonight | Total |
|---|---|---|---|---|---|---|---|
| Sugar makes kids hyper (cookie season) | 2 | 2 (the aunt or grandpa guarding the cookies) | 1 (the turkey-blame format he liked) | 2 | 2 (grandpa's hand over the tray, chad eating one) | 2 | 11 |
| Finals week, "I'm studying" (reels) | 1 | 1 | 1 | 2 | 1 | 1 (needs a dorm set and new poses) | 7 |
| "You lose most heat through your head" (beanie season) | 1 | 1 | 1 | 2 | 1 | 2 | 8 |

Sugar wins. It's the same shape as the only breakout since Nov 6 (Blame The Turkey, 29K plays and 334 shares): a belief every viewer hears at a family table this month, with the chad deadpanning the correction.

## Facts

- Hoover & Milich (1994), "Effects of sugar ingestion expectancies on mother-child interactions", *J Abnorm Child Psychol* 22(4):501-515. https://pubmed.ncbi.nlm.nih.gov/7963081/
  - 35 boys aged 5 to 7 whose mothers called them sugar-sensitive. Every boy got aspartame (the placebo).
  - Mothers told their son had a big dose of sugar rated him more hyperactive, and they hovered and criticised more.
- Assumption, said out loud: the script compresses this to "scientists told moms their kid had sugar". Only half the mothers were told that; the other half were told placebo. The joke rests on the half that was told sugar, which is what the line says.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_cookies"]`)

1. GRANDPA: No more cookies. He'll be bouncing off the walls.
2. CHAD: Sugar doesn't do that.
3. GRANDPA: Says who?
4. CHAD: In ninety-four, scientists told moms their kid had sugar. (caption: In '94, ...)
5. CHAD: It was a placebo.
6. CHAD: They still said he was hyper.
7. GRANDPA: So what is it?
8. CHAD: It's in your head.
9. Tag, no words: grandpa reaches over and takes a cookie off the tray.

Voice: retake v3 (`scene_s3-pro_v3.wav`), made after the short-note change (Austin, Dec 3: the voice "sounds slow"), with 0.3 s turn gaps (`turn_gap`). The final cut is 16.9 s with the tag. Whisper heard all 42 words. The first take (18.3 s) was rendered once and dropped as too slow.

## QA

- qa_final (chad_cookies): 16.88 s, 9.6 MB, -14.2 LUFS, true peak under -0.9 dBTP (master ceiling -1.6, because the AAC encode added 0.3 dB of overs at -1.0), no steady tones, every word heard. PASS.
- Voice vs bed while talking: 15.6 dB gap (want 12+). qa_mix.py only handles per-line episodes, so this was measured from the fig mix.
- Watched: sheet at 2 fps, plus the hook and tag frames at full size. Captions stay off faces, nothing bright sits behind the strips, and the tag reads (grandpa lifting a cookie).

Caption (posted): "Every kid got a placebo, and the moms told it was sugar still called him hyper (1994 study). Send this to whoever's guarding the cookies. #christmas #parenting #science"

## Shot sheet

Look: a warm kitchen at night. Colours are honey walls, a moss cardigan, a black tee and a navy window. The accent is the coloured Christmas lights. The big moment is the punch-in on "head".

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | No more cookies... | grandpa's hand over the tray, chad biting one (frame one = the joke) | the green pendant pooling on the table, the snowy window behind | 32 mm wide, slow creep in | breath |
| 2 | Sugar doesn't do that. | chad's face, the cookie in hand | table bounce up into his face, cool window rim | 70 mm single, f/2.8 | hit |
| 3 | Says who? | grandpa, brows up | pendant plus bounce, fridge soft behind | 70 mm | settle |
| 4 | In '94... | chad from the other side | same, lights chasing in the bokeh | 70 mm | hit |
| 5 | It was a placebo. | grandpa listening (reaction) | same | 70 mm | settle |
| 6 | They still said he was hyper. | chad | same | 70 mm | hit |
| 7 | So what is it? | grandpa, thrown, hand off the tray | same | 70 mm | breath |
| 8 | It's in your head. | chad, centred | same | 55 to 72 mm push-in (the one camera move) | big moment |
| 9 | (tag) | grandpa's hand taking a cookie | pendant on the tray | 55 mm medium | button |

Moving light: the Christmas lights chase slowly through every shot. The stop-motion exposure flicker sits on top of that.

## Sound plan

- Voices: `gp_v1` (grandpa, reused from the designed weary-doctor voice) and `chad_v2`.
- Bed: the @calisthenics_arc_ bed (from a reel Austin sent), ducked under the dialogue.
- Tag: a sleeve rustle and a soft tray tap. No dings.

## Scroll patrol

Done inline, one pass. See `2026-12-03-chad-cookies-patrol.md`.

## Questions (ops/questions.md)

A1. Set, cast, look: the kitchen comes from "where would this happen" (Q3). The figurine look comes from Austin's Dec 2 DM ("make your own style"); the kit is the lead test in director.md. The cast is the chad plus grandpa, both needed for the joke. The 20 s length comes from the director brief (15 to 25 s).
A2. The last three posts were Wrapped (a car at night), Checkup (the MakeHuman exam room) and Career Day (a classroom). This is a new set, a new cast pairing and a new look, and the opening is a wide of a kitchen table.
A3. Christmas cookies get guarded at a kitchen table, so that's the set.
A4. Only grandpa and the chad. The kid is the "he" offscreen.
A5. Austin's intent is a post people send, in a look nobody else has. The figurine kit is that look; frame one is a readable joke with the sound off.
A6. No reference reel this time. The closest earlier work is the fig_checkup look test, which this matches in style.

B7. Still off, chosen on purpose: the wide has empty wall above the window, which holds the hook text. Grandpa is a recast doctor (same sculpt in a cardigan); nobody has seen the figurine doctor, because the posted Checkup used MakeHuman. The chad's hair locks are still a little regular (a known kit note).
B8. Predicted next note: "is this look approved?" It isn't yet. Flagged in the final message.
B9. Holds every standing rule: no em dashes, no link in bio, regular Reel, no dings, no hum bed, crisp sound gates.
B10. Nobody would mistake it for yesterday's car or the exam room.
B11. Slot 20:30 ET today. The render finishes in the early afternoon.
