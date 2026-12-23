# The rebuild, Dec 22 2026

Austin: "straight up re build everything from scratch, do your own research, goal: go viral, don't ask me any questions for any permissions", then "what you're doing rn isn't working".

## What the research says
- Our last 11 "saw it on a reel" posts: about 17,400 plays, 2 shares. Retired (`4_audit.md`).
- The October hits paired something everyone knows with an awkward truth you send to one friend: 5 to 9.4% shares per play (`4_audit.md`). Four of five came from one 20-hour window, so timing is not ruled out.
- On TikTok, videos about "you and your best friend" get a median 5.6 shares per 100 views, fake-serious ones 9.7 (hits only, sorted by hand; `1_outliers.md`).
- No Reel of ours averaging under 13.5 s of watch time passed 4,000 plays (`4_audit.md`). Aim for 16+ s in 25 to 40 s (`3_reach.md`).
- Accounts that grow: the viewer is the subject, the problem is on screen in second one, one fixed cast and look (`2_accounts.md`).

## The concept: One Brain Cell
You and your best friend share one glowing, overworked brain cell. Their heads are glass, so you can see who has it. The cell is the light: whoever has it lights up, the other goes dark.
- Episode shape: fake-serious narrator, "you" in nearly every line, one picture per line, 25 to 35 s, last line hands the video to the friend, last frame is frame one.
- The audience is mostly 13 to 24 (`4_audit.md`): keep it clean.
- Judge at 7 days on shares per 100 plays and average watch seconds, median of about 10 episodes. Drop it if the median is under 0.5 shares per 100 and none passes 10K.
- Next ideas: who has it when your ex texts back; splitting the bill; New Year's resolutions (Jan 1, 9 a.m.); airport; the group chat gets one cell too.

## Files
`pipeline/braincell.py` (cast, light, captions, render), `braincell_eps.py` (scenes and sound), `braincell_scripts.py` (scripts), `braincell_voice.py` (one-take narration, voice `vendor/voices/narrator_v1.wav`, a designed voice). `python braincell.py ep1 at` makes a contact sheet, `python braincell.py ep1` the video. All drawn and scored in code; the music bed is our own.

## Left to do
See the status block at the end of this file.

## Status, Dec 22 2026, 8:20 pm MT (usage limit hit)
- Done: episode 1 (28.9 s, -14.2 LUFS, no steady tones, every word heard, frame sheet looked at), queued for Dec 23 12:30 ET.
- Held: Airport Gravy, Grandma's Tinsel. Jingle Bells was never finished.
- `ops/make.md` starts with a STOP block, so the daily run makes nothing.
- Next: 1) episode 2 on this kit; 2) rewrite `ops/make.md` and `ops/director.md` around this file and remove the STOP block; 3) log plays, shares and watch seconds for each episode.
