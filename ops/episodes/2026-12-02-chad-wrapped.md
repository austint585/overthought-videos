# Wrapped (2026-12-02-chad-wrapped)

**Why now:** Spotify Wrapped is the one thing everyone shares this week. It's expected Wed Dec 2 (not announced; Spotify teased "drops soon" on Nov 30). Our only breakout since Nov 6 was the chad answering what a whole country was talking about that week (Turkey: 29K plays, 334 shares). This is that shape on this week's moment, in the PS2-FMV look Austin asked for. It's made under `ops/director.md` on the night of Dec 1, from Austin's overnight brief: research, then one really good video by morning, with crisp sound.

## Pick (director.md, section 2)

| Idea | This week | Send target | From Austin | Bit fits | One picture | Buildable tonight | Total |
|---|---|---|---|---|---|---|---|
| Chad's Wrapped: top artist "Original audio" | 2 | 2 | 1 (the series and look he asked for) | 2 | 2 | 2 | **11** |
| Checkup (his Nov 25 DM) | 0 | 1 | 2 | 2 | 2 | 2 | 9 (made too, next slot) |
| "Fix your Wrapped" panic-streaming, corrected | 2 | 2 | 1 | 2 | 1 | 2 | 10 (rests on a 2026 cutoff Spotify hasn't published) |
| Bottle-stack challenge | 1 | 0 | 0 | 0 | 1 | 1 | 3 |

## The idea

The employed friend drives the chad home at night and asks to see his Wrapped. The chad hands over his phone. He listened to 14 minutes of music all year, and his top artist is "Original audio", the label under every Reel. "Saw him on a reel."

It works before and after Wrapped drops, and it claims no facts: the 14 minutes and the artist are the joke. Spotify is only named. There's no logo, no Spotify green and no real Wrapped design; the cards are our own.

## Questions (`ops/questions.md`, part A)

1. **Sources of the big choices:**
   - The pick comes from the scoring above, run on Austin's Dec 1 brief.
   - The look is his Nov 27 DMs.
   - The music is the calisthenics bed: his Nov 27 note asked for a bed from a reel he sent, with no dings.
   - The voices are the designed full-band ones (Dec 1 research).
   - The car is new.
2. **Last three posts:** Career Day (classroom), Rudolph (living room) and Full Price (line art). Checkup (exam room) is queued for after this one. A car at night is new, and so is the friend.
3. **Where it happens:** in a car at night, where people actually play their music and show each other their phones.
4. **Who's on screen:** two people, the friend driving and the chad riding shotgun. Nobody else.
5. **Intent:** our best shot at a share this week, in the series and look he built up, with sound good enough that nobody scrolls because it sounds cheap.
6. **References:** the @unemployed_corp and @retirdclub look (FMV people, motivated light), and the car-at-night cutscene staple: dash two-shot, singles from the dash, streetlights sweeping through.

## Script

| Who | Line | Shot |
|---|---|---|
| Hook (frame 0) | "pov: unc shows you / his Spotify Wrapped" | |
| Friend | "Let me see your Wrapped." | dash two-shot, a streetlight sweeping through |
| Chad | "Go ahead." (holds his phone out) | close on the chad, phone glow on his shades |
| Card | "YOU LISTENED TO MUSIC FOR / 14 / MINUTES" | full-frame phone card |
| Friend | "Fourteen minutes?" | close on the friend |
| Chad | "I'm more of a visual learner." | close on the chad |
| Card | "YOUR TOP ARTIST / ORIGINAL AUDIO" | full-frame phone card |
| Friend | "Who's Original Audio?" | close on the friend |
| Chad | "Underground." | close on the chad |
| Friend | "Where'd you even hear him?" | close on the friend |
| Chad | "Saw him on a reel." (orange) | slow push on the chad, the brightest streetlight sweep of the video |
| (end) | the friend stares at the road | dash two-shot, 1 s |

## Shot sheet

Look: a dark cabin. Blue-white dash and phone light from below, warm sodium streetlights sweeping front to back every 1.4 s, city lights out of focus behind both of them. Four colours: night navy, sodium orange, phone white and the chad's black. The orange caption is kept for the punchline.

Big moment: "Saw him on a reel." It gets a push-in, a streetlight timed to cross his face on the line, and the music dropping out under it.

| Shot | Eye | Light | Lens and move | Beat |
|---|---|---|---|---|
| Dash two-shot (frame 0) | the hook, then both faces | dash glow, a streetlight sweep | 16 mm, still | breath |
| Chad close | the shades with the phone in them | phone glow from below | 32 mm, f/2.2, still | hit |
| Card | the number | the screen itself | full frame | hit |
| Friend close | his face | dash glow, a sweep | 32 mm, f/2.2 | breath |
| Chad close (punchline) | his face | the strongest sweep | 32 mm, a 6% push | big moment |

## Sound plan

- **Voices:**
  - the friend: `friend_v1`, a bright tenor (149 Hz)
  - the chad: `chad_v2`, low and relaxed (about 110 Hz)
  - Both are full band; each line has to pass `qa_lines`.
- **Music:** the calisthenics bed, 12 dB or more under the dialogue, dropping out under the punchline.
- **Effects:**
  - a low road rumble bed (not a tonal hum)
  - a soft whoosh on each streetlight pass on the cuts
  - a phone tap when he hands it over
  - a card swipe on each card
- **Master:** -14 LUFS, -1 dBTP.

## Look-dev rounds

1. **First stills:**
   - the seated men were too tall for the cabin (heads in the roof)
   - the cameras looked up into an orange headliner
   - the dash two-shot was so close that the driver's arm filled the foreground
   - the whole picture was one sodium orange
2. **Round two:**
   - Seats lowered to a real hip height (0.37 m) and the roof raised to 1.4 m.
   - The two-shot moved to a hood mount outside the windscreen; the singles moved to eye level from in front of the other seat.
   - Result: the singles read as a game cutscene, with a sodium light on the face and city bokeh behind.
3. **Round three:**
   - A glossy black hood and fenders under the two-shot.
   - A cool city fill through the side windows and a stronger blue dash glow, for teal against orange.
   - The windscreen hidden in the outside shot (it was reflecting the dash light as a pale band).
   - The two-shot tilted up, so frame one carries the city and the hook.
   - The chad lowers his phone for the tail shot.

## Questions, part B

7. **What's still off:**
   - The hood reads as matte at the bottom of frame one.
   - The chad's strand hair is heavier on one side.
   - The phone in his hand is small in the singles; the cards carry it.

   I chose all three: none is worth another render tonight.
8. **Predictable next note:** "make it longer" or "add one more card". The script could take a third card (top genre), but 16 s keeps the loop tight. I'd add one if the first day's watch time is near 100%.
9. **Earlier notes still followed:**
   - crisp sound (designed voices, all lines through `qa_lines`)
   - the music from his reel, with no dings
   - not educational
   - a new set
   - regular Reel
   - no em dashes
   - no merch end card
10. **Same as yesterday's?** No. The last post is Career Day (classroom). This is a car at night with a new cast pairing.
11. **Slot:** see Slot.

## Final checks (Dec 2, 03:20 ET)

- `qa_lines`: every take PASS (words, no repeats, full top end).
- First `qa_final` run: 15.8 s, -14.1 LUFS, -1.5 dBTP, no steady tones. Its one miss was Whisper writing "your" as "you're".
- `qa_mix`: the gap was 11.8 dB with the road bed under the voices. Music came down to 0.085, which gave 12.5 dB.
- At full size, the push-in put the punchline caption over the chad's mouth. On that line it moved down onto his shirt (`cap_bottom` 1540), so his mouth reads on "Saw him on a reel."
- Re-encoded from the frames on disk, then `qa_final` PASS. Whisper heard "real" for "reel" (the same sound; the pass before heard "reel").
- File: `videos/2026-12-2_Wrapped.mp4`.

## Caption

"Send this to the friend whose top artist is Original audio. #spotifywrapped #wrapped #unc"

## Slot

Wed Dec 2, 12:30 ET. Wrapped is expected that morning (not announced); the line is "Let me see your Wrapped", so it holds even if the drop is a day late.
