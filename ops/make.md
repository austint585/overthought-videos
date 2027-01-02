# Daily make run: One Brain Cell

Rebuilt Dec 23 2026. Austin, Dec 22: "re build everything from scratch", "goal: go viral", "what you're doing rn isn't working". Dec 23: "start posting". Why this series exists and the numbers behind it: `research_notes/2026-12-22_Rebuild/0_READ_FIRST.md`. The old rules are in `ops/archive_*_2026-12-22.md` for reference only; the chad "saw it on a reel" format is retired.

You never post. `ops/post_hourly.sh` (Windows Task Scheduler, :40 past the hour) posts what is `ready` in `ops/queue.json`. No em dashes.

## The series
You and your best friend share one glowing, overworked brain cell. Glass heads, so you can see who has it. It is the light: the one who has it lights up, the other goes dark with a fly in there. You is orange and tall, the friend is teal, striped and wide. Same narrator, look and captions every time.

## Each run
1. **Lock.** `pipeline/out/MAKING`: if its first line says `chat` and it is under 8 hours old, stop. If it says `make run`, check `list_task_runs`; when no other run is running it is stale. Write `make run <time>`, delete it at the end.
2. **Numbers first.** Read the newest `reports/daily/*.md`. For every episode at least 48 hours old, note shares per 100 plays and average watch seconds in the scoreboard below. Lean toward what the best episode did.
3. **How many.** Fill today's and tomorrow's empty 12:30 and 20:30 ET slots, two episodes a run at most. None ready is better than a weak one.
4. **Pick a situation** (list below, or something everyone is living this week). It must pass all four:
   - The viewer has done this with one specific friend.
   - It is already happening in the first second, readable with the sound off.
   - The brain cell changes something: it moves, panics, quits, sleeps, is wrong, is missing.
   - You can name who gets sent it.
   Dating and crushes share best on this account. The audience is mostly 13 to 24, so keep it clean. Never reuse the last two episodes' situation or opening frame.
5. **Script** in `pipeline/braincell_scripts.py`: 10 to 12 short lines, 25 to 35 s, "you" in nearly every line, one new picture a line, fake-serious. No facts needed; invented numbers must read as jokes. The last line hands the video to the friend or loops into the first line.
6. **Voice:** `python braincell_voice.py <ep> a` (one take, a few cents). Every word must match; retake if not.
7. **Pictures** in `pipeline/braincell_eps.py`: one function per line. Reuse `duo`, `crush`, `exhibit`, `office`, `xmas`, `shop`, `phone_msg`, `bubble`, `pal`, `cell`. New place, new opening. `python braincell.py <ep> at` makes a contact sheet; look at it and fix what is covered, cut off or unclear.
8. **Render** `bash braincell_check.sh <ep>` in the background (about 5 minutes; it renders and runs every check in step 9). One render at a time.
9. **Check before it can post:** `python qa_audio.py <mp4>` says no steady tones; about -14 LUFS; Whisper on the final wav matches the script; look at a frame sheet of the finished MP4. Captions off the faces, nothing important under y=1540.
10. **Ship:** copy to `videos/YYYY-M-D_Name.mp4`, commit, push, check the raw URL answers 200, then add the queue item (`"status": "ready"`, `"qa": "passed"`, `"watched": "passed"`, `"trial": null`, the approval text as before). Caption: one plain sentence, one question worth answering, three hashtags.

## Stop rule
Judge each episode at 7 days, the series on the median of its first 10. If the median is under 0.5 shares per 100 plays and none has passed 10K plays, stop making it, say so plainly in the final message, and go back to the runner-up formats in `research_notes/2026-12-22_Rebuild/1_outliers.md`. Do not polish a dead format.

