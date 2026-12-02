# Director's brief (Dec 1 2026, Austin: "become a director and not a prompter")

Every make run follows this before `ops/make.md`'s mechanics. The job is one video a day that people send to someone, not a quota. Austin, Dec 1: "if it needs to take your posts per day to a lower number then go ahead". The research behind it is in `research_notes/2026-12-01_Rethink.md`.

## 1. What the numbers say (re-check them every run)

- Every Reel gets the same test audience of about 1,500 plays. Only shares carry one past it.
- Since Nov 6, one Reel broke out: Saw It On A Reel: Turkey, with 29.0K plays, 90% watched, 334 shares and a 21% skip rate. It had:
  - a belief every viewer was hearing at a table that same week
  - our chad deadpanning against it
  - 23 seconds
  - a caption that names the person to send it to
- Everything else since then sat at 1.3K to 1.9K, Career Day included.
- The October hits (601K, 124K, 72K, 46K) were remakes of reels Austin DMed while they were trending, made the same day.

## 2. Pick the idea (score it, don't guess)

Write the candidates in the pack and score each from 0 to 2 on:

1. **This week:** is everyone living it right now (a date, a drop, a season)?
2. **Send target:** can the caption name one person to send it to?
3. **From Austin:** a DM, or a look or series he asked for.
4. **The bit fits:** our chad deadpans, corrects or flexes in one line.
5. **One picture:** a single frame that is the joke with the sound off.
6. **We can build it to the bar tonight:** set, cast and shots inside the night's budget.

Make the top score. A DM remake Austin is waiting on is made the same day it's found, even if a timely idea also gets made. Read the DM thread back to the last logged message first (`ops/make.md`).

## 3. Pre-production (in `ops/episodes/<id>.md`, before any code)

- **Place.** Where the moment really happens. A new set every episode.
- **Script.** 15 to 25 s, two to four words per caption line, a beat every 1.5 to 2.5 s, the punchline last. Our words.
- **Shot sheet.** One row per line:
  - where the eye goes
  - the motivated light
  - lens and move
  - the beat
  - The one big moment gets the biggest change in light, sound and framing.
- **Sound plan.**
  - which designed voice each character uses
  - the music bed, from a reel Austin sent, never one with dings in it
  - one effect per visual event
- **Questions.** `ops/questions.md`, part A.

## 4. Picture: direct it

- **Light from a source the audience can name:** a window, a lamp, a screen, a streetlight. Everything else is darker.
- **A light that moves.** A passing streetlight or a flicker gives a cut its life.
- **Depth.** Foreground, subject, background, and lights out of focus behind them. Use f/2 to f/2.8 on singles so practical lights turn into bokeh.
- **The camera has a reason.** Locked-off for deadpan. One push or punch-in for the big moment.
- **Frame one** is the thumbnail. It works with the sound off and holds the hook text.
- **Look-dev stills before the full render.** Every shot gets compared with the reference and with the shot sheet. Iterate until what's left is on purpose.
- **Eevee is the default** (fast on the RTX 3060).
  - Cinematic upgrades that cost little: Eevee motion blur, depth of field, bloom and glare in the overlay, and volumetric haze only where a beam of light reads.
  - Cycles only for a one-shot hero test.

## 5. Sound: crisp is a gate, not a hope

Found on Dec 1:
- **The voices were dull.** Every take was cut off at about 11 kHz, because Drama 3 copied our 24 kHz Kokoro reference.
- **The mix was gritty.** A tanh limiter was saturating every peak.

The fixes are now the rule:

- **Designed voices.** Each character has a full-band reference in `pipeline/vendor/voices/`, designed by Drama 3 from a written description (`render_cutscene.DESIGNED`): `chad_v2`, `friend_v1`, `gp_v1`. A new character gets a new one (design 3 to 5, keep the crispest that fits). Never clone a Kokoro clip again.
- **Acting notes** stay short and add "clear voice". "Slow", "whispering" and "writing it down" made dull takes.
- **Line gate.** Run `python pipeline/qa_lines.py <episode>` before rendering any frame. It checks:
  - every word heard
  - nothing repeated
  - energy at 12 to 16 kHz above -56 dB
  - no clipping

  Retake the failures (delete that line's wavs and rerun) until it says PASS.
- **Mix.** Episodes set `"crisp": True`, which gives each line:
  - a 70 Hz high-pass
  - a 300 Hz cut
  - presence and air boosts
  - edge fades
  - loudness matching
- **Balance.** The music sits 12 dB or more under the dialogue while anyone talks; check with `python pipeline/qa_mix.py <episode>`. Effects stay 6 dB under a voice. The big moment may go louder when nobody is talking.
- **Master.** `common.master_wav`: a gentle bus compressor, then gain to -14 LUFS into a 4x-oversampled limiter with a -1 dBTP ceiling (measured and trimmed in up to two passes). AAC at 256k and 48 kHz.
- **Never:** hum or drone beds, UI coin dings, stat-tag dings.

## 6. QA before it can post

The video must pass all of these:
- `python pipeline/qa_lines.py <episode>` PASS (every take, before any frame)
- `python pipeline/qa_mix.py <episode>`: 12 dB or more between voice and music
- `python pipeline/qa_final.py <episode>` PASS: length, size, -14 ±1 LUFS, true peak, `qa_audio`'s steady-tone test, and the Whisper transcript of the final MP4 against the script. It writes `<episode>_sheet.png`.
- the frame sheet looked at (a frame a second), plus the hook frame and the big moment at full size: captions off faces and mouths, nothing bright behind white words
- side by side with the reference, when there is one

Homophones Whisper can't tell apart (reel and real, your and you're) live in `qa_lines.SAME`; add a pair only when an earlier pass of the same take heard it right.

Fix overlay or mix problems with `python pipeline/render_cutscene.py <episode> encode` (no 3D re-render). Fix one shot's camera with `render_cutscene.py <episode> shots <cam>[,<cam>]`, which re-renders only those frames.

Only then add `"watched": "passed"`. Post as a regular Reel (`"trial": null`, since Dec 1).
