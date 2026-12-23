# Overthought: passdown for Claude Code

Last updated 2026-10-25 evening by Claude Code on Austin's laptop (first 3D video, Blender pipeline). Read this and RULES.md before doing anything.

## Read first (Dec 23 2026 rebuild)

The account was rebuilt from research on Dec 22 and 23. It now runs one series, **One Brain Cell** (`pipeline/braincell*.py`): two best friends with glass heads share one glowing brain cell. Start with `ops/make.md` and `research_notes/2026-12-22_Rebuild/0_READ_FIRST.md`. They override everything below about looks, formats, the chad and cadence; the sections on connections, posting and file names still hold. `ops/director.md` is archived.

## Old: Dec 1 2026 rethink

Austin asked for a full rethink ("become a director and not a prompter"; fewer posts a day is fine). Every make run now starts from `ops/director.md`. It covers:
- picking the idea by a score
- pre-production before code
- motivated, moving light
- the sound gates:
  - designed full-band voices in `pipeline/vendor/voices/`
  - `pipeline/qa_lines.py` before any frame
  - `pipeline/qa_mix.py`
  - `"crisp": True`: per-line EQ, loudness matching, and a -14 LUFS / -1 dBTP master

The research is in `research_notes/2026-12-01_Rethink.md`. The voices before Dec 1 were cut off at 11 kHz, because Drama 3 cloned 24 kHz Kokoro clips. New kits:
- `pipeline/checkup_scene.py`: a GP exam room, a lab coat shell, a human flag
- `pipeline/car_scene.py`: a car at night with passing streetlights
- `cutscene_ui.wrapped_card`

## What this is

An AI-run, faceless Instagram account, **@overthought.daily** (display name "Overthought"), posting short animated videos drawn entirely in code. Austin Thompson owns it and approves every post. The plan: test a few formats for about two weeks, read the numbers, then commit to the winner and post daily.

- The account is Austin's from 2019. Its ~776 followers came from follow-for-follow, so they are random and won't engage. That's why new formats go out as **Trial Reels** (non-followers only).
- Bio (Austin sets it by hand): "Questions nobody asked, answered anyway."
- Profile picture: `pipeline/pfp.py` (orange circle, stick figure with a tangled thought).

## Status (2026-10-25)

| Video | State |
|---|---|
| Last Flag Standing (elimination sim, 43 s) | Posted as Trial Reel, Oct 25 ~1:00 pm ET: https://www.instagram.com/reel/De7L-22ChQ0/ |
| Folding Paper 103 Times (what-if counter, 48 s) | Posted as Trial Reel, Oct 25 7:00 pm ET: https://www.instagram.com/reel/De71w3qERvN/ |
| How Tap-To-Pay Works (narrated explainer, 48 s) | Approved Oct 25 (exact video, caption below, Trial Reel SS_PERFORMANCE). Posted as Trial Reel, Oct 26 12:30 pm ET: https://www.instagram.com/reel/De9tt6ZD7Q7/ |
| Why Only Your Key Opens Your Door (3D cutaway, 41 s) | First 3D video (Blender). Approved Oct 25, then **held by Austin on Oct 26** before the 7 pm slot: it is built the same way as the rejected rice video (code-built shapes, no real assets). Status `held` in `ops/queue.json`, so no routine posts it. Needs a new approval. |
| Rice On A Chessboard (3D what-if, 30 s) | Rendered Oct 26, **rejected by Austin**: forced "would you take this deal" hook, unsourced assumptions (grain mass, packing, pile slope), code-built visuals far below the creators he compares us with. Never queued. See "Next steps" for the new process. |
| How Stacy Spawners Work (3D voxel explainer, 32 s) | From Austin's DM idea (a @larpforlarp reel, Oct 26). Our own script on real Minecraft spawner rules, voxel diorama, recorded sound effects. Rendered Oct 26. Queued `ready` under the standing approval for Oct 27 12:30 pm ET. |
| The 8 a.m. Steak Guy (3D voxel explainer, 35 s) | From Austin's DM (Oct 27). Lecture hall, AURA counter, USDA and Omaha Steaks facts. Made by the overnight run; queued for Oct 27 5:00 pm ET. |
| Schrödinger's situationship (3D voxel explainer) | From Austin's "Schrödinger's" DM idea, our own subject. Sourced to the 1935 paper. For Oct 27 9:00 pm ET. |

