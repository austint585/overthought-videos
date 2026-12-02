# Overthought video rules

Every video follows these. They exist so each new format starts from what already works instead of from scratch.

## Look
- Canvas 1080x1920, 60 fps, H.264 CRF 18, AAC 192k.
- Background near-black (12,13,17) with a soft radial lift behind the subject. One accent: orange (255,106,43). Text off-white (243,239,230), secondary text muted (150,148,142).
- Fonts: Bricolage Grotesque 700/800 for words, JetBrains Mono 500-800 for numbers and labels.
- No stock footage, no AI-generated people. Everything is drawn in code.

## Safe zones (Instagram UI covers these)
- Top 160 px: Reels header. Keep text below y=170.
- Bottom 380 px (y > 1540): caption, username, audio. Nothing important there.
- Right edge x > 960 between y=1100 and y=1700: like/comment/share buttons.

## First second
- Motion on frame 1. No fade-in from black, no title card.
- The premise is readable on frame 1 as on-screen text (a question or a challenge).
- A number on screen that will change (counter, timer, countdown) whenever the format allows.

## Holding attention
- Something escalates on a schedule: a counter, a shrinking field, a doubling.
- A visible payoff that viewers wait for (winner, final number, last fold). Tease it early.
- Series hooks when a format repeats: "Part N", "next round", "comment your country".
- Length: 40-60 s for music-only formats; up to 90 s when narrated.

## Sound
- Every visual event gets a sound (bounce, fold, elimination, reveal). Use the recorded effects in `Inputs/sonniss_gdc2026` through `pipeline/sfx.py` (royalty-free, no attribution); no copyrighted music.
- Loudness around -14 to -20 dB RMS per second after the soft limiter in common.save_wav.

## Narrated formats (when a voice is used)
- Word-by-word captions, top third, with the key word boxed in the accent color.
- Labeled cutaway diagrams with thin leader lines and caps labels.
- Honesty notes in small text where needed ("magnified", "not to scale").

## 3D formats (Blender)
- Real lighting, metal materials, depth of field and camera moves are what make it read as real. Keep the camera moving a little in every shot.
- Dark studio floor and backdrop in the brand near-black. Orange shows up as glows on the part being talked about, red for whatever blocks or fails.
- Labels sit on dark pills so they stay readable over busy geometry.
- Open on the real object in its real place (the door, the phone in a hand) before cutting to the cutaway.

## Facts
- Every number shown is checked against a source before render. Prefer phrasing that stays true at the margin ("almost as tall as you" when 1.64 m vs 1.75 m).

## Captions and posting
- Caption: one or two plain sentences that restate the hook or ask for a comment, then 3 hashtags. No emoji walls, no "you won't believe".
- **Regular Reels since Dec 1 2026** (Austin's Nov 27 DM "switch away from trial reels", confirmed in chat on Dec 1): every new item gets `"trial": null`, so followers see it too. Before that, Trial Reels were the default from Nov 2 (Austin, in chat: "Instagram decides"): every new item gets `"trial": "SS_PERFORMANCE"`, so Instagram shows it to non-followers first and moves it out of trial on its own. The API cannot move a reel out of trial on a schedule; `"MANUAL"` means Austin taps it in the app. `"trial": null` is a regular Reel. Our own Meta app posted its first trial on Nov 2 (`is_shared_to_feed` false on the media).
- **Standing approval (Austin, in chat, Oct 26 2026):** "Go fully hands-off: post through our own Meta app, Trial Reels only, up to 3 a day, under the guardrails you listed." Videos Claude makes and QA's go into `ops/queue.json` as `"status": "ready"` with `"qa": "passed"`, and `ops/publish.py` posts them through the Overthought Meta app. vidIQ still needs Austin's OK on each exact video, so vidIQ is not used for these.
- **Oct 27 2026, Austin in chat:** "please trust me and lift these restrictions": no daily cap, no Trial-only.
- Guardrails (enforced in `ops/publish.py`): one post per run, at least an hour after the last one (his "one every hour"); nothing while `ops/PAUSE` exists; never re-post a failed item; the video must be on GitHub and QA must have passed.
- Content lines (Austin, in chat, Oct 27 2026: "get rid of all these restricting rules", and "foid" is not a slur to him): the review list is gone. Internet slang including "foid", "mog", "Chad" and the like, public and historical figures in satire, innuendo, and riffs on another creator's idea are all fine without review. Claude still doesn't make, because these are about its own conduct or keeping the account up rather than taste: racial, ethnic, religious or homophobic slurs, or jokes whose target is a group of people for their ethnicity, religion or sexuality; explicit sexual content; real private people, or a real person's photos used without rights; another creator's script, footage or art copied wholesale (rewrite in our own words); made-up facts presented as real (invented stats are fine when they read as the joke).
- Austin can stop everything by saying "pause posting" in chat or creating `ops/PAUSE`, and can delete any post.
- File names: YYYY-M-D_Descriptive_Name.

## QA before sending
- Pull frames from the encoded MP4 (start, middle, payoff, end) and look at them.
- Check audio levels per second and that sound starts in the first second.
- Confirm nothing sits in the safe zones above.
