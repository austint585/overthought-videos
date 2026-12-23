# Weekly plan: rebuilt Dec 23 2026

**The account now runs one series, One Brain Cell. Follow `ops/make.md` and `research_notes/2026-12-22_Rebuild/0_READ_FIRST.md`.** On Saturdays: write `reports/weekly/<ET date>.md` with plays, shares per 100 plays and average watch seconds per episode, say plainly whether the stop rule is close, and add up to seven new situations (one line each, tied to that week's dates) to the list in `ops/make.md`. No scripts, no renders, no queue changes. No em dashes. Everything below is the old plan format, kept for reference only.

# Weekly plan (cloud routine, Saturday mornings)

**The look is the 2D cut-out kit only, since Dec 5** (Austin, Dec 5: "you posted a 3d animation when i thought the 2d one was better"). No figurines, no MakeHuman, no low-poly, no Blender. The old Oct 26 "3D only" rule is gone. Your job here is the report and the plan; Austin's laptop renders the episodes (`pipeline/toon_episode.py`) and queues them.

Sync first, because the checkout can start out of date: `git fetch -q origin && git checkout -q -B main origin/main`. Then read `CLAUDE.md`, `RULES.md`, `ops/queue.json`, the newest files in `reports/daily/`, the newest plan in `ops/plan/`, and `ops/ideas.md`. Ideas Austin sent by DM come first when they fit a kit. No em dashes anywhere.

## Steps

1. **Weekly report.** Call `vidiq_instagram_owner_insights` (`platformAccountId` `29135912216032186`, `recentMediaLimit` 12) and write `reports/weekly/<ET date>.md`: per Reel and per format (the queue's `format` field), plays, watched %, skip rate, shares, saves. Then a few plain sentences: what to make more of, what to drop, what to change. Trial Reels go to non-followers, so compare formats with each other, not with follower counts.
2. **Plan next week's 2D episodes** in `ops/plan/<ET date>.md`: up to 7, one per day for the 12:30 pm ET slot. For each one:
   - The 2D kit (`toon2d.py`, `toon_cast.py`, `toon_rooms.py`, `toon_episode.py`): name the new room it needs and any new character (each new character needs a designed voice).
   - The topic and the hook, readable on frame 1.
   - The narration script in the `render_tap.py` format (`*keyword*` marks, `{spoken form}`), 20 to 40 s. Loop the ending back into the opening where the format allows.
   - Every number the episode states as a real fact gets a source link, checked. Not every episode needs facts: bits and remakes don't have to teach anything (Austin, Nov 27 DM: focus on what goes viral).
   - The caption (per `RULES.md`, ending with a tag or share prompt).
   - Use the weekly report: more of what is holding viewers, less of what is losing them. Everyday objects and escalating what-ifs have done best so far.
3. Commit only the report and the plan to `main` as `Claude <noreply@anthropic.com>` and push. Do not touch `ops/queue.json`, do not render, and do not open pull requests.
4. **Final message**, two lines at most: the week's best and worst post, and the plan's episode titles.