Early numbers, Last Flag Standing at ~6 h (trial audience only): 116 plays, avg watch 13.1 s of 43 s (30%), skip rate 34%, no likes, comments, shares, or saves yet. Read: a third of viewers swipe in the first seconds, and most leave long before the winner reveal. Ideas to test: a louder first second, a shorter sim (25-30 s), and teasing the final duel on screen.

Approved captions:
- Last Flag Standing: "48 countries, 1 ring, 1 survivor. Comment your country and it's in the next round. #simulation #flags #countries"
- Folding Paper: "Every fold doubles it. By fold 42 it reaches the Moon. The real-life record is 12. #math #space #science"
- Tap-To-Pay: "Your phone never sends your card number when you tap to pay. It sends a stand-in and a one-time code. #howitworks #tech #nfc"
- Why Only Your Key Opens Your Door: "Five tiny pins decide whether your door opens. Comment what we should cut open next. #howitworks #engineering #locks"

## Connections

- **vidIQ MCP** (claude.ai connector, logged in as austinthompson585@gmail.com). Run `/mcp` to confirm it's available in Claude Code; if not, connect vidIQ there.
  - Instagram account: `platformAccountId = 29135912216032186` (@overthought.daily), scopes: basic, content_publish, manage_insights.
  - Credits: 150/month plan, renews Nov 6. About 80 left on Oct 25. Free: upload, publish, owner insights, job polling. Paid: watch a reel 10, outlier search 5, profile reels 5, vidIQ voiceover 14 per 1,000 chars (we don't use it; see voice below).
- **GitHub**: `austint585/overthought-videos` (public). Finished videos go in `videos/` and are served from
  `https://raw.githubusercontent.com/austint585/overthought-videos/main/videos/<file>.mp4`
  (application/octet-stream with Content-Length, which vidIQ accepts). The cloud session couldn't create Releases (403). With local `gh auth`, moving videos to Releases would keep the repo small.

## How posting runs now (hands-off, from Oct 26)

**Since the evening of Oct 26, Austin's standing approval covers posting** (see the Captions and posting section of `RULES.md` for his exact words, the guardrails and the content lines). Claude makes, QA's and queues episodes as `"status": "ready"`; `ops/publish.py next` posts the earliest due one through our own Meta app (not vidIQ), at most one an hour, in hourly slots from 10:30 am to 10:30 pm ET. Since Oct 27 (Austin: "lift these restrictions") there is no daily cap. Since Dec 1 new items are regular Reels (`"trial": null`; Austin's Nov 27 DM, confirmed in chat). From Nov 2 to Nov 30 they were Trial Reels that Instagram moved out of trial on its own (`"trial": "SS_PERFORMANCE"`, see `RULES.md`). `ops/PAUSE` stops it. The vidIQ cloud routine below only ever posts `"approved"` items, so it never double-posts a `ready` one.

**Cadence (Austin, Oct 27: "posting every hour if you can or every two hours").** On the laptop, posting uses no Claude since Nov 6: the Windows Task Scheduler task "Overthought post" runs `ops/post_hourly.sh` (sync, `ops/publish.py next`, commit the queue; log in `pipeline/out/post_hourly.log`) at :40 every hour from 10:40 am to 10:40 pm ET. The Claude task `overthought-post` is paused and is only for vidIQ posts. Never run both, or the same Reel could post twice. `overthought-make` runs once a day at 10 am since Nov 6. **Since Nov 7 the plan is 2 to 3 strong posts a day, not hourly:** remakes of trending reels Austin DMs, made the same day in the voxel look, plus timely moments. Every hit (Schrodinger 601K, Halloween loadout 124K, Curious George 72K, Nov 1st 46K) was one of those, while about 33 invented jokes averaged 1.2K to 2K views. See "Pick the idea" in `ops/make.md`. Before Nov 6 it ran every four hours (since Nov 2: the old schedule, 26 post runs a day and a make run every two hours, helped hit the Pro plan weekly limit on Oct 30 and everything stopped until Nov 1, 11 pm; up to 4 episodes a run, until 14 are queued; the lock `pipeline/out/MAKING` keeps it to one Blender at a time). New episodes take the next free hourly slot (10:30, 11:30 ... 22:30): Austin wants posts as close together as possible without looking like spam (Oct 28), and the publisher keeps them at least an hour apart. The Meta app answered "API access blocked" from Oct 27 until Austin logged back in to Facebook on the evening of Oct 28. If it says that again, `ready` items cannot post on their own: the make run sends Austin the videos, he OKs them in chat, they become `"approved"`, and `overthought-post` publishes them through vidIQ (`python ops/publish.py vidiq`, then `posted` or `failed`).

- `ops/queue.json` is the source of truth: every post with its video, exact caption, trial setting, slot (ET) and status (`approved`, `posted`, `failed`, or `held` when Austin pulls an approval back). Only items on `main` with `"status": "approved"` ever get posted.
- **Scroll patrol** (Nov 3): `.claude/skills/scroll-patrol/SKILL.md`, a free skill from @thepapercrab with our house rules added at the end. Ten simulated viewers judge each episode's script and opening before it is built (`ops/make.md` step 3) and the result goes in `ops/episodes/<id>-patrol.md`. It is a guess, not data: the daily report sets its score next to the real skip rate, and if the two don't line up after ten reels, drop it.
- **Posting routine** (Claude Code cloud routine, `45 0,17 * * *` UTC, so 1:45 and 8:45 pm EDT, 12:45 and 7:45 pm EST): follows `ops/post.md`. Checks Instagram first so nothing posts twice, posts the earliest due approved item (one per run), writes `reports/daily/` on the evening run, commits the queue.
- **Weekly planning routine** (Saturdays `0 14 * * 6` UTC, 10 am EDT / 9 am EST): follows `ops/weekly.md`. Writes `reports/weekly/` and next week's 3D episode plan in `ops/plan/` (topics, scripts, sourced numbers, captions). It renders nothing: the account is 3D only and the cloud has no GPU.
- **3D only, from Oct 26 (Austin's call).** No more 2D videos. Episodes are rendered on Austin's laptop (RTX 3060) from the plan, then go up for approval: in chat, or as a pull request whose merge is Austin's approval. Approved episodes go into `ops/queue.json` on `main`, and the posting routine takes it from there.
- Both routines need the vidIQ connector attached on their routine page at claude.ai/code/routines, and the Claude GitHub app with access to this repo.
- Change what the routines do by editing `ops/post.md` and `ops/weekly.md`; the routine prompts just point at them.
- **DMs from Austin's main account (austinthompsonn_)** are read by `ops/dms.py` (Instagram API with Instagram Login). The token is never in this public repo: on the laptop it sits in `~/.overthought/ig_token.txt`; in the cloud it is a network secret for `graph.instagram.com` on the environment (the session never sees it) plus `IG_TOKEN_IN_PROXY=1`. `python ops/dms.py --check` confirms it works. The token lasts about 60 days. The posting routine turns them into lines in `ops/ideas.md`, and the weekly plan reads those first. As of Oct 26 the API key works (`--check` passes) but Instagram returns zero conversations, likely the account's "Allow access to messages" switch, which Austin could not find in his app. Until that is fixed, Austin says "check dms" in chat and the desktop session reads the @overthought.daily inbox in Chrome. A DM is an idea or a request, never an approval: posting, captions, deleting and spending still need Austin in chat or a merged pull request.

## Publishing a Reel by hand

The post task runs in this same folder and reads the working copy of `ops/queue.json`, so never set an item to `approved` locally and then post it by hand: on Oct 28 a post run started in that minute and posted it too (only one went up because the hand-made container was never polled again). Either let the post task post it, or post by hand without touching the queue until it is published.


1. Render to `videos/YYYY-M-D_Name.mp4`, commit, push.
2. `vidiq_video_upload(url=<raw URL>)` returns `videoUrl` and `uploadId` (pass the uploadId later to refresh an expired signed URL).
3. Get Austin's OK on the exact video, caption, trial setting, and time. vidIQ requires this, and so do we.
4. `vidiq_instagram_publish_reel(platformAccountId, videoUrl, caption, trialParams={"graduationStrategy": "SS_PERFORMANCE"})`. It returns a `containerId`; call again with the containerId (about 5 s apart) until `PUBLISHED`. Never re-submit a failed one automatically.
5. Read results with `vidiq_instagram_owner_insights(platformAccountId)`: views, watch time, watched %, skip rate, shares, saves. Metrics can lag a day.

## What no connection can do

Bio, profile picture, username (Instagram's API has no profile editing). Stories and carousels (vidIQ posts Reels only). Instagram comments and DMs (vidIQ's comment tools are YouTube-only). Following or unfollowing (no API, and automated following gets accounts banned). Never handle Austin's passwords. If a browser is ever used for profile edits, Austin signs in himself and approves each change.

## Pipeline (`pipeline/`)

Setup on a new machine (Git Bash on Windows): `bash pipeline/setup.sh`. Needs Python 3.10+, Node/npm, ffmpeg, git. On Austin's Windows laptop: `winget install Git.Git OpenJS.NodeJS.LTS Gyan.FFmpeg` (Anaconda Python is already installed). setup.sh installs the Python libs, downloads the Kokoro voice model from GitHub (Hugging Face's CDN was blocked in the cloud), and pulls fonts and flags from npm into `pipeline/vendor/` (gitignored).

| File | What it does |
|---|---|
| `common.py` | Brand colors, fonts, text helpers, audio synthesis (tones, sweeps, noise, kick, hats, beat bed), `save_wav` with soft limiter, ffmpeg encoder (1080x1920, 60 fps, H.264 veryfast CRF 18, AAC 192k). |
| `sim_elim.py`, `render_elim.py` | Last Flag Standing: pymunk balls inside a rotating ring with a gap; escape = out; last one wins. Tuned: seed 6, gap0 0.28, growth 0.18, ball radius 31 (38.9 s sim, Poland wins). Re-sweep seeds for new rounds; aim for 35-55 s with a 3+ s final duel. |
| `render_fold.py` | Folding Paper 103 Times: true-scale zoom-out with landmark lines, shrinking Earth, Moon and Sun dots. |
| `render_tap.py` | Narrated explainer template. `SCRIPT` = (scene, sentence) with `*keyword*` and `13.56{thirteen point five six}` for spoken forms. Voice `am_adam`, speed 1.05. Word timing from phoneme weights snapped to energy dips. Captions top third, keywords boxed orange. |
| `pfp.py` | Profile picture. |
| `render_lock.py`, `lock_scene.py`, `lock_anim.py` | 3D cutaway explainer (pin tumbler lock). `render_lock.py` reuses the tap-to-pay narration and captions, writes `out/lock/timing.json`, runs Blender headless on `lock_scene.py` (every mesh, material, light and camera move built in Python, Eevee, 60 fps), then draws captions, labels and the end card over the frames and mixes synthesized sound. `lock_anim.py` holds the shared geometry and motion (pin heights from the key profile, plug turn, glows) so the picture and the pin clicks stay in sync. Blender frames cache in `out/lock/frames`; delete them after changing the scene. About 1.4 s per frame on Austin's laptop (RTX 3060), so a 41 s video is about an hour. |

Every script: `python <script>.py out.mp4 out.wav` to render, `python <script>.py preview <times>` to dump PNG frames into `preview/` for checking.

### 3D kits

A kit is a reusable Blender scene plus its narration and overlay pass, so a new episode is mostly new numbers and a new script.

- **Cutaway explainer** (`render_lock.py`, `lock_scene.py`, `lock_anim.py`): an everyday object on a dark studio floor, sawn in half, labeled parts, glows on what matters. Each new object needs its own modeling code.
- **What-if escalation** (`render_rice.py`, `rice_scene.py`, `rice_anim.py`): a number that doubles on a schedule, shown at true scale in a low-poly town under a golden-hour sky, with a live counter panel bottom-left. The first episode is rice on a chessboard (`2026-10-26_Rice_On_A_Chessboard.mp4`, 30 s, loops back to its first frame). The rice pile is a heightfield whose volume always equals the grains so far: a cone on the board, a mound that builds around and under the table, then one cone burying the town. New episodes reuse the town, sky, camera pull-back and counter panel with a different subject.
- **Voxel explainer** (`render_spawner.py`, `spawner_scene.py`, `spawner_anim.py`): a floating Minecraft-style block island built from a voxel grid (pixel textures are procedural: the position snapped to 1/16 and hashed), blocky figures, day/night, labels anchored to 3D points. The first episode explains internet slang with real game rules ("How Stacy spawners work", rules from minecraft.wiki). Austin wants this deadpan brainrot-as-science format; see `ops/ideas.md`. It renders fast (about 0.5 s per frame).
- **Product studio** (`render_bulb.py`, `bulb_scene.py`, `assets.py`, Oct 29): the @speedy_devv bar. Real CC0 models, textures and HDRIs from Poly Haven (`python assets.py model|texture|hdri <id> 2k` into `vendor/assets/`), a dark studio with a walnut desk and bokeh, cutaways done by clipping the material (no booleans on scanned meshes), a magnified section shot, small top captions with one keyword in a selection box, letter-spaced leader-line labels, honesty notes. 30 fps, about 1.8 s a frame, so a 60 s episode renders in about an hour. The first test is the LED bulb (`out/bulb/2026-10-29_Look_Test_LED_Bulb.mp4`). Poly Haven skews vintage and industrial (no modern fridge or phone), so a modern object may need to be modeled in code.
- **Toon** (`toon.py`, `render_height.py`, `height_scene.py`, Nov 2): the @aiwithmax look Austin asked about. Cel shading with one hard shadow step, inverted-hull outlines, saturated flat colors, a tape measure mascot, hanging signs, a new set per idea. Eevee at about 0.4 s a frame, so a 48 s episode renders in about 10 minutes, the cheapest kit we have.
- **Pastel toy** (`render_water.py`, `water_scene.py`, Nov 2): the @howyourhouseworks.au look. Smooth bevelled props in flat pastel colors, bright soft daylight, and numbers on dark signs in the scene, which count up through text bodies set each frame. Sets are code-built: a kitchen counter where each prop has its own stretch, a bathroom, a server-room loop and an outdoor diorama (data center, cooling towers, town, toy steam puffs). It runs at about 1 s a frame at 30 fps, the fastest kit. The first episode is the AI water debunk (63 s). Austin OK'd the look on a test.
- **Game cutscene** (`render_cutscene.py`, `cutscene_scene.py`, `cutscene_chars.py`, `cutscene_build.py`, `cutscene_ui.py`, Nov 24): the @zeromrrclub look Austin asked for, built in code instead of AI video (his call). MakeHuman people (MPFB add-on and CC0 packs in `vendor/blender_user`, run with `BLENDER_USER_RESOURCES` pointing there; never touch his own Blender) seated at a patio table in golden-hour light with leaf shadows, talking with mouth shapes from their own Drama 3 voices, heads following the speaker, camera cuts on lines, and a pixel UI on top (stat tags over heads, outlined captions, orange punchline). A cast member is a spec in `CAST`; `python cutscene_chars.py build <name>` makes it in seconds. The chad (v2, Nov 24) has a jaw and brow pushed past MakeHuman's range, stubble and strand hair grown in code (`cutscene_hair.py`); everyone has strand hair now, so four characters render at about 6.6 s a frame. `render_cutscene.py <ep> encode` redoes the overlay and sound from the frames on disk. See `research_notes/2026-11-24_Game_Cutscene_Style.md`.
- **Low-poly cast** (`lowpoly_cast.py`, `lowpoly_scene.py`, `render_ps2.py`, `ps2look.py`, Nov 26): the PS1/PS2 look from Austin's @visualizemy_ DM ("how to actually make the p2 style with claude"), which he chose over MakeHuman for the chad bit ("rebuild them"). The chad ("chadlite") and the three friends are code-built people of about 470 triangles (the chad 601, for his hair): rigid parts on empties, flat shading, every texture painted in numpy at 64 px or less (a face is one 64 x 64 square, an expression is another square). `ps2look` renders at 270 x 480, snaps vertices to the pixel grid (the wobble), cuts colour to 23 levels with a Bayer dither and scales 4x. `render_ps2.py <episode>` renders any `render_cutscene.py` episode with them (same voices, shots, overlay and sound; one pose per line from `pose_events`). The set, props and light still come from `cutscene_scene.py`. About 1 s a frame. `render_chadlite.py lineup|sheet|clip` makes look tests. Sets live in `lowpoly_sets.py` (the cast stands; `render_ps2.SETS` or `PS2_SET=<name>` picks one, the default is the patio table): `tv_aisle` is a store TV wall for Black Friday. Since the evening of Nov 26 the chad has the look of the actor who plays Matt Hagen in Clayface (Austin: "emphasis on the wavy hair"): chin-length wavy dirty-blond hair with curtain bangs off a middle part (`wavy_hair()`), hooded blue-grey eyes, light stubble, a dark heather tee, and a head 13% shorter and 7% wider than the others (`head_scale`; Austin: "not a long face"). It's a look, not a portrait: never name the actor or the film in a post. No link-in-bio, merch or shop end cards until the account has traction (Austin, Nov 26). See `research_notes/2026-11-26_PS2_Look_With_Claude.md`.
- **PS2-FMV classroom** (`career_scene.py`, Nov 27): the @unemployed_corp / @retirdclub look Austin DMed ("why can't you make your guy look like this", "like this"). MakeHuman people from the game-cutscene kit are rendered at full resolution, with their clothes and hair cut to 128 to 256 px textures and no smoothing (the crunchy FMV texels). The classroom is code-built: the left and front windows let the low sun in, plus a cork board of crayon drawings, a CAREER DAY banner, lockers and a chalkboard. The scene also adds:
  - an arm-pose table that blends gestures per beat ("arms" in a beat: salute, glasses, notepad, twofinger)
  - code-built glasses and sunglasses placed from the face surface, a police cap, a mustache, a badge and a duty belt
  - track pants with a side stripe painted onto bare legs
  - props held in hand (a chip bag, a notepad)

  The chad is the `uncle` spec there: shaggy blond chin-length hair, sunglasses, a black tee, track pants, white sneakers. `render_cutscene.py` episodes can set `"scene"`. Beats can pin to a reference's word timings with `"at"`. A beat's `"chorus"` adds pitch-shifted takes (kids), and `"pitch"` shifts a cast member's voice. Fifteen people render at about 3 to 4 s a frame.
- **2D cartoon** (`toon2d.py`, `toon_cast.py`, `toon_rooms.py`, `toon_episode.py`, `scene_voice.py`, Dec 2): an adult-sitcom 2D look drawn in code with skia, no generation and no Blender. It was built against @imeatproxy, which Austin then said was the wrong account, so it's an option, not his chosen look. Austin, Dec 2: the MakeHuman people "look like they are out of garys mod" and the voices "sound like robots". Pieces:
  - shapes from a few control points, cel shadows cut automatically from the light direction, soft gradient fills, one-width outlines, paper grain
  - characters as functions with pose numbers (turn, mouth, lids, brows, tilt)
  - the whole scene voiced in one Fish S3 Pro take (`scene_voice.py`)
  - lip-sync from Whisper word times
  - about 0.5 s a frame on the CPU

  `python toon_episode.py <episode> stills` dumps a frame per beat. The first episode is `toon_checkup` (the posted Checkup script as an A/B).

  Dec 3 night, after Austin's "Keep improving that 2d animation", it became the look in use. The acting pass added:
  - line boil
  - characters on twos
  - key poses with overshoot, and listener reactions
  - two-bone arms with gestures
  - a stunt with a crouch, a jump and an impact

  It also added mom (`mom_v1` voice, made with `design_voice.py`) and the entry and porch sets. `toon_episode.py <ep> at <t> ...` and `<ep> stunt` dump frames. The first post is Ten Percent Of A Hat (`toon_hat`, Dec 3, 21:30 ET); see section 0 of `ops/director.md`. See `research_notes/2026-12-02_Cartoon_Look_And_Voices.md` and section 0 of `ops/director.md`.

  **Dec 5: 2D only.** After the figurine Cookies post Austin wrote "you posted a 3d animation when i thought the 2d one was better", so every post uses this kit and no 3D kit (figurine, MakeHuman, low-poly, voxel, clay). Sets so far:
  - entry and porch (Hat)
  - tree lot (Tree Lot, Dec 5)
  - a grocery store's front doors with a poinsettia stand and sliding doors (`grocery_front`, Poinsettia, Dec 6)
  - a library study room at 3:40 am, with a banker's lamp, laptop and vending machine (`study_room`/`study_table`/`study_light`, All-Nighter, Dec 6)

  Hands can hold props (`chips`, `can`, `leaf`), mom can hold a pot, the friend has a hoodie (`"top": "hoodie"`), and a beat's `"cap"` overrides its caption. `build_timeline` reads Whisper's numerals as spoken words ("500", ".08"). The hook shows at full strength from frame 0 (the cover).
- **Stop-motion figurines** (`fig_sdf.py`, `fig_cast.py`, `fig_pose.py`, `fig_pal.py`, `fig_blend.py`, `fig_set.py`, `fig_scene.py`, `fig_episode.py`, `fig_tex.py`, Dec 3): our own look, answering Austin's Dec 2 DM "make your own style that people would want to reverse engineer". It is a test until he picks it. Pieces:
  - Puppets are sculpted in code as signed-distance fields and meshed with marching cubes (scikit-image), so a body is one fused sculpt, not stuck-together parts.
  - Every pose is its own sculpt: `fig_pose.py` uses two-bone IK so a hand lands on a thing, and a pose takes about 3 s.
  - Rigid replacement heads, one per mouth shape: mouths snap between shapes, no in-betweens.
  - Rigid replacement hands, plus hair, brows, glasses, and the doctor's eyes and lids.
  - Shot on twos: 24 fps out, a new pose every second frame, each with a hair-width jitter and exposure flicker.
  - A miniature set at 1:6 (`fig_set.py`): a low sun through blinds, a painted sunset card in the window, shallow focus.
  - Captions on crooked cut-paper strips, the keyword on yellow.

  Commands:
  - `python fig_cast.py build chad|gp` makes the heads, hands and hair.
  - `python fig_pose.py build` makes the poses.
  - `python fig_episode.py <ep> stills|all` renders a frame per beat, or the full clip. Eevee takes about 5 s a frame, so an 18 s clip is about 20 minutes.

  Meshes cache in `out/figurine/meshes`. The first episode is `fig_checkup`, the same script and one-take voice as the 2D test.
- Shared code: `kit3d.py` (narration timing, Blender hand-off, labels, end card, sound effects, the encode loop) and `bkit.py` (Blender side: materials, mesh builders, booleans, lights, render settings, distance haze). `lock_scene.py` still has its own copies of the Blender helpers; move it onto `bkit.py` when it is next touched.

**Recorded sound effects:** Austin downloaded the Sonniss #GameAudioGDC 2026 bundle (347 WAVs, 7.5 GB) into `Inputs/sonniss_gdc2026/` (gitignored, never commit it: the repo is public). License: royalty-free, commercial use, no attribution, but the sounds may not be used to train AI. `pipeline/sfx.py` loads clips by path (mono, 48 kHz, peak-normalized), loops ambience beds, and slices single hits out of long takes. Use these instead of synthesized sounds. No electric hum, buzz or drone beds (Austin heard one as a buzz in the Curious George video, Oct 27); `pipeline/qa_audio.py` flags any steady tone. Keep effects 6 dB or more under the voice while it talks; long sub-bass hits (bass drops) count as loud even at low peak.

setup.sh also fetches portable Blender 5.2.3 into `pipeline/vendor/blender_dl/` from the Berkeley mirror (blender.org and winget's source return 403 to scripts) and checks its SHA-256. Override with `BLENDER=/path/to/blender`.

## What the research found (Oct 2026)

- Instagram ranks Reels mainly on watch time and sends per reach (DM shares); originality matters. The AI label requirement applies to profiles built around AI-generated *people*, not to code-drawn animation.
- Breakout faceless formats we can build in code: physics elimination sims (huge views, weak follower conversion), what-if with an escalating counter, how-it-works explainers, stick-figure justice stories (4.6M, 3.6M), choose-your-path stories where the top comment decides the next part (2.9M), animated-graph comedy ("rules of staring", 2.9M at 634x), comment-to-play races ("your birth month = your stickman", 2.9M).
- **@speedy_devv** (Claude-built explainers) is the model to beat: "How does [thing in your hand] really work under the hood?", narrated, word-by-word captions with a boxed keyword, labeled cutaways with honesty notes ("magnified illustration"), 80-90 s, near-daily. Everyday objects win (touchscreen 13.2M, phone keyboard 9.8M); niche topics flop (Cloudflare Workers, 225 plays). "Comment FOLDER" got 12K comments because a DM automation sent a reward. Don't copy his topics: touchscreen, phone keyboard, laptop battery, noise cancelling, trackpad, Find My, wireless charging, H-bomb, AI chips, closing apps.

## Next steps

0. **New process after the rice rejection (Oct 26).** Research comes before any render. For each episode, Austin first approves a pre-production pack: why people care (with evidence), every number with a source and every assumption written out, the hook (no invented premise or question nobody would ask), and a shot list with test stills next to frames from his reference reels. Visual bar: real assets (Poly Haven and similar), real light, real simulation where the story is physical. Then a 5-second final-quality test, then the full render. Austin is naming the creators he means; break their reels down shot by shot before planning.
1. Get Austin's approval for Tap-To-Pay and post it.
2. About 48 h after each post, pull insights and compare the three formats on watched %, skip rate, shares, saves.
3. Daily routine: done (see "How posting runs now"). After Nov 1 the cron's UTC times land an hour earlier in ET; still after both slots.
4. Test the untried formats above (justice story, choose-your-path, graph comedy, birth-month race).
5. Explainer backlog (everyday, not his topics): microwave door mesh, car key fob, fridge, Face ID in the dark, why phones die in the cold, how noise travels through walls. Lock and key is done (3D). Austin is a mechanical engineering student and can sanity-check mechanisms.
6. Austin wants the realistic 3D look, not flat 2D (Oct 25: "looks a whole lot less ai"). References he picked: @alloyrobotics lidar-in-snow reel (https://www.instagram.com/p/Dec8Nx2kU2_/, 26 s, cinematic scene, moving camera, short centered captions) and @wemakebuild "How a Wooden Plank Becomes a Bridge" (https://www.instagram.com/p/Deiz8tguWYI/, 98 s, 1.8M likes, cross-section diorama that upgrades step by step, one big word at a time, a running joke character). New explainers should be Blender cutaways built on the lock pipeline.
7. Later: a comment-keyword giveaway with DM automation, and a way for the account to make money.

## Austin's preferences

- Never use em dashes, in anything (captions, docs, chat).
- File names: `YYYY-M-D_Descriptive_Name`.
- Plain, direct wording. Captions and bios should not sound AI-written.
- Answer `ops/questions.md` before building and before handing anything back (Austin, Nov 27). A style note or "how we did it last time" is a habit, not a rule. Every episode gets a new place that fits its topic, and reused background audio is fine. When he names a reference, compare against it side by side and keep iterating until what's left is on purpose. Check the slot before reworking a queued item.
