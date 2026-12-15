# Saw It On A Reel: Breakup Season (Dec 15 2026, made by the Dec 14 make run)

A diner at 1 am. The friend in the hoodie stares at his phone: "She wants to talk." The chad, eating his fries: "It's December 15th." "So?" "Facebook breakups peak the two weeks before Christmas." "Why?" "Nobody wants to bring you home." On that line the OPEN sign behind them stutters and dies. "Where'd you hear that?" "Saw it on a reel." Tag: the phone buzzes again and the chad slides his fries across to him.

## Picking it

From the weekly plan (`ops/plan/2026-12-12.md`, episode 2), scored there 11 of 12. This run started at 20:47 ET on Dec 14, after both of that day's slots, so it goes to Dec 15 at 12:30 and the line says "December 15th" instead of the 14th. Shooting Stars (Dec 13) is stale and was dropped. Breakup Season keeps until Dec 24.

| This week | Send target | From Austin | Bit fits | One picture | Buildable | Total |
|---|---|---|---|---|---|---|
| 2 | 2 | 1 | 2 | 2 | 2 | 11 |

No DM check: the Chrome the extension drives was on Instagram's login page, not signed in as @overthought.daily.

## Facts

| Claim | Source |
|---|---|
| David McCandless and Lee Byron charted about 10,000 Facebook status updates mentioning a breakup; breakups climb from early November and peak in the two weeks before Christmas, with Christmas Day the low | NPR, Robert Krulwich, "The Loves Me Not Season" (Nov 16 2010), https://www.npr.org/sections/krulwich/2010/11/16/131364910/the-loves-me-not-season ; The Week, https://theweek.com/articles/489666/relationship-alert-amazing-facebook-breakup-graph |
| Byron's suggested reason: end-of-year reflection, or everyone heading home for the holidays | ABC News / Good Morning America, Dec 3 2010, https://www.goodmorningamerica.com/news/story/christmas-breakups-romantic-relationships-end-holidays-12307305 |

- It's status-update data from around 2010, not a survey, so the line says "Facebook breakups" and never "most couples".
- "Nobody wants to bring you home" is the chad's version of the suggested reason: the joke, not a finding.
- The search also turned up a note that the chart wasn't normalized for total posts per day. The line only claims the peak in the posts, which is what the chart shows.

## Script (one take, Fish S3 Pro, `render_cutscene.EPISODES["chad_breakup"]`)

1. FRIEND: [nervous] She wants to talk.
2. CHAD: [casual] It's December fifteenth.
3. FRIEND: [confused] So?
4. CHAD: [casual] Facebook breakups peak the two weeks before Christmas.
5. FRIEND: [quiet] Why?
6. CHAD: [dry] Nobody wants to bring you home.
7. FRIEND: [flat] Where'd you hear that?
8. CHAD: [casual, sure] Saw it on a reel.
9. Tag, no words: his phone buzzes with a second text; the chad slides his plate of fries over.

Voices: `friend_v1`, `chad_v2`. Take 13.5 s raw; 0.91 s of dead air cut (turn gap 0.3). Whisper heard every word ("15th" and "peek" are its spellings).

## Shot sheet

Look: a diner at 1 am. Red tufted banquette, a wide window onto a snowy parking lot under one sodium light, Christmas lights taped around the frame, a neon OPEN sign hanging in the window, a green pendant lamp over a mint formica table. Named lights: the pendant (warm pool on the table) and the OPEN sign (pink on the friend), the cold window behind. The big moment: the sign dies on "Nobody wants to bring you home", taking its pink off him.

| # | Line | Eye goes to | Light | Lens / move | Beat |
|---|---|---|---|---|---|
| 1 | She wants to talk. | his face and the lit phone (frame one, the hook) | OPEN sign over his head, phone glow | medium close, slow creep | hit |
| 2 | It's December 15th. | the chad, hand on chin | pendant | single, locked | hit |
| 3 | So? | the friend, palm up | sign | single | breath |
| 4 | Facebook breakups peak... | the chad pointing a fry | mixed | pull-back to the wide | the claim |
| 5 | Why? | the friend | sign | single | breath |
| 6 | Nobody wants to bring you home. | the sign stuttering off behind them | sign dies, pendant left | two-shot with a push-in | the one big moment |
| 7 | Where'd you hear that? | the friend, lids down | pendant | single | settle |
| 8 | Saw it on a reel. | the chad on his phone | phone glow | push-in | punchline |
| 9 | (tag) | the buzzing phone, the plate sliding over | pendant | wide | button |

## Sound

Bed: the @calisthenics_arc_ bed (gain 0.045, duck 0.45). Effects: a switch click as the sign dies, cloth as he slides the plate. No buzz or hum for the sign, no notification ding.

## Kit additions

- `toon_rooms.diner_booth()`, `diner_table()`, `diner_light()` (new set).
- `toon_cast`: hand kinds `text` / `text_buzz` (a phone held screen-out with a message), `fry`, `mug`; chad gestures `fries`, `eat_fry`, `fry_point`, `slide`; friend gestures `phone`, `phone_low`, `phone_up`, `phone_buzz`.
- `toon_episode.EPISODES["toon_breakup"]`, `render_breakup`, `_neon`.

## Scroll patrol

Skipped (two episodes in one late run, and the plan's weekly limit). Frame one is the friend's worried face over his lit phone, the OPEN sign above him, with "she texted 'can we talk' in december" on screen.

## Questions (ops/questions.md)

A1. Set: a diner at 1 am, where people go to talk things through. Look: 2D (Austin, Dec 5). Cast: the friend and the chad. Opening: the friend and his phone. All chosen for this idea, none carried over.
A2. The last three posts: Reindeer (market pen, the girlfriend), Spiked Cocoa (town square, mom), Santa's Red Suit (mall, the friend). New set; the friend was last on Dec 7.
A3. A late-night diner booth.
A4. The one who got the text, and the chad.
A5. Austin's intent: 2D only, both slots filled, posts people send to someone.
A6. No reference reel.
B7. Still off: they sit side by side on one banquette facing us rather than across the booth (the kit draws people facing the camera). Chosen.
B8. Likely next note: shares are near zero, so the caption names who to send it to and asks for a date.
B9. Follows the Dec 1 to Dec 7 notes (2D, short acting notes, turn gap, no dings).
B10. Someone who saw the reindeer post sees a different room, cast and light.
B11. Slot: Dec 15 12:30 ET, nothing else queued for it.

Caption: "Breakups on Facebook peak in the two weeks before Christmas. Send this to the friend who just got the can we talk text. #relationships #christmas #situationship"

## QA

- `qa_final.py chad_breakup out/toon_breakup/toon_breakup.mp4`: PASS. 15.7 s, 22.9 MB, -14.2 LUFS, true peak -1.5 dBTP, no steady tones, every scripted word heard. It first failed on "fifteenth" because Whisper writes "15th"; `qa_lines.spoken` now reads ordinals.
- Voice against bed, measured on the toon mix itself: voice -24.3 dB, music and effects -40.0 dB while talking, a 15.7 dB gap. The sign's click sits under the voice.
- Rendered with `toon_chunks.py`. Watched the frame sheet, frame 0 and the big moment (the sign stutters at about 9.1 s and is dark by 9.6 s).
- Fixed on the way: the sign hung too high (cut off on frame 0, far from him in the big moment), so it hangs lower, right over his head; the phone moved off his cheek.