## Scoreboard
| # | Episode | Posted (ET) | Plays | Shares per 100 | Avg watch (s) | Length (s) |
|---|---|---|---|---|---|---|
| 1 | The custody schedule | Dec 23 11:20 | 31,027 (25 h) | 6.9 (25 h) | 20.0 (25 h) | 28.9 |
| 2 | The investigation ("haha") | Dec 23 20:40 | 1,612 (15 h) | 0.7 (15 h) | 14.0 (15 h) | 35.2 |
| 3 | No gifts this year | Dec 24 12:30 slot | | | | 27.5 |
| 4 | On my way | Dec 24 20:30 slot | | | | 30.1 |
| 5 | Two Christmas dinners | Dec 25 12:30 slot | | | | 32.1 |
| 6 | What day is it | held, Dec 27 20:30 slot | | | | 30.6 |
| 7 | Dating someone | held, Dec 28 12:30 slot | | | | 31.0 |
| 8 | No receipt | held, Dec 28 20:30 slot | | | | 34.4 |
| 9 | No plans (New Year's Eve) | held, Dec 31 12:30 slot | | | | 34.9 |

**Still blocked Jan 2 (10:10 am ET): same expired token, vidIQ still has no Instagram account, no new numbers. Made nothing: four episodes are already waiting, and another dated one (Jan 3, school starts) would likely miss its day like episode 9. Sent Austin episodes 7 and 8 again for his OK.**

**Still blocked Jan 1 (11:15 pm ET): same expired token, vidIQ still has no Instagram account, no new numbers. Made nothing. Episode 9 (New Year's Eve) missed its day: do not post it. Episode 6's caption says "until January", so it needs a new caption or a skip. Episodes 7 and 8 can still go out once Austin OKs them and posting works; 7 is not seasonal, 8 is best in early January.**

**Still blocked Dec 30 (12:05 pm ET): same expired token, vidIQ still has no Instagram account. No new numbers since Dec 24. Episode 9 is held with 6, 7 and 8; it only makes sense on Dec 31. Four are waiting, so do not make more until posting works, except something timely.**

**Still blocked Dec 27 (12:03 pm ET, checked again): same expired token, vidIQ not connected, Fish paid credit out. No new numbers. Episode 8 is held with 6 and 7.**

**Blocked, Dec 26:** no numbers could be read. The Instagram token expired Dec 25 at 6:02 pm ET (every post and insight call answers 401) and vidIQ has no Instagram account connected. Austin has to make a new token (`~/.overthought/ig_token.txt`) or reconnect vidIQ. Episodes 6 and 7 are `held` until he OKs them. Fish API credit is also out: `FISH_MODEL=s3-pro-free python braincell_voice.py <ep> a` gives the same model and narrator for free, but the free tier is for non-commercial use, so say so when asking for his OK. Actual post times: 3, 4 and 5 all went up Dec 25 (10:40, 11:40 am, 12:40 pm).

Early read, Dec 24 (not 48 h yet, so replace the numbers in brackets): episode 1 is well ahead of episode 2. Episode 1 is a list of quick moments ("who has it when") that hands the video over in the last line; episode 2 is one long story. Episode 5 copies episode 1's shape on purpose and episode 4 is one story, so compare those two. Live numbers: `ig.get("<media_id>/insights", metric="views,shares,ig_reels_avg_watch_time")` in `ops/ig.py`.

If a video push fails with an RPC error, push again with `git -c http.postBuffer=157286400 push`.

## Situations not used yet
- New Year's Eve and Jan 1, 9 a.m.: resolutions the cell made while you slept (post Dec 31 and Jan 1)
- Your ex texts "happy new year" at 12:01
- Splitting the bill
- The group chat: nine people, one cell
- Airport: who has the passports
- You both say "I'm not drunk", kept clean: "I'm not tired"
- Studying together
- Assembling furniture without the instructions
- Added Dec 26 for Dec 27 to Jan 3:
- Spending your Christmas gift card together: the cell can't decide (Dec 27 to 30)
- Staying up for midnight: who falls asleep at 11:58 (Dec 31 evening)
- Day one of the resolution: the gym, and only one of you has the cell (Jan 2)
- Sunday night before school or work starts again: the cell already left (Jan 3)
- Added Jan 2 for Jan 3 to Jan 9:
- First day back at school: who remembers the locker combination, who remembers which class is first (Jan 4 or 5)
- Writing the wrong year on everything: the cell still thinks it's last year (Jan 4 to 9)
- First week of a new semester: picking seats on day one, and one of you saved the other a seat (Jan 5 to 9)
- Taking the Christmas lights down together: one of you holds the ladder, the other has the cell (Jan 6, twelfth night)
- "No sugar January" pact: who caves first, and the cell was on the cookie's side (Jan 5 to 9)
- The 6 a.m. snow day rumor: the cell refreshes the school website for both of you (any January weekday with snow)
- First Friday after the break: both of you are broke from the holidays, one cell plans a free night out (Jan 8)

## Final message
Two or three lines: what was queued and when, what the numbers say, anything that failed.
