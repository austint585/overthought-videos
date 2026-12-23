"""2D cartoon episodes (Dec 2 2026): one-take scene voice (scene_voice.py) + the toon2d cut-out kit.

    python toon_episode.py <episode>            -> out/<episode>/<episode>.mp4
    python toon_episode.py <episode> stills     -> a frame at the middle of every beat, for checking

How a frame is made:
- Timing comes from the voice, never the other way round: Whisper times every word of the one-take scene, the words
  are dealt back to the script lines in order, and a beat with "stunt" opens a silent gap at that point of the take
  (split in the pause between two lines, nothing stretched).
- Lip-sync: each word's letters become visemes (ah, ee, oh, oo, mbp, fv, l, etc) spread over the word, vowels
  weighted double, smoothed, and scaled by the take's loudness so quiet syllables open less.
- Life between lines: blinks, a nod on stressed words, breathing, a slow camera drift; one push-in on the punchline.
"""
import json, math, os, re, subprocess, sys
import numpy as np
import soundfile as sf
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import toon2d as T                                        # noqa: E402
from toon_cast import (chad, gp, chad_flag, dropped_board, falling_board, impact, GEST, GEST_MOM, mom,  # noqa: E402
                       beanie, friend, GEST_FRIEND, price_tag, gf, GEST_GF, hand, SKIN_M)
GESTS = {"chad": GEST, "mom": GEST_MOM, "friend": GEST_FRIEND, "gf": GEST_GF}
from toon_rooms import (exam_room, evening_light, ROD_X, entryway, entry_light, porch_night, porch_light,  # noqa: E402
                        tree_lot, tree_lot_light, grocery_front, grocery_light, study_room, study_table, study_light,
                        party_hall, party_table, party_light, MISTLE_AT, mall_concourse, mall_planter,
                        mall_planter_front, mall_light, flash_level, town_square, square_bench,
                        square_bench_front, square_light, SQ_BENCH, reindeer_pen, pen_log_front, pen_light,
                        PEN_LOG, big_reindeer)
import common                                              # noqa: E402

FPS = 30
SR = common.SR

EPISODES = {}

# The Checkup script (Austin's Nov 25 @calisthenics_arc_ DM, posted Dec 2 in MakeHuman) redone in 2D as the A/B:
# same words, so the only differences are the look and the voice.
EPISODES["toon_checkup"] = {
    "voice_from": "chad_checkup",            # render_cutscene episode whose script scene_voice.py performed
    "take": "scene_s3-pro_v2.wav",           # Dec 3 retake: short acting notes (v1's "tired, flat, dry, bored" read slow)
    "turn_gap": 0.3,                         # Dec 3: dead air between lines cut to 0.3 s (0.22 after a question)
    "hook": "pov: unc's first checkup\nin six years",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,   # 0.085 sat only 9 dB under the voices
    "beats": [
        # Dec 3 acting pass: every line gets a key pose (arms, lean, look); the listener reacts too
        {"who": "gp", "cam": "wide", "key": "overweight", "gp": {"down": 0.7, "turn": 0.5, "look": (0.3, 0.5)},
         "chad": {"turn": -0.5}},
        {"who": "chad", "cam": "chad", "chad": {"arms": "chest", "lean": 0.5, "turn": -0.2},
         "gp": {"down": 0.3, "look": (0.9, -0.3)}},
        {"who": "gp", "cam": "doc", "gp": {"down": 0.85, "pen": True, "look": (0.0, 0.6)},
         "chad": {"arms": "rest", "lean": 0.0, "turn": -0.5}},
        {"who": "gp", "cam": "doc", "key": "exercise",
         "gp": {"down": 0.0, "turn": 0.6, "look": (0.7, -0.7), "pen": False, "peer": 1.0, "brow": 0.5}},
        {"who": "chad", "cam": "chad", "chad": {"arms": "scroll", "brow": 0.3, "turn": -0.1},
         "gp": {"look": (0.9, -0.7)}},
        {"who": "gp", "cam": "doc_write", "gap": 0.45,      # a deadpan beat before "So, none."
         "gp": {"down": 0.9, "pen": True, "peer": 0.0, "brow": 0.0, "look": (0.0, 0.6)},
         "chad": {"arms": "rest", "turn": -0.5, "brow": 0.0}},
        {"stunt": 2.3, "cam": "flag"},
        {"who": "gp", "cam": "doc_up", "gp": {"drop": True, "lid": 0.0, "brow": 1.0, "look": (-0.5, -1.0)}},
        {"who": "chad", "cam": "punch", "punch": True},
    ],
    "tail": 0.9,
}

CAMS = {"wide": ((560, 1000, 1.22), (565, 1010, 1.28)),
        "chad": ((770, 800, 2.0), (772, 790, 2.06)),
        "doc": ((330, 990, 2.0), (330, 985, 2.05)),
        "doc_write": ((320, 1060, 1.9), (322, 1070, 2.0)),
        "flag": ((520, 930, 1.05), (520, 930, 1.08)),
        "doc_up": ((440, 960, 1.85), (440, 955, 1.92)),
        "punch": ((380, 760, 1.3), (172, 622, 2.15))}

STUNT_SFX = [   # [path, offset s, gain, start, dur]; offsets follow WIND/LEAP (crouch 0.24 s, jump 0.14 s, clang)
    ["344 Audio - Elemental Palette Designed Vol. 1/METLMisc_Metal, Slow Whoosh, Rattle, Pass By x4 01_344 Audio_Elemental Palette Designed Vol 1.wav", 0.12, 0.55, 0.0, 0.7],
    ["Epic Stock Media - HD Game Materials/METLImpt_Metal Old File Impact Tap Against Tire Iron Metallic Hit 01_ESM_HDGM.wav", 0.38, 0.6],
    ["InMotionAudio - Foley T-Shirt/FOLYClth_ClothMovement24_InMotionAudio_FoleyT-Shirt.wav", 0.02, 0.4, 0.0, 0.5],
    ["Cinematic Sound Design - Paper Foley/A4 Printing Paper Rattle Page Turn Tail.wav", 0.48, 0.7],
]


# ------------------------------------------------------------------ timing

def words_of(s):
    return re.sub(r"\[[^\]]*\]", "", s).replace("-", " ").split()


def whisper_words(path):
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    x, sr = sf.read(path)
    x = x.mean(1) if x.ndim > 1 else x
    m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=os.path.join(HERE, "vendor", "whisper"))
    segs, _ = m.transcribe(resample_poly(x, 16000, sr).astype(np.float32), language="en", beam_size=5,
                           word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def tighten_turns(ep, x):
    """Close the dead air between lines (Dec 3, Austin: the voice "sounds slow and unrealistic"). In one take the
    model still leaves 0.4 to 1.1 s between speakers; people answer in about 0.2 s, and the reels Austin sent leave
    0.25 to 0.45 s. Each gap between two lines is cut to ep["turn_gap"] (shorter after a question, since an answer comes
    quickest), or to a beat's own "gap" (seconds before that line, for a deadpan beat). The cut is taken from the
    quietest stretch of the gap, so breaths and word tails stay; pauses inside a line are the performance and stay."""
    spoken = [b for b in ep["beats"] if "words" in b]
    fade = int(0.012 * SR)
    removed = 0.0
    pieces, at = [], 0
    # Whisper's word ends run early on a drawn-out last word (Dec 5: mom's "Five hundred?" trails 0.5 s past the
    # time Whisper gave, and the cut took the "-dred"). So the real edges of each line come from the audio: 10 ms
    # loudness, voiced = within 40 dB of the take's loudest stretch.
    hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    edb = 20 * np.log10(env + 1e-9)
    thr = edb.max() - 40
    voiced = lambda tt: 0 <= int(tt / 0.01) < len(edb) and edb[int(tt / 0.01)] > thr
    for prev, b in zip(spoken, spoken[1:]):
        # word times already moved by the earlier cuts; x is still the uncut take
        end, start = prev["words"][-1][2] + removed, b["words"][0][1] + removed
        e2 = end
        while e2 < start - 0.05 and any(voiced(e2 + k * 0.01) for k in range(6)):
            e2 += 0.01
        s2 = start
        while s2 > e2 + 0.05 and any(voiced(s2 - k * 0.01) for k in range(1, 7)):
            s2 -= 0.01
        prev["words"][-1][2] += e2 - end           # the mouth and caption hold to the real end
        b["words"][0][1] -= start - s2
        end, start = e2, s2
        want = b.get("gap", ep["turn_gap"] * (0.75 if prev["text"].rstrip().endswith("?") else 1.0))
        cut = (start - end) - want
        if cut < 0.03:
            continue
        # quietest window of the cut's length inside the gap, keeping 30 ms clear of each line's real edge
        a0, a1 = int((end + 0.03) * SR), int((start - 0.03) * SR)
        n = int(cut * SR)
        if a1 - a0 <= n:
            continue
        e = np.convolve(x[a0:a1] ** 2, np.ones(n), "valid")
        c0 = a0 + int(np.argmin(e))
        pieces.append(x[at:c0 + fade].copy())
        at = c0 + n
        removed += cut
        for b2 in spoken[spoken.index(b):]:
            for w in b2["words"]:
                w[1] -= cut
                w[2] -= cut
    pieces.append(x[at:])
    out = pieces[0]
    for p in pieces[1:]:                     # 12 ms crossfades at every cut (both sides are room tone)
        ramp = np.linspace(0, 1, fade)
        out = np.concatenate([out[:-fade], out[-fade:] * (1 - ramp) + p[:fade] * ramp, p[fade:]])
    print(f"turn gaps: {removed:.2f} s of dead air cut")
    return out


def build_timeline(ep, name):
    import render_cutscene as rc
    src = rc.EPISODES[ep["voice_from"]]
    lines = [b["say"] for b in src["beats"] if "say" in b]
    out_dir = os.path.join(HERE, "out", name)
    os.makedirs(out_dir, exist_ok=True)
    take = os.path.join(HERE, "out", ep["voice_from"], ep["take"])
    cache = os.path.join(out_dir, "words.json")
    if os.path.exists(cache) and json.load(open(cache)).get("take") == take:
        ws = json.load(open(cache))["words"]
    else:
        ws = whisper_words(take)
        json.dump({"take": take, "words": ws}, open(cache, "w"), indent=1)
    # Whisper writes "ten percent" as "10%." (one token) or "10 %" (two): split the one-token form so the words
    # deal back to the script lines by count
    split = []
    for w, a, b in ws:
        m = re.fullmatch(r"(\d+)(%\W*)", w)
        if m:
            mid = a + (b - a) * 0.45
            split += [[m.group(1), a, mid], [m.group(2), mid, b]]
        else:
            split.append([w, a, b])
    # numbers (Dec 5): "500" is two script words, "0.08" three, "50-pound" two; spread the token's time over them.
    # The script's own spelled words keep their count only when it differs from what Whisper wrote as one token.
    from qa_lines import spoken
    ws = []
    for w, a, b in split:
        core = re.sub(r"^[^\w.]+|[^\w.%]+$", "", w).rstrip(".")
        parts = []
        for piece in core.split("-"):
            parts += spoken(piece) if re.search(r"\d", piece) else [piece]
        if len(parts) <= 1:
            ws.append([w, a, b])
            continue
        step = (b - a) / len(parts)
        ws += [[p_, a + i * step, a + (i + 1) * step] for i, p_ in enumerate(parts)]
    x, sr = sf.read(take)
    x = x.mean(1) if x.ndim > 1 else x
    if sr != SR:
        from scipy.signal import resample_poly
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g)
    # deal the words back to the lines in order
    spoken = [b for b in ep["beats"] if "stunt" not in b]
    assert len(spoken) == len(lines), (len(spoken), len(lines))
    k = 0
    for b, line in zip(spoken, lines):
        n = len(words_of(line))
        b["text"] = b.get("cap") or re.sub(r"\[[^\]]*\]", "", line).strip()
        b["words"] = [list(w) for w in ws[k:k + n]]
        k += n
    assert k == len(ws), f"script has {k} words, the take has {len(ws)}: {[w[0] for w in ws]}"
    if ep.get("turn_gap"):
        x = tighten_turns(ep, x)
    # open each stunt's gap in the pause before the next line
    lead = 0.35
    x = np.concatenate([np.zeros(int(lead * SR)), x])
    shift = lead
    for b in ep["beats"]:
        if "stunt" in b:
            b["_gap_at"] = None
        else:
            for w in b["words"]:
                w[1] += shift
                w[2] += shift
    for i, b in enumerate(ep["beats"]):
        if "stunt" not in b:
            continue
        prev = ep["beats"][i - 1]["words"][-1][2]
        if i + 1 < len(ep["beats"]):
            nxt = ep["beats"][i + 1]["words"][0][1]
            cut = prev + min(0.35, (nxt - prev) * 0.4)
        else:                                     # a silent tag after the last line
            cut = prev + b.get("lead", 0.45)
        n = int(cut * SR)
        x = np.concatenate([x[:n], np.zeros(int(b["stunt"] * SR)), x[n:]])
        for b2 in ep["beats"][i + 1:]:
            for w in b2.get("words", []):
                w[1] += b["stunt"]
                w[2] += b["stunt"]
        b["t0"], b["t1"] = cut, cut + b["stunt"]
    for i, b in enumerate(ep["beats"]):
        if "words" in b:
            b["t0"], b["t1"] = b["words"][0][1], b["words"][-1][2]
    # each beat holds the screen until the next one starts
    for i, b in enumerate(ep["beats"]):
        b["s0"] = 0.0 if i == 0 else ep["beats"][i - 1]["s1"]
        b["s1"] = ep["beats"][i + 1]["t0"] - 0.08 if i + 1 < len(ep["beats"]) and "stunt" not in ep["beats"][i + 1] \
            else (ep["beats"][i + 1]["t0"] if i + 1 < len(ep["beats"]) else b["t1"] + ep["tail"])
    duration = ep["beats"][-1]["s1"]
    x = np.concatenate([x, np.zeros(max(0, int(duration * SR) - len(x)))])[:int(duration * SR)]
    return x, duration


# ------------------------------------------------------------------ lip-sync

VOWEL = {"a": "ah", "e": "ee", "i": "ee", "y": "ee", "o": "oh", "u": "oo", "w": "oo"}
CONS = {"m": "mbp", "b": "mbp", "p": "mbp", "f": "fv", "v": "fv", "l": "l", "t": "l", "d": "l", "n": "l"}


def word_visemes(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    w = re.sub(r"e$", "", w) or w
    out = []
    i = 0
    while i < len(w):
        ch = w[i]
        if w[i:i + 2] in ("th", "sh", "ch"):
            out.append(("l" if w[i:i + 2] == "th" else "etc", 1.0)); i += 2; continue
        if w[i:i + 2] in ("oo", "ou"):
            out.append(("oo" if w[i:i + 2] == "oo" else "oh", 2.0)); i += 2; continue
        if w[i:i + 2] in ("ee", "ea", "ay", "ai"):
            out.append(("ee", 2.0)); i += 2; continue
        if ch in VOWEL:
            out.append((VOWEL[ch], 2.0))
        else:
            out.append((CONS.get(ch, "etc"), 1.0))
        i += 1
    merged = []
    for v, wt in out:
        if merged and merged[-1][0] == v:
            merged[-1] = (v, merged[-1][1] + wt)
        else:
            merged.append((v, wt))
    return merged or [("etc", 1.0)]


def mouth_track(beat, env, n_frames):
    """Per frame (open, round) for the speaker of this beat."""
    o = np.zeros(n_frames)
    r = np.zeros(n_frames)
    for word, t0, t1 in beat.get("words", []):
        vis = word_visemes(word)
        tot = sum(w for _, w in vis)
        t = t0
        for v, wt in vis:
            dt = (t1 - t0) * wt / tot
            f0, f1 = int(round(t * FPS)), max(int(round(t * FPS)) + 1, int(round((t + dt) * FPS)))
            op_, ro, _ = T.VIS[v]
            o[f0:f1] = op_
            r[f0:f1] = ro
            t += dt
    # smooth: one-pole both ways so shapes ease into each other
    for arr in (o, r):
        for direction in (1, -1):
            idx = range(1, n_frames) if direction == 1 else range(n_frames - 2, -1, -1)
            for i in idx:
                arr[i] = arr[i] * 0.62 + arr[i - direction] * 0.38
    e = env / (np.percentile(env[env > 1e-4], 90) if np.any(env > 1e-4) else 1.0)
    o *= np.clip(0.45 + 0.75 * e, 0, 1.15)
    return np.clip(o, 0, 1), np.clip(r, 0, 1)


def envelope(x, n_frames):
    hop = SR // FPS
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0.0 for i in range(n_frames)])
    return e


# ------------------------------------------------------------------ overlay

def draw_text_block(c, lines, cx, y, size, key=None, alpha=1.0, scale=1.0, font="Bricolage-800"):
    f = common.font(font, size)
    lh = size * 1.12
    c.save()
    c.translate(cx, y)
    c.scale(scale, scale)
    for j, line in enumerate(lines):
        words = line.split(" ")
        widths = [f.measureText(w + " ") for w in words]
        x0 = -sum(widths) / 2 + f.measureText(" ") / 2
        yy = j * lh
        for w, ww in zip(words, widths):
            hot = key and key.lower() in w.lower()
            stroke = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.08, 0.05, 0.05, alpha), Style=skia.Paint.kStroke_Style,
                                StrokeWidth=size * 0.16, StrokeJoin=skia.Paint.kRound_Join)
            shadow = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, 0.35 * alpha))
            shadow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
            fill = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1.0, 0.83, 0.25, alpha) if hot else
                              skia.Color4f(1, 1, 1, alpha))
            c.drawString(w, x0, yy + 6, f, shadow)
            c.drawString(w, x0, yy, f, stroke)
            c.drawString(w, x0, yy, f, fill)
            x0 += ww
    c.restore()


def wrap(text, max_words=3, max_chars=21):
    """Two balanced lines for a short line; a long one (Dec 3: "Wear a hat. You lose most of your heat through
    your head." ran off both edges) is filled greedily to max_chars a line."""
    if "|" in text:                       # Dec 8: a beat's "cap" may set its own line breaks with |
        return text.split("|")
    ws = text.split()
    if len(ws) <= max_words:
        return [text]
    half = math.ceil(len(ws) / 2)
    two = [" ".join(ws[:half]), " ".join(ws[half:])]
    if max(len(l) for l in two) <= max_chars + 3:
        return two
    lines, cur = [], ""
    for w in ws:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


# ------------------------------------------------------------------ frames

def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    return u * u * (3 - 2 * u)


TWOS = 15                 # characters are drawn on twos (15 drawings a second); the camera moves every frame
POSE_EASE = 0.28          # seconds for a new key pose to land (with a small overshoot)
WIND, LEAP = 0.24, 0.14   # the stunt: crouch, then the jump, then impact on the rod


def _cum(ep, bi, who, base):
    p = dict(base)
    for b in ep["beats"][:bi + 1]:
        p.update(b.get(who, {}))
    if who in GESTS:
        table = GESTS[who]
        g = table[p.pop("arms", next(iter(table)))]
        p["wL"], p["wR"], p["hL"], p["hR"] = g["L"][:2], g["R"][:2], g["L"][2], g["R"][2]
        p["shrug"] = p.get("shrug", g.get("shrug", 0.0))
    return p


def _blend(a, b, k):
    """Pose a -> pose b at k (0..1, may overshoot past 1): numbers and tuples interpolate, the rest switch halfway."""
    out = dict(b)
    for key, vb in b.items():
        va = a.get(key, vb)
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if num(vb) and num(va):
            out[key] = va + (vb - va) * k
        elif isinstance(vb, tuple) and isinstance(va, tuple) and len(va) == len(vb):
            out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
        elif k < 0.5:
            out[key] = va
    return out


def scene_state(ep, t, f, tracks):
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])
    bi = ep["beats"].index(beat)
    after_stunt = any("stunt" in b and t >= b["t0"] for b in ep["beats"])
    # key poses carry forward until a beat changes them; a change lands over POSE_EASE with an overshoot
    base_g = {"down": 0.5, "turn": 0.5, "look": (0.0, 0.0), "peer": 0.0, "brow": 0.0}
    base_c = {"turn": -0.6, "lean": 0.0, "brow": 0.0, "arms": "rest"}
    k = T.back((t - beat["s0"]) / POSE_EASE) if bi else 1.0
    pg = _blend(_cum(ep, bi - 1, "gp", base_g), _cum(ep, bi, "gp", base_g), k) if bi else _cum(ep, 0, "gp", base_g)
    pc = _blend(_cum(ep, bi - 1, "chad", base_c), _cum(ep, bi, "chad", base_c), k) if bi else _cum(ep, 0, "chad", base_c)
    pc["t"] = t
    if pg.get("pen"):
        pg["pen"] = (t * 3.0) % 1.0
    # mouths
    o_g, r_g = tracks["gp"]
    o_c, r_c = tracks["chad"]
    pg["open"], pg["round"] = float(o_g[f]), float(r_g[f])
    pc["open"], pc["round"] = float(o_c[f]), float(r_c[f])
    # blinks: the doctor every few seconds, a quick close-open
    for bt in tracks["blinks"]:
        if 0 <= t - bt < 0.16:
            pg["blink"] = 1 - abs((t - bt) / 0.08 - 1)
    # breathing + nods on stressed words
    pc["breathe"] = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.6)
    for who, pose in (("gp", pg), ("chad", pc)):
        nod = tracks["nod_" + who][f]
        pose["head_dy"] = pose.get("head_dy", 0) + 5 * nod
        pose["tilt"] = pose.get("tilt", 0) + 1.5 * math.sin(t * 0.9 + (0 if who == "gp" else 2)) + 1.5 * nod
    st = next((b for b in ep["beats"] if "stunt" in b), None)
    if st:
        tt = t - st["t0"]
        hit = WIND + LEAP
        if 0 <= tt < WIND:                          # wind-up: he squats into the table and looks at the rod
            u = tt / WIND
            pc.update({"crouch": math.sin(min(1, u * 1.15) * math.pi / 2), "turn": -1.0, "head_dy": 10 * u})
        if tt >= hit + 0.06:                        # the doctor lets go of the clipboard just after the clang
            pg.update({"drop": True, "lid": 0.0, "brow": 1.0})
            if "stunt" in beat:
                pg.update({"look": (-0.6, -1.0), "open": max(pg["open"], 0.55), "round": 0.8})
        if pg.get("drop"):
            pg["up"] = T.back(min(1.0, max(0.0, (tt - hit - 0.06) / 0.18)))
    return beat, after_stunt, pg, pc


def speed_lines(ink, x0, y0, x1, y1, u, n=7, spread=120, fade=1.0):
    """Streaks along the jump, trailing behind him (u is how far along he is; they never pass the end)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    rng = np.random.default_rng(4)
    for i in range(n):
        off = (i / (n - 1) - 0.5) * 2 * spread
        a0 = max(0.0, u - 0.55 - rng.uniform(0, 0.2))
        a1 = min(0.82, u - 0.08 - rng.uniform(0, 0.1))
        if a1 <= a0 or fade <= 0:
            continue
        p = T.poly([(x0 + dx * a0 + nx * off, y0 + dy * a0 + ny * off), (x0 + dx * a1 + nx * off, y0 + dy * a1 + ny * off)],
                   closed=False)
        ink.line(p, 1.6, T.INK, a=0.85 * fade)
        ink.line(p, 0.8, "#fff6dc", a=0.9 * fade)


def render_frame(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS          # character time, on twos
    fc = min(int(round(tc * FPS)), len(tracks["gp"][0]) - 1)
    beat, after, pg, pc = scene_state(ep, tc, fc, tracks)
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])   # the camera cuts on frames
    a, b = CAMS[beat["cam"]]
    u = (t - beat["s0"]) / max(0.01, beat["s1"] - beat["s0"])
    u = ease(min(1, u)) if beat.get("punch") else min(1, u)
    cx, cy, z = (lerp(a[i], b[i], u) for i in range(3))
    st = next((b_ for b_ in ep["beats"] if "stunt" in b_), None)
    tt = t - st["t0"] if st else -1.0
    hit = WIND + LEAP
    if st and 0 <= tt - hit < 0.28:                  # impact shake as he hits the rod
        k = 1 - (tt - hit) / 0.28
        cx += 11 * k * math.sin(t * 90)
        cy += 8 * k * math.cos(t * 77)
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    c.save()
    c.translate(T.W / 2, T.H / 2)
    c.scale(z, z)
    c.translate(-cx, -cy)
    ink = T.Ink(c, zoom=z, lw=6.0)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    exam_room(ink, t)
    tct = tc - st["t0"] if st else -1.0
    in_stunt = st is not None and "stunt" in beat
    gx = 300 if (not after or in_stunt) else 430
    if after and tct >= hit + 0.06:
        T.boil(key, 1.7 / z)
        if in_stunt:
            falling_board(ink, gx, 1380 - 150, 340, 1650, (tct - hit - 0.06) / 1.0)
        else:
            dropped_board(ink, 470, 1660)
    T.boil(key, 1.7 / z)
    if after and tct >= WIND:
        gp(ink, gx, 1380 if gx == 300 else 1390, pg)
        T.boil(key, 1.7 / z)
        if tct < hit:                                 # mid-jump: streaks and a stretched, tilted body
            v = (tct - WIND) / LEAP
            sx0, sy0, sx1, sy1 = 820, 980, ROD_X, 600
            speed_lines(ink, sx0, sy0, sx1 + 160, sy1, v + 0.5)
            for g, a_ in ((v * 0.55, 0.30), (v * 0.8, 0.5), (v, 1.0)):
                c.saveLayerAlpha(None, int(255 * a_))
                chad_flag(ink, lerp(sx0, sx1, g), lerp(sy0, sy1, g), {**pc, "wobble": 40 * (1 - g)})
                c.restore()
        else:
            wob = 7 * math.exp(-(tct - hit) * 5) * math.sin((tct - hit) * 22)
            if in_stunt and tct - hit < 0.2:
                speed_lines(ink, 820, 980, ROD_X + 160, 600, 1.0, fade=1 - (tct - hit) / 0.2)
            chad_flag(ink, ROD_X, 600, {**pc, "wobble": wob})
            for hy in (347, 853):
                impact(ink, ROD_X, hy, (tct - hit) / 0.3)
    else:
        chad(ink, 790, 1190, pc)
        T.boil(key, 1.7 / z)
        gp(ink, 300, 1380, pg)
    T.boil(key, 0.0)
    evening_light(ink, t)
    c.restore()
    overlay(ep, c, t, beat)


def overlay(ep, c, t, beat):
    """The hook for the first 2.7 s, then the line being said, popping in on its first word."""
    if t < 2.7:
        al = min(1, (2.7 - t) / 0.2)            # full from frame 0: frame 0 is the cover (Dec 5)
        draw_text_block(c, re.split(r"\n|\|", ep["hook"]), T.W / 2, 250, 66, alpha=al, font="Bricolage-700")
    if "text" in beat and beat["t0"] - 0.05 <= t:
        pop = min(1, (t - beat["t0"] + 0.05) / 0.1)
        draw_text_block(c, wrap(beat["text"]), T.W / 2, 1440, 84, key=beat.get("key"),
                        scale=0.9 + 0.1 * ease(pop), alpha=pop)


def make_tracks(ep, x, duration):
    n = int(duration * FPS) + 1
    env = envelope(x, n)
    tracks = {}
    for who in ep.get("chars", ("gp", "chad")):
        o = np.zeros(n)
        r = np.zeros(n)
        nod = np.zeros(n)
        for b in ep["beats"]:
            if b.get("who") == who:
                bo, br = mouth_track(b, env, n)
                m = np.zeros(n, bool)
                m[int(b["t0"] * FPS):int(b["t1"] * FPS) + 3] = True
                o[m], r[m] = bo[m], br[m]
                for word, t0, t1 in b["words"]:
                    if len(word) > 4:                              # a small nod on the longer (stressed) words
                        f0 = int(t0 * FPS)
                        for k in range(8):
                            if f0 + k < n:
                                nod[f0 + k] = max(nod[f0 + k], math.sin(math.pi * k / 8))
        tracks[who] = (o, r)
        tracks["nod_" + who] = nod
    rng = np.random.default_rng(11)
    bl, t = [], 0.8
    while t < duration:
        bl.append(t)
        t += rng.uniform(2.2, 4.2)
    tracks["blinks"] = bl
    return tracks


# ------------------------------------------------------------------ audio

def mix(ep, x, duration):
    import render_cutscene as rc
    import sfx
    from scipy import signal
    v = signal.sosfilt(signal.butter(2, 70, "highpass", fs=SR, output="sos"), x)
    tr = common.new_track(duration)
    tr[:len(v)] += v[:len(tr)] / (np.abs(v).max() + 1e-9) * 0.5
    music = rc.MUSIC.get(ep.get("music", ""))
    if music and os.path.exists(music):
        tr = tr + rc.music_bed(music, duration, tr.copy(), gain=ep["music_gain"], duck=ep["music_duck"])
    for b in ep["beats"]:
        for e in b.get("sfx", []):                  # [path, offset from the beat's start, gain, start?, dur?]
            kw = {"start": e[3], "dur": e[4]} if len(e) > 4 else {}
            common.add(tr, b["t0"] + e[1], sfx.clip(e[0], gain=e[2], **kw), 1.0)
        if "stunt" in b:
            for e in ep.get("stunt_sfx", STUNT_SFX):
                kw = {"start": e[3], "dur": e[4]} if len(e) > 4 else {}
                common.add(tr, b["t0"] + e[1], sfx.clip(e[0], gain=e[2], **kw), 1.0)
    return tr


# ------------------------------------------------------------------ Hat (Dec 3 night): mom at the front door

# Script: render_cutscene.EPISODES["chad_hat"] (one take, scene_voice.py). Mom holds out a beanie; the chad says the
# head is about ten percent; "Where'd you hear that?" "Saw it on a reel." "Then wear ten percent of a hat." Tag: him
# outside in the snow in a beanie a tenth the size.
EPISODES["toon_hat"] = {
    "voice_from": "chad_hat",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "hat",
    "chars": ("mom", "chad"),
    "hook": "pov: leaving the house\nin december",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [
        ["InMotionAudio - USA Hotel/DOORMetl_StairWellDoor01_InMotionAudio_USAHotel.wav", 0.0, 0.45, 0.0, 1.0],
        ["Epic Stock Media - Public Spaces - Storms Lakes Parks and Rural Nature Exteriors/AMBPark_Berlin City Humboldthain Park Strong Wind On Trees Foliage Traffic Wash 03_ESM_CPS.wav", 0.05, 0.30, 4.0, 2.6],
    ],
    "beats": [
        {"who": "mom", "cam": "wide", "key": "head",
         "mom": {"arms": "offer", "turn": 0.5, "look": (0.8, 0.1), "brow": 0.2}, "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "percent",
         "chad": {"arms": "shrug", "turn": -0.3, "lean": 0.3}, "mom": {"look": (0.9, 0.0)}},
        {"who": "mom", "cam": "mom",
         "mom": {"arms": "hip", "brow": 0.9, "lid": 0.3, "turn": 0.4}, "chad": {"arms": "rest", "lean": 0.0}},
        {"who": "chad", "cam": "chad", "chad": {"arms": "scroll", "turn": -0.15}, "mom": {"lid": 0.55, "brow": -0.4}},
        {"who": "mom", "cam": "mom_push", "key": "percent",
         "mom": {"arms": "point", "lid": 0.35, "brow": 0.0, "smile": 0.05}, "chad": {"arms": "rest"}},
        {"stunt": 2.6, "cam": "tag", "lead": 0.55, "chad": {"turn": 0.0, "lean": 0.0, "arms": "rest"}},
    ],
    "tail": 0.15,
}

CAMS_HAT = {"wide": ((540, 905, 1.18), (546, 895, 1.25)),
            "mom": ((300, 700, 1.9), (302, 690, 1.97)),
            "mom_push": ((310, 660, 1.9), (292, 600, 2.45)),
            "chad": ((770, 800, 2.0), (772, 790, 2.06)),
            "tag": ((540, 975, 2.2), (540, 950, 2.32))}


def generic_state(ep, t, f, tracks):
    """Key poses per character for any toon episode: carried forward beat to beat, landing with an overshoot,
    plus mouths, blinks, breathing and the nods on stressed words."""
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])
    bi = ep["beats"].index(beat)
    k = T.back((t - beat["s0"]) / POSE_EASE) if bi else 1.0
    P = {}
    for who in ep["chars"]:
        base = {"turn": 0.0, "look": (0.0, 0.0), "brow": 0.0, "lean": 0.0, "arms": next(iter(GESTS[who]))}
        p = _blend(_cum(ep, bi - 1, who, base), _cum(ep, bi, who, base), k) if bi else _cum(ep, 0, who, base)
        o, r = tracks[who]
        p["open"], p["round"] = float(o[f]), float(r[f])
        p["t"] = t
        for bt in tracks["blinks"]:
            if 0 <= t - bt < 0.16:
                p["blink"] = 1 - abs((t - bt) / 0.08 - 1)
        p["breathe"] = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 3.6 + len(who))
        nod = tracks["nod_" + who][f]
        p["head_dy"] = p.get("head_dy", 0) + 5 * nod
        p["tilt"] = p.get("tilt", 0) + 1.5 * math.sin(t * 0.9 + len(who)) + 1.5 * nod
        P[who] = p
    return beat, P


def render_hat(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])
    a, b = CAMS_HAT[beat["cam"]]
    u = min(1.0, (t - beat["s0"]) / max(0.01, beat["s1"] - beat["s0"]))
    u = ease(u) if beat["cam"] in ("mom_push", "tag") else u
    cx, cy, z = (lerp(a[i], b[i], u) for i in range(3))
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    c.save()
    c.translate(T.W / 2, T.H / 2)
    c.scale(z, z)
    c.translate(-cx, -cy)
    ink = T.Ink(c, zoom=z, lw=6.0)
    key = int(tc * TWOS) % 3
    if beat["cam"] == "tag":
        T.boil(key, 0.9 / z)
        porch_night(ink, t)
        T.boil(key, 1.7 / z)
        pc = {**P["chad"], "open": 0.0}
        chad(ink, 540, 1500, pc)
        T.boil(key, 1.7 / z)
        hx = 540 + pc.get("head_dx", 0)
        hy = 1500 - 330 - pc["breathe"] * 4 - 168 + pc.get("head_dy", 0)
        beanie(ink, hx + 6, hy - 160, 0.30, rot=-7)          # ten percent of a hat
        tt = t - beat["t0"]
        for k0 in (0.35, 1.65):                               # his breath in the cold
            v = (tt - k0) / 1.1
            if 0 <= v < 1:
                ink.fill(T.ellipse(hx + 30 + 120 * v, hy + 80 - 50 * v, 18 + 60 * v, 12 + 40 * v), "#f4f7ff",
                         a=0.38 * (1 - v), blur=14)
        T.boil(key, 0.0)
        porch_light(ink, t)
    else:
        T.boil(key, 0.9 / z)
        entryway(ink, t)
        T.boil(key, 1.7 / z)
        chad(ink, 790, 1190, P["chad"])
        T.boil(key, 1.7 / z)
        mom(ink, 270, 1490, P["mom"])
        T.boil(key, 0.0)
        entry_light(ink, t)
    c.restore()
    overlay(ep, c, t, beat)



# ------------------------------------------------------------------ Tree Lot (Dec 5): the friend balks at the price

# Script: render_cutscene.EPISODES["chad_treelot"]. A tree lot at night under swaying bulb strings. The friend reads a
# $90 tag; the chad, in a tee on a hay bale, says the tree is about seven years old (NCTA via the Old Farmer's
# Almanac). The big moment, "Some take fifteen", gets a gust (the bulbs swing, the light moves) and the one pull-back
# to the wide rows. The friend gets the last word. Tag: the chad, hand on heart, pays the tree his respects.
_WIND = "Epic Stock Media - Public Spaces - Storms Lakes Parks and Rural Nature Exteriors/AMBPark_Berlin City Humboldthain Park Strong Wind On Trees Foliage Traffic Wash 03_ESM_CPS.wav"
_CLOTH = "InMotionAudio - Foley T-Shirt/FOLYClth_ClothMovement24_InMotionAudio_FoleyT-Shirt.wav"
EPISODES["toon_treelot"] = {
    "voice_from": "chad_treelot",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "treelot",
    "chars": ("friend", "chad"),
    "hook": "buying a christmas tree\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.1, 0.35, 0.0, 0.5]],
    "beats": [
        {"who": "friend", "cam": "friend_open", "key": "tree",
         "friend": {"arms": "tag", "look": (0.6, 0.6), "brow": 0.9, "lid": 0.0, "turn": 0.3},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "seven",
         "chad": {"turn": -0.4, "lean": 0.2}, "friend": {"look": (0.9, -0.2), "brow": 0.4}},
        {"who": "friend", "cam": "friend", "friend": {"arms": "palms", "brow": 0.0, "lid": 0.45, "look": (0.9, -0.1)}},
        {"who": "chad", "cam": "pull", "key": "fifteen", "gust": True,
         "chad": {"arms": "wave", "turn": -0.2}, "friend": {"arms": "rest", "lid": 0.2, "look": (-0.6, -0.4)},
         "sfx": [[_WIND, 0.0, 0.07, 4.0, 3.0]]},
        {"who": "friend", "cam": "friend", "friend": {"arms": "rest", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.2)},
         "chad": {"arms": "rest"}},
        {"who": "chad", "cam": "chad", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "friend": {"lid": 0.6, "brow": -0.2}},
        {"who": "friend", "cam": "friend_push", "key": "job",
         "friend": {"arms": "point", "lid": 0.35, "brow": 0.2, "smile": 0.1, "look": (1.0, -0.2)}, "chad": {"arms": "rest"}},
        {"stunt": 2.0, "cam": "tag", "lead": 0.45, "chad": {"arms": "chest", "turn": -0.8, "lean": -0.3},
         "friend": {"arms": "rest", "lid": 0.6, "look": (1.0, 0.0)}},
    ],
    "tail": 0.15,
}

FRIEND_AT = (300, 1640)
CHAD_SEAT = (810, 1220)
CAMS_TREE = {"friend_open": ((390, 740, 1.7), (392, 730, 1.76)),
             "chad": ((800, 820, 2.0), (802, 810, 2.06)),
             "friend": ((320, 760, 1.9), (322, 750, 1.96)),
             "pull": ((790, 800, 2.0), (540, 980, 1.0)),
             "friend_push": ((330, 720, 1.8), (310, 650, 2.35)),
             "tag": ((500, 1000, 1.0), (560, 980, 1.1))}


def render_treelot(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["friend"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])
    a, b = CAMS_TREE[beat["cam"]]
    u = min(1.0, (t - beat["s0"]) / max(0.01, beat["s1"] - beat["s0"]))
    u = ease(u) if beat["cam"] in ("pull", "friend_push", "tag") else u
    cx, cy, z = (lerp(a[i], b[i], u) for i in range(3))
    gust = 0.0
    for bb in ep["beats"]:
        if bb.get("gust"):
            gust = max(0.0, min(1.0, (t - bb["s0"]) / 0.4)) * max(0.0, min(1.0, (bb["s1"] + 1.2 - t) / 1.2))
    if not hasattr(render_treelot, "fonts"):
        render_treelot.fonts = (common.font("Bricolage-700", 44), common.font("Bricolage-800", 40))
    board_f, tag_f = render_treelot.fonts
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    c.save()
    c.translate(T.W / 2, T.H / 2)
    c.scale(z, z)
    c.translate(-cx, -cy)
    ink = T.Ink(c, zoom=z, lw=6.0)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    tree_lot(ink, t, gust, font=board_f)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_SEAT[0], CHAD_SEAT[1], P["chad"])
    T.boil(key, 1.7 / z)
    pf = P["friend"]
    friend(ink, FRIEND_AT[0], FRIEND_AT[1], pf)
    # the $90 tag: in his hand while he reads it, otherwise back on the propped tree's branch
    wx, wy = pf["wR"]
    held = pf.get("hR") == "fist" and wy < -600
    sw = 6 * math.sin(t * 2.2)
    if held:
        price_tag(ink, FRIEND_AT[0] + wx + 30, FRIEND_AT[1] + wy + 30, sw * 0.5, "$90", tag_f)
    else:
        price_tag(ink, 64, 1150, sw, "$90", tag_f)
    T.boil(key, 0.0)
    tree_lot_light(ink, t, gust)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ shared camera for the Dec 6 episodes

def _camera(ep, t, cams, eased=()):
    beat = next((b for b in ep["beats"] if b["s0"] <= t < b["s1"]), ep["beats"][-1])
    a, b = cams[beat["cam"]]
    u = min(1.0, (t - beat["s0"]) / max(0.01, beat["s1"] - beat["s0"]))
    u = ease(u) if beat["cam"] in eased else u
    return beat, tuple(lerp(a[i], b[i], u) for i in range(3))


def _begin(surf, cx, cy, z):
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    c.save()
    c.translate(T.W / 2, T.H / 2)
    c.scale(z, z)
    c.translate(-cx, -cy)
    return c, T.Ink(c, zoom=z, lw=6.0)


def _stunt_u(ep, t):
    """Seconds into the trailing tag (or None before it)."""
    st = next((b for b in ep["beats"] if "stunt" in b), None)
    return None if st is None or t < st["t0"] else t - st["t0"]


# ------------------------------------------------------------------ Poinsettia (Dec 6): mom at the holiday flowers

# Script: render_cutscene.EPISODES["chad_poinsettia"]. Inside a grocery store's front doors. Mom pulls a poinsettia
# back off the cart: the baby will eat it. The chad, behind the cart: a 50 lb kid would need about 500 leaves
# (POISINDEX). The big moment is the one pull-back to the wide while he holds a single leaf up to the light. Mom gets
# the last word ("Great. You go first.") and holds the pot out to him. Tag: he studies the leaf; the doors slide open
# behind them and the cold blows in.
_LATCH = "Epic Stock Media - HD Lock And Mechanism Sound Design Kit/MECHLtch_Click Deep Mechanism Latch Button Nearfield Thunk 02_ESM_HDLM.wav"
_SWITCH = "InMotionAudio - USA Hotel/MECHClik_USALightSwitch_On05_InMotionAudio_USAHotel.wav"
EPISODES["toon_poinsettia"] = {
    "voice_from": "chad_poinsettia",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "poinsettia",
    "chars": ("mom", "chad"),
    "hook": "holiday shopping\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_WIND, 0.35, 0.10, 4.0, 2.2], [_CLOTH, 0.05, 0.3, 0.0, 0.5]],
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "die",
         "mom": {"arms": "snatch", "turn": 0.5, "look": (0.8, 0.1), "brow": 0.9, "lid": 0.0},
         "chad": {"arms": "cart", "turn": -0.5, "look": (-0.8, 0.0)}},
        {"who": "chad", "cam": "chad", "key": "hundred",
         "chad": {"arms": "cart_shrug", "turn": -0.4, "lean": 0.2}, "mom": {"arms": "pot_hip", "brow": 0.3, "lid": 0.15}},
        {"who": "mom", "cam": "mom", "key": "hundred",
         "mom": {"arms": "pot_up", "look": (0.3, -0.6), "brow": 0.9, "lid": 0.0}, "chad": {"arms": "cart", "lean": 0.0}},
        {"who": "chad", "cam": "pull", "key": "fifty",
         "chad": {"arms": "leaf", "turn": 0.3, "look": (0.8, -0.6)},
         "mom": {"arms": "pot_hip", "look": (0.9, 0.0), "brow": 0.4, "lid": 0.2}},
        {"who": "mom", "cam": "mom", "key": "who",
         "mom": {"lid": 0.55, "brow": -0.5, "look": (0.9, -0.1)}, "chad": {"arms": "cart", "look": (0, 0)}},
        {"who": "chad", "cam": "chad", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "mom": {"lid": 0.6, "brow": -0.3}},
        {"who": "mom", "cam": "mom_push", "key": "first",
         "mom": {"arms": "pot_out", "lid": 0.35, "brow": 0.1, "smile": 0.1, "look": (1.0, -0.1)},
         "chad": {"arms": "cart"}},
        {"stunt": 2.4, "cam": "tag", "lead": 0.45,
         "chad": {"arms": "leaf", "turn": 0.3, "look": (0.8, -0.7)},
         "mom": {"arms": "pot_hip", "lid": 0.5, "look": (1.0, -0.2), "smile": 0.0}},
    ],
    "tail": 0.15,
}

MOM_AT = (300, 1660)
CHAD_CART = (800, 1300)
CAMS_POIN = {"mom_open": ((330, 830, 1.7), (332, 822, 1.76)),
             "mom": ((320, 940, 1.9), (322, 932, 1.96)),
             "chad": ((800, 1000, 2.0), (802, 992, 2.06)),
             "pull": ((790, 1000, 2.0), (540, 980, 1.0)),
             "mom_push": ((330, 930, 1.8), (318, 880, 2.3)),
             "tag": ((600, 990, 1.05), (650, 960, 1.22))}


def cart(ink, x, y):
    """A shopping cart seen from the front with its handle at (x, y), the basket full of groceries."""
    poly, smooth, rrect, ellipse, capsule, lin = T.poly, T.smooth, T.rrect, T.ellipse, T.capsule, T.lin
    hx0, hx1 = x - 215, x + 215
    for sgn in (-1, 1):                                                       # handle uprights
        ink.part(poly([(x + sgn * 206, y), (x + sgn * 196, y), (x + sgn * 200, y + 60), (x + sgn * 212, y + 60)]),
                 "#a4a8b0", k=0.5, shade=0.1)
    # groceries above the rim: cereal box, milk jug, bread, a baguette
    ink.part(poly([(x - 170, y - 10), (x - 70, y - 20), (x - 66, y + 120), (x - 166, y + 126)]), "#f2c14e", k=0.7,
             shade=0.1, hi=0.05)
    ink.fill(ellipse(x - 118, y + 40, 30, 26), "#c8452e")
    ink.part(smooth([(x - 40, y + 10), (x - 30, y - 60), (x + 10, y - 80), (x + 50, y - 60), (x + 60, y + 10),
                     (x + 60, y + 120), (x - 40, y + 120)], corners={5, 6}), "#f6f6f2", k=0.7, shade=0.08, hi=0.05)
    ink.part(rrect(x - 4, y - 100, x + 24, y - 76, 5), "#2f6fd6", k=0.4, shade=0.1)
    ink.part(smooth([(x + 80, y + 20), (x + 100, y - 30), (x + 180, y - 34), (x + 196, y + 20), (x + 190, y + 120),
                     (x + 84, y + 120)], corners={4, 5}), "#d9a35c", k=0.7, shade=0.1, hi=0.06)
    # the basket: wire mesh in front of everything below the rim
    bk = poly([(x - 250, y + 50), (x + 250, y + 50), (x + 230, y + 330), (x - 230, y + 330)])
    ink.fill(bk, "#4b4f58")
    ink.fill(bk, "#2f3238", shader=lin(0, y + 50, 0, y + 330, ["#5b606b", "#30333a"]))
    c = ink.c
    c.save()
    c.clipPath(bk, doAntiAlias=True)
    for k in range(-14, 15):
        ink.line(poly([(x + k * 34, y + 40), (x + k * 31, y + 340)], closed=False), 0.35, "#c9ccd3")
    for j in range(9):
        ink.line(poly([(x - 260, y + 66 + j * 32), (x + 260, y + 66 + j * 32)], closed=False), 0.35, "#c9ccd3")
    c.restore()
    ink.line(bk, 0.9)
    ink.part(rrect(x - 258, y + 40, x + 258, y + 62, 10), "#b9bdc5", k=0.6, shade=0.1, hi=0.1)          # rim
    ink.part(rrect(x - 120, y + 120, x + 120, y + 200, 10), "#c42f37", k=0.5, shade=0.05)                # the brand plate
    # lower rack, legs, wheels
    ink.part(poly([(x - 220, y + 400), (x + 220, y + 400), (x + 210, y + 440), (x - 210, y + 440)]), "#9ea2aa", k=0.6,
             shade=0.1)
    ink.part(rrect(x - 150, y + 330, x + 40, y + 402, 8), "#7a5a3a", k=0.6, shade=0.1)                   # a case of water
    for sgn in (-1, 1):
        ink.part(poly([(x + sgn * 228, y + 330), (x + sgn * 214, y + 330), (x + sgn * 196, y + 480), (x + sgn * 210, y + 480)]),
                 "#a4a8b0", k=0.5, shade=0.1)
        ink.part(ellipse(x + sgn * 204, y + 500, 26, 26), "#2a2a2e", k=0.7, shade=0.1)
    # the red handle bar over his fists
    ink.part(rrect(hx0, y - 16, hx1, y + 16, 14), "#c42f37", k=0.9, shade=0.1, hi=0.1)


def render_poinsettia(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_POIN, ("pull", "mom_push", "tag"))
    su = _stunt_u(ep, t)
    door = 0.0 if su is None else max(0.0, min(1.0, (su - 0.35) / 0.6))
    door = door * door * (3 - 2 * door)
    if not hasattr(render_poinsettia, "fonts"):
        render_poinsettia.fonts = common.font("Bricolage-800", 52)
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    grocery_front(ink, t, door, font=render_poinsettia.fonts)
    T.boil(key, 1.7 / z)
    pc = P["chad"]
    chad(ink, CHAD_CART[0], CHAD_CART[1], pc)
    T.boil(key, 1.2 / z)
    cart(ink, CHAD_CART[0], CHAD_CART[1] - 122)
    T.boil(key, 1.7 / z)
    mom(ink, MOM_AT[0], MOM_AT[1], P["mom"])
    T.boil(key, 0.0)
    grocery_light(ink, t, door)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ All-Nighter (Dec 6): finals week, 3:40 am

# Script: render_cutscene.EPISODES["chad_allnighter"]. A library study room in the middle of the night, lit by one
# green banker's lamp and the friend's laptop. The friend is pulling an all-nighter; the chad, there for the snacks,
# says 24 hours awake is like a 0.10 blood alcohol and the legal limit is 0.08 (CDC NIOSH). "How long have you been
# up?" "Two days." Tag: the friend shuts the laptop and the lamp clicks off; only the vending machine is left.
EPISODES["toon_allnighter"] = {
    "voice_from": "chad_allnighter",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "allnighter",
    "chars": ("friend", "chad"),
    "hook": "finals week\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_LATCH, 0.30, 0.35, 0.0, 0.6], [_SWITCH, 1.05, 0.55, 0.0, 0.5]],
    "beats": [
        {"who": "friend", "cam": "friend_open", "key": "all",
         "friend": {"top": "hoodie", "arms": "can", "brow": 0.7, "lid": 0.0, "look": (0.2, 0.0), "turn": 0.2},
         "chad": {"arms": "chips", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "drunk",
         "chad": {"turn": -0.4, "lean": 0.2}, "friend": {"arms": "type", "look": (0.9, -0.1), "brow": 0.3}},
        {"who": "friend", "cam": "friend", "key": "drink",
         "friend": {"arms": "hands_up", "brow": 0.1, "lid": 0.35, "look": (0.9, -0.1)}, "chad": {"arms": "eat"}},
        {"who": "chad", "cam": "pull", "key": "0.10", "cap": "24 hours awake is like 0.10 blood alcohol.",
         "chad": {"arms": "two", "turn": -0.3, "lean": 0.1}, "friend": {"arms": "type", "lid": 0.2, "brow": 0.5}},
        {"who": "chad", "cam": "two_shot", "key": "0.08", "cap": "Legal limit's 0.08.",
         "chad": {"arms": "chips", "turn": -0.4}, "friend": {"look": (0.9, 0.0), "brow": 0.7, "lid": 0.0}},
        {"who": "friend", "cam": "friend", "key": "who",
         "friend": {"arms": "type", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1)}, "chad": {"arms": "chips"}},
        {"who": "chad", "cam": "chad", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "friend": {"lid": 0.6, "brow": -0.3}},
        {"who": "friend", "cam": "friend", "key": "long",
         "friend": {"arms": "type", "lid": 0.5, "brow": 0.4, "look": (0.9, 0.0)}, "chad": {"arms": "chips"}},
        {"who": "chad", "cam": "chad_push", "key": "two",
         "chad": {"arms": "two", "turn": -0.1}, "friend": {"lid": 0.3, "brow": 0.9}},
        {"stunt": 2.6, "cam": "tag", "lead": 0.5,
         "friend": {"arms": "type", "lid": 0.7, "brow": 0.0, "look": (0.0, 0.4)}, "chad": {"arms": "chips", "turn": -0.4}},
    ],
    "tail": 0.15,
}

FRIEND_DESK = (290, 1990)
CHAD_DESK = (800, 1470)
CAMS_ALL = {"friend_open": ((300, 1060, 1.75), (302, 1050, 1.82)),
            "friend": ((300, 1080, 1.9), (302, 1072, 1.96)),
            "chad": ((800, 1060, 2.0), (802, 1052, 2.06)),
            "pull": ((790, 1060, 2.0), (540, 1030, 1.05)),
            "two_shot": ((540, 1030, 1.05), (545, 1025, 1.1)),
            "chad_push": ((800, 1040, 1.9), (800, 1000, 2.5)),
            "tag": ((540, 1020, 1.05), (540, 1000, 1.12))}


def render_allnighter(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["friend"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_ALL, ("pull", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    lid, lamp = 1.0, 1.0
    if su is not None:                              # he shuts the laptop, then pulls the lamp chain
        u = max(0.0, min(1.0, (su - 0.05) / 0.3))
        lid = 1 - u * u
        lamp = 0.0 if su >= 1.05 else 1.0
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    study_room(ink, t)
    T.boil(key, 1.7 / z)
    pc = P["chad"]
    chad(ink, CHAD_DESK[0], CHAD_DESK[1], pc)
    T.boil(key, 1.7 / z)
    pf = P["friend"]
    friend(ink, FRIEND_DESK[0], FRIEND_DESK[1], pf)
    T.boil(key, 1.0 / z)
    study_table(ink, t, lamp, lid, laptop_x=FRIEND_DESK[0] + 10)
    T.boil(key, 0.0)
    study_light(ink, t, lamp, lid, laptop_x=FRIEND_DESK[0] + 10)
    if lamp < 0.5:                                  # in the dark, his sunglasses still catch the vending machine
        hx = CHAD_DESK[0] + pc.get("lean", 0) * 18
        hy = CHAD_DESK[1] - 330 - 168 - 24
        for sgn in (-1, 1):
            ink.fill(T.ellipse(hx + sgn * 40 + 14, hy - 4, 10, 4), "#d8f6ff", a=0.85, blur=2)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Mistletoe (Dec 7): a hallway at a holiday party

# Script: render_cutscene.EPISODES["chad_mistletoe"]. His girlfriend stops him under the mistletoe in the doorway:
# "Look up." He says birds eat the berries and poop the seeds onto branches, which is how it grows (Audubon). "So
# I'm standing under poop." "Pretty much." "Who told you that?" "Saw it on a reel." Tag (the big moment): she walks
# back into the party and the door shuts; the warm light goes with her and he's left in the stairwell's blue,
# looking up at the sprig.
_DOOR_SHUT = "InMotionAudio - USA Hotel/DOORMetl_StairWellDoor01_InMotionAudio_USAHotel.wav"
EPISODES["toon_mistletoe"] = {
    "voice_from": "chad_mistletoe",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "mistletoe",
    "chars": ("gf", "chad"),
    "hook": "never stand under mistletoe\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.05, 0.3, 0.0, 0.5], [_DOOR_SHUT, 1.05, 0.45, 0.0, 1.0]],
    "beats": [
        {"who": "gf", "cam": "gf_open", "key": "up",
         "gf": {"arms": "point_up", "look": (0.3, -1.0), "smile": 0.35, "lid": 0.05, "brow": 0.5, "turn": 0.3},
         "chad": {"arms": "cart", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "poop",
         "chad": {"turn": -0.4}, "gf": {"arms": "clasp", "look": (0.9, -0.2), "smile": 0.3, "brow": 0.3}},
        {"who": "gf", "cam": "gf", "key": "what",
         "gf": {"arms": "palm", "brow": 1.0, "lid": 0.0, "smile": -0.15, "look": (0.9, -0.2)}},
        {"who": "chad", "cam": "pull", "key": "seeds",
         "chad": {"arms": "cart_shrug", "turn": -0.3, "lean": 0.2}, "gf": {"arms": "rest", "brow": 0.6, "smile": -0.1}},
        {"who": "chad", "cam": "two_shot", "key": "grows",
         "chad": {"arms": "up", "turn": -0.2, "lean": 0.0}, "gf": {"look": (0.3, -1.0), "brow": 0.8}},
        {"who": "gf", "cam": "gf_up", "key": "poop",
         "gf": {"arms": "rest", "look": (0.2, -1.0), "brow": 0.9, "lid": 0.0, "smile": -0.35}, "chad": {"arms": "cart"}},
        {"who": "chad", "cam": "chad", "key": "pretty", "chad": {"turn": -0.35},
         "gf": {"look": (0.9, -0.1), "lid": 0.45, "brow": -0.3, "smile": -0.2}},
        {"who": "gf", "cam": "gf", "key": "who",
         "gf": {"arms": "hip", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "gf": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.8, "cam": "tag", "lead": 0.45,
         "chad": {"arms": "cart", "turn": -0.6}, "gf": {"arms": "rest", "lid": 0.4, "look": (-1.0, 0.0), "turn": -0.6}},
    ],
    "tail": 0.15,
}

GF_AT = (330, 1680)
CHAD_TABLE = (800, 1300)
CAMS_MIST = {"gf_open": ((360, 640, 1.75), (362, 630, 1.8)),
             "gf": ((330, 760, 1.9), (332, 752, 1.96)),
             "gf_up": ((350, 700, 1.9), (380, 520, 2.15)),
             "chad": ((800, 1000, 2.0), (802, 992, 2.06)),
             "pull": ((790, 1000, 2.0), (540, 960, 1.0)),
             "two_shot": ((540, 960, 1.0), (545, 955, 1.05)),
             "chad_push": ((800, 980, 1.9), (800, 940, 2.45)),
             "tag": ((540, 960, 1.0), (620, 900, 1.18))}


def render_mistletoe(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["gf"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_MIST, ("pull", "gf_up", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    gx, door, walk, gone = GF_AT[0], 0.0, 0.0, False
    if su is not None:                     # she walks left out of frame into the party, then the door swings shut
        u = max(0.0, min(1.0, (su - 0.1) / 0.85))
        gx = GF_AT[0] - 520 * u * u * (3 - 2 * u) * 0 - 560 * u
        walk = (math.floor(su * TWOS) / TWOS) * 1.6 if u < 1 else 0.0
        gone = u >= 1
        d = max(0.0, min(1.0, (su - 0.8) / 0.25))
        door = d * d
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    party_hall(ink, t, door)
    T.boil(key, 1.7 / z)
    pc = P["chad"]
    if su is not None and su > 1.2:        # alone under it, he looks up
        pc = {**pc, "tilt": pc.get("tilt", 0) - 9 * min(1.0, (su - 1.2) / 0.4), "head_dy": pc.get("head_dy", 0) - 6}
    chad(ink, CHAD_TABLE[0], CHAD_TABLE[1], pc)
    T.boil(key, 1.2 / z)
    party_table(ink, CHAD_TABLE[0] + 30, CHAD_TABLE[1] - 122, t)
    if not gone:
        T.boil(key, 1.7 / z)
        gf(ink, gx, GF_AT[1], {**P["gf"], "walk": walk})
    T.boil(key, 0.0)
    party_light(ink, t, door)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Santa's Red Suit (Dec 7): the mall Santa line

# Script: render_cutscene.EPISODES["chad_santa"]. In line for the mall Santa at dusk. The friend says Coca-Cola made
# Santa red; the chad, sitting on a planter ledge by the rope line, says Coke's first Santa ad was 1931 and red
# Santas are older (Nast 1881, Puck 1902, via The Public Domain Review), and Coke's own FAQ says it didn't create
# Santa. The photographer's flash at the throne pops every few seconds (the moving light). Tag: the big flash,
# Santa waves at them, the chad waves back.
EPISODES["toon_santa"] = {
    "voice_from": "chad_santa",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "santa",
    "chars": ("friend", "chad"),
    "hook": "waiting in the santa line\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_SWITCH, 0.13, 0.35, 0.0, 0.4], [_CLOTH, 0.45, 0.3, 0.0, 0.5]],   # the flash's click, the wave
    "beats": [
        {"who": "friend", "cam": "friend_open", "key": "red",
         "friend": {"arms": "point", "brow": 0.6, "lid": 0.05, "smile": 0.25, "look": (0.9, -0.1), "turn": 0.3},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "before",
         "chad": {"turn": -0.4, "lean": 0.2}, "friend": {"arms": "rest", "look": (0.9, -0.2), "smile": 0.1}},
        {"who": "friend", "cam": "friend", "key": "wasn't",
         "friend": {"arms": "palms", "brow": -0.2, "lid": 0.3, "smile": 0.0, "look": (0.9, -0.1)}},
        {"who": "chad", "cam": "pull", "key": "1931", "cap": "Coke's first Santa ad was 1931. Red Santas are way older.",
         "chad": {"arms": "shrug", "turn": -0.3, "lean": 0.1}, "friend": {"arms": "rest", "brow": 0.3, "lid": 0.2}},
        {"who": "chad", "cam": "two_shot", "key": "didn't",
         "chad": {"arms": "chest", "turn": -0.4, "lean": 0.0}, "friend": {"look": (0.9, 0.0), "brow": 0.9, "lid": 0.0}},
        {"who": "friend", "cam": "friend", "key": "learn",
         "friend": {"arms": "rest", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1)}, "chad": {"arms": "rest"}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "friend": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.4, "cam": "tag", "lead": 0.45,
         "chad": {"arms": "wave", "turn": -0.2}, "friend": {"arms": "rest", "lid": 0.75, "look": (-0.6, -0.3), "turn": -0.4}},
    ],
    "tail": 0.15,
}

CHAD_LEDGE = (810, 1260)
CAMS_SANTA = {"friend_open": ((390, 740, 1.7), (392, 730, 1.76)),
              "chad": ((800, 860, 2.0), (802, 850, 2.06)),
              "friend": ((320, 760, 1.9), (322, 750, 1.96)),
              "pull": ((790, 860, 2.0), (540, 960, 1.0)),
              "two_shot": ((540, 960, 1.0), (545, 955, 1.05)),
              "chad_push": ((800, 840, 1.9), (800, 800, 2.45)),
              "tag": ((560, 960, 1.0), (560, 860, 1.35))}


def render_santa(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["friend"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_SANTA, ("pull", "chad_push", "tag"))
    st = next(b for b in ep["beats"] if "stunt" in b)
    su = _stunt_u(ep, t)
    flash = flash_level(t, st["t0"] + 0.15)
    wave = 0.0 if su is None else max(0.0, min(1.0, (su - 0.45) / 0.3))
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    mall_concourse(ink, t, flash, wave)
    T.boil(key, 1.2 / z)
    mall_planter(ink, CHAD_LEDGE[0], CHAD_LEDGE[1])
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_LEDGE[0], CHAD_LEDGE[1], P["chad"])
    T.boil(key, 1.2 / z)
    mall_planter_front(ink, CHAD_LEDGE[0], CHAD_LEDGE[1] + 60)
    T.boil(key, 1.7 / z)
    friend(ink, FRIEND_AT[0], FRIEND_AT[1], P["friend"])
    T.boil(key, 0.0)
    mall_light(ink, t, flash)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Spiked Cocoa (Dec 8): the town tree lighting

# Script: render_cutscene.EPISODES["chad_cocoa"]. The town square at night, waiting for the tree lighting. Mom holds
# out a thermos of cocoa "with a little something"; the chad, on a snowy park bench, says alcohol opens the blood
# vessels in your skin, so you feel warm while your core cools, and the CDC says not to give it to someone with
# hypothermia. "Who told you that?" "Saw it on a reel." "Great. More for me." Tag (the big moment): the town tree
# lights up behind them, the whole frame goes warm, mom raises the thermos to it.
_CROWD = "Epic Stock Media - Public Spaces - Storms Lakes Parks and Rural Nature Exteriors/AMBPark_Berlin City Humboldthain Park Strong Wind On Trees Foliage Traffic Wash 03_ESM_CPS.wav"
EPISODES["toon_cocoa"] = {
    "voice_from": "chad_cocoa",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "cocoa",
    "chars": ("mom", "chad"),
    "hook": "the town tree lighting\nwith the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_SWITCH, 0.30, 0.5, 0.0, 0.4], [_CLOTH, 0.55, 0.3, 0.0, 0.5]],    # the lighting's switch, her toast
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "warms", "cap": "Cocoa with a|little something.|Warms you up.",
         "mom": {"arms": "cocoa_out", "turn": 0.5, "look": (0.8, 0.1), "brow": 0.4, "lid": 0.1, "smile": 0.3},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "colder",
         "chad": {"turn": -0.4, "lean": 0.2}, "mom": {"arms": "cocoa_hip", "brow": 0.3, "smile": 0.1}},
        {"who": "mom", "cam": "mom", "key": "warmer",
         "mom": {"arms": "cocoa_up", "lid": 0.35, "brow": 0.5, "smile": 0.25, "look": (0.9, -0.1)},
         "chad": {"arms": "rest", "lean": 0.0}},
        {"who": "chad", "cam": "pull", "key": "skin",
         "chad": {"arms": "shrug", "turn": -0.3, "lean": 0.1}, "mom": {"arms": "cocoa_hip", "brow": 0.2, "lid": 0.2,
                                                                       "smile": 0.0}},
        {"who": "chad", "cam": "two_shot", "key": "core",
         "chad": {"arms": "chest", "turn": -0.4}, "mom": {"look": (0.9, 0.0), "brow": 0.8, "lid": 0.0}},
        {"who": "chad", "cam": "chad", "key": "CDC",
         "chad": {"arms": "rest", "turn": -0.35}, "mom": {"look": (0.3, 0.6), "brow": 0.6}},
        {"who": "mom", "cam": "mom", "key": "who",
         "mom": {"lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.1}, "chad": {"arms": "rest"}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "mom": {"lid": 0.6, "brow": -0.3}},
        {"who": "mom", "cam": "mom_push", "key": "more",
         "mom": {"arms": "cocoa_chest", "lid": 0.35, "brow": 0.1, "smile": 0.2, "look": (1.0, -0.1)},
         "chad": {"arms": "rest"}},
        {"stunt": 2.6, "cam": "tag", "lead": 0.45,
         "chad": {"arms": "rest", "turn": 0.0, "look": (-0.3, -0.8)},
         "mom": {"arms": "cocoa_up", "lid": 0.1, "look": (0.1, -0.9), "smile": 0.35, "turn": 0.0, "brow": 0.6}},
    ],
    "tail": 0.15,
}

MOM_SQ = (300, 1660)
CAMS_COCOA = {"mom_open": ((330, 830, 1.7), (332, 822, 1.76)),
              "mom": ((320, 900, 1.9), (322, 892, 1.96)),
              "chad": ((800, 860, 2.0), (802, 850, 2.06)),
              "pull": ((790, 860, 2.0), (540, 960, 1.0)),
              "two_shot": ((540, 960, 1.0), (545, 955, 1.05)),
              "chad_push": ((800, 840, 1.9), (800, 800, 2.45)),
              "mom_push": ((330, 880, 1.8), (318, 830, 2.3)),
              "tag": ((540, 980, 1.0), (560, 880, 1.25))}


def render_cocoa(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_COCOA, ("pull", "chad_push", "mom_push", "tag"))
    su = _stunt_u(ep, t)
    lit = 0.0 if su is None else max(0.0, min(1.0, (su - 0.3) / 0.12))
    if not hasattr(render_cocoa, "fonts"):
        render_cocoa.fonts = common.font("Bricolage-800", 46)
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    town_square(ink, t, lit, font=render_cocoa.fonts)
    T.boil(key, 1.2 / z)
    square_bench(ink, SQ_BENCH[0], SQ_BENCH[1])
    T.boil(key, 1.7 / z)
    chad(ink, SQ_BENCH[0], SQ_BENCH[1], P["chad"])
    T.boil(key, 1.2 / z)
    square_bench_front(ink, SQ_BENCH[0], SQ_BENCH[1])
    T.boil(key, 1.7 / z)
    mom(ink, MOM_SQ[0], MOM_SQ[1], P["mom"])
    T.boil(key, 0.0)
    square_light(ink, t, lit)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Santa's Reindeer (Dec 8): the market reindeer pen

# Script: render_cutscene.EPISODES["chad_reindeer"]. A Christmas market at nightfall, at the reindeer pen. His
# girlfriend coos at "Santa's boys"; the chad, sitting on a log by the fence, says male reindeer drop their antlers
# in early winter and females keep theirs till spring (PBS NewsHour, Discover Wildlife), so antlered reindeer in
# December are girls, "or a neutered boy" (castrated males keep theirs too). Tag (the big moment): the big reindeer
# leans over the fence, stares at him, and licks his hair. He doesn't move.
_LICK = "InMotionAudio - Foley T-Shirt/FOLYClth_ClothMovement24_InMotionAudio_FoleyT-Shirt.wav"
EPISODES["toon_reindeer"] = {
    "voice_from": "chad_reindeer",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "reindeer",
    "chars": ("gf", "chad"),
    "hook": "visiting santa's reindeer|with the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.25, 0.3, 0.0, 0.5], [_LICK, 1.35, 0.35, 0.0, 0.4]],
    "beats": [
        {"who": "gf", "cam": "gf_open", "key": "boys",
         "gf": {"arms": "clasp", "look": (0.4, -0.5), "smile": 0.45, "lid": 0.1, "brow": 0.6, "turn": 0.3},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "girls",
         "chad": {"turn": -0.4, "lean": 0.2}, "gf": {"arms": "clasp", "look": (0.9, -0.2), "smile": 0.3, "brow": 0.3}},
        {"who": "gf", "cam": "gf", "key": "what",
         "gf": {"arms": "palm", "brow": 1.0, "lid": 0.0, "smile": -0.15, "look": (0.9, -0.2)}},
        {"who": "chad", "cam": "pull", "key": "drop",
         "chad": {"arms": "shrug", "turn": -0.3, "lean": 0.1}, "gf": {"arms": "rest", "brow": 0.6, "smile": -0.1}},
        {"who": "chad", "cam": "two_shot", "key": "spring",
         "chad": {"arms": "rest", "turn": -0.4}, "gf": {"look": (0.4, -0.5), "brow": 0.8}},
        {"who": "gf", "cam": "gf", "key": "Rudolph",
         "gf": {"arms": "hip", "look": (0.9, -0.1), "brow": 0.9, "lid": 0.2, "smile": -0.2}, "chad": {"arms": "rest"}},
        {"who": "chad", "cam": "chad", "key": "neutered", "chad": {"turn": -0.35, "lean": 0.1},
         "gf": {"lid": 0.45, "brow": -0.3, "smile": -0.2}},
        {"who": "gf", "cam": "gf", "key": "who",
         "gf": {"arms": "hip", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "gf": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.8, "cam": "tag", "lead": 0.45,
         "chad": {"arms": "scroll", "turn": -0.15}, "gf": {"arms": "clasp", "lid": 0.0, "brow": 1.0, "look": (0.9, -0.3),
                                                           "smile": 0.2}},
    ],
    "tail": 0.15,
}

GF_PEN = (300, 1680)
CAMS_DEER = {"gf_open": ((420, 700, 1.45), (424, 692, 1.5)),
             "gf": ((330, 760, 1.9), (332, 752, 1.96)),
             "chad": ((790, 860, 2.0), (792, 850, 2.06)),
             "pull": ((790, 860, 2.0), (540, 960, 1.0)),
             "two_shot": ((540, 960, 1.0), (545, 955, 1.05)),
             "chad_push": ((790, 840, 1.9), (790, 800, 2.45)),
             "tag": ((640, 900, 1.35), (720, 820, 1.75))}


def render_reindeer(ep, t, f, tracks, surf):
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["gf"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_DEER, ("pull", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    lean, lick = 0.0, 0.0
    if su is not None:                       # the reindeer leans over the fence, holds, then two licks
        u = max(0.0, min(1.0, (su - 0.2) / 0.7))
        lean = u * u * (3 - 2 * u)
        if su > 1.3:
            lick = max(0.0, math.sin((su - 1.3) * math.pi / 0.35)) if su < 2.0 else 0.0
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    reindeer_pen(ink, tc, lean, lick)
    T.boil(key, 1.7 / z)
    pc = P["chad"]
    if lick > 0:                             # his hair lifts a touch where it's licked; he doesn't react
        pc = {**pc, "tilt": pc.get("tilt", 0) + 2 * lick}
    chad(ink, PEN_LOG[0], PEN_LOG[1], pc)
    T.boil(key, 1.2 / z)
    pen_log_front(ink, PEN_LOG[0], PEN_LOG[1])
    if lean > 0.05:                          # its head comes over his shoulder, in front of him
        T.boil(key, 1.2 / z)
        c.save()
        c.clipRect(skia.Rect(470, -400, 1480, 1015))
        big_reindeer(ink, tc, lean, lick)
        c.restore()
    T.boil(key, 1.7 / z)
    gf(ink, GF_PEN[0], GF_PEN[1], P["gf"])
    T.boil(key, 0.0)
    pen_light(ink, t)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Breakup Season (Dec 15): a late-night diner booth

# Script: render_cutscene.EPISODES["chad_breakup"]. 1 am at a diner. The friend's girlfriend just texted "can we
# talk"; the chad, eating his fries, says Facebook breakups peak in the two weeks before Christmas (McCandless and
# Byron's chart of status updates). "Why?" "Nobody wants to bring you home." The big moment: on that line the OPEN
# sign behind the friend flickers and dies. Tag: his phone buzzes again; the chad slides his fries over to him.
EPISODES["toon_breakup"] = {
    "voice_from": "chad_breakup",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "breakup",
    "chars": ("friend", "chad"),
    "hook": "she texted 'can we talk'|in december",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.55, 0.35, 0.0, 0.6]],
    "beats": [
        {"who": "friend", "cam": "friend_open", "key": "talk",
         "friend": {"top": "hoodie", "arms": "phone", "brow": 0.9, "lid": 0.0, "look": (0.15, 0.7), "turn": 0.1,
                    "smile": -0.3},
         "chad": {"arms": "fries", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "December", "cap": "It's December 15th.",
         "chad": {"arms": "eat_fry", "turn": -0.4, "lean": 0.1}, "friend": {"arms": "phone_low", "look": (0.9, -0.1),
                                                                            "brow": 0.6}},
        {"who": "friend", "cam": "friend", "key": "So",
         "friend": {"arms": "phone_up", "brow": 0.7, "lid": 0.0, "look": (0.9, -0.1), "smile": -0.2},
         "chad": {"arms": "fries"}},
        {"who": "chad", "cam": "pull", "key": "Christmas", "cap": "Facebook breakups peak|the two weeks before|Christmas.",
         "chad": {"arms": "fry_point", "turn": -0.3, "lean": 0.1},
         "friend": {"arms": "phone_low", "brow": 0.8, "lid": 0.0, "look": (0.9, 0.0)}},
        {"who": "friend", "cam": "friend", "key": "Why",
         "friend": {"arms": "phone_low", "brow": 1.0, "lid": 0.1, "look": (0.9, -0.1), "smile": -0.35}},
        {"who": "chad", "cam": "home", "key": "home",
         "chad": {"arms": "fries", "turn": -0.35}, "friend": {"arms": "phone_low", "brow": 1.0, "lid": 0.3,
                                                              "look": (0.2, 0.6), "smile": -0.4},
         "sfx": [[_SWITCH, 0.95, 0.4, 0.0, 0.4]]},
        {"who": "friend", "cam": "friend", "key": "hear",
         "friend": {"arms": "phone_low", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.2}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "friend": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.6, "cam": "tag", "lead": 0.45,
         "friend": {"arms": "phone_buzz", "lid": 0.0, "brow": 1.0, "look": (0.15, 0.7), "smile": -0.4},
         "chad": {"arms": "slide", "turn": -0.4}},
    ],
    "tail": 0.15,
}

CAMS_BREAK = {"friend_open": ((310, 975, 1.75), (312, 967, 1.82)),
              "friend": ((300, 1040, 1.9), (302, 1032, 1.96)),
              "chad": ((800, 1040, 2.0), (802, 1032, 2.06)),
              "pull": ((790, 1040, 2.0), (540, 1000, 1.05)),
              "home": ((540, 960, 1.15), (500, 900, 1.38)),
              "chad_push": ((800, 1030, 1.9), (800, 990, 2.45)),
              "tag": ((540, 1020, 1.05), (520, 1040, 1.16))}


def _neon(ep, t):
    """The OPEN sign: steady, then on "Nobody wants to bring you home" it stutters and dies for good."""
    b = next(b for b in ep["beats"] if b.get("key") == "home")
    u = t - (b["t0"] + 0.55)
    if u < 0:
        return 1.0
    if u > 0.42:
        return 0.0
    return 1.0 if int(u / 0.07) % 2 == 0 else 0.15


def render_breakup(ep, t, f, tracks, surf):
    from toon_rooms import diner_booth, diner_table, diner_light
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["friend"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_BREAK, ("pull", "home", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    slide = 0.0 if su is None else max(0.0, min(1.0, (su - 0.5) / 0.6))
    on = _neon(ep, t)
    if not hasattr(render_breakup, "font"):
        render_breakup.font = common.font("Bricolage-800", 96)
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    diner_booth(ink, t, on, font=render_breakup.font)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_DESK[0], CHAD_DESK[1], P["chad"])
    T.boil(key, 1.7 / z)
    pf = dict(P["friend"])
    pf["t"] = t                                          # the buzz shakes every frame, not on twos
    friend(ink, FRIEND_DESK[0], FRIEND_DESK[1], pf)
    T.boil(key, 1.0 / z)
    diner_table(ink, t, slide)
    T.boil(key, 0.0)
    diner_light(ink, t, on)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Too Cold To Snow (Dec 15): a frosty driveway

# Script: render_cutscene.EPISODES["chad_toocold"]. 7 am, deep cold. Mom scrapes the frost off the windshield: "Well,
# at least it's too cold to snow." The chad, on the front steps in a t-shirt with his coffee: it's never too cold,
# only too dry, and most heavy snow falls at about 15 F or warmer (NSIDC). Through the scene grey clouds slide over
# the low sun. Tag (the big moment): the sun is gone, the light goes flat and cold, and it starts to snow. Mom looks
# up. He keeps scrolling.
EPISODES["toon_toocold"] = {
    "voice_from": "chad_toocold",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "toocold",
    "chars": ("mom", "chad"),
    "hook": "mom says it's|too cold to snow",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_WIND, 0.35, 0.12, 4.0, 2.4], [_CLOTH, 0.9, 0.3, 0.0, 0.5]],
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "cold",
         "mom": {"arms": "scrape", "turn": 0.45, "look": (0.8, 0.0), "brow": 0.3, "lid": 0.3, "smile": 0.3},
         "chad": {"arms": "mug", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "never",
         "chad": {"arms": "mug", "turn": -0.4, "lean": 0.15}, "mom": {"arms": "scrape", "look": (0.9, -0.1), "smile": 0.1}},
        {"who": "mom", "cam": "mom", "key": "who",
         "mom": {"arms": "scrape_hip", "brow": -0.4, "lid": 0.4, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "pull", "key": "dry",
         "chad": {"arms": "mug_shrug", "turn": -0.3, "lean": 0.1}, "mom": {"arms": "scrape_hip", "brow": 0.2, "lid": 0.2}},
        {"who": "chad", "cam": "two_shot", "key": "15", "cap": "Most big snows fall at|15 degrees or warmer.",
         "chad": {"arms": "mug", "turn": -0.4}, "mom": {"look": (0.9, 0.0), "brow": 0.7, "lid": 0.0}},
        {"who": "mom", "cam": "mom", "key": "hear",
         "mom": {"arms": "scrape_point", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "mug_scroll", "turn": -0.15},
         "mom": {"arms": "scrape_hip", "lid": 0.6, "brow": -0.3}},
        {"stunt": 3.0, "cam": "tag", "lead": 0.45,
         "mom": {"arms": "scrape_up", "lid": 0.0, "brow": 1.0, "look": (0.2, -0.9), "turn": 0.1, "smile": -0.2},
         "chad": {"arms": "mug_scroll", "turn": -0.15}},
    ],
    "tail": 0.15,
}

CAMS_COLD = {"mom_open": ((250, 960, 1.5), (256, 952, 1.56)),
             "mom": ((340, 880, 1.9), (342, 872, 1.96)),
             "chad": ((820, 900, 2.0), (822, 892, 2.06)),
             "pull": ((820, 900, 2.0), (540, 960, 1.0)),
             "two_shot": ((540, 960, 1.0), (545, 955, 1.05)),
             "chad_push": ((820, 890, 1.9), (820, 850, 2.45)),
             "tag": ((540, 960, 1.0), (540, 860, 0.9))}


def _breath(ink, t, track, x, y, sgn):
    """Breath fog: each frame the mouth was open in the last 0.8 s leaves a puff drifting out and up."""
    o = track[0]
    for k in range(1, 9):
        dt = k * 0.1
        f = int((t - dt) * FPS)
        if 0 <= f < len(o) and o[f] > 0.25:
            ink.fill(T.ellipse(x + sgn * (20 + 90 * dt), y - 50 * dt, 14 + 46 * dt, 10 + 30 * dt), "#ffffff",
                     a=0.22 * (1 - dt / 0.9), blur=6 + 10 * dt)


def render_toocold(ep, t, f, tracks, surf):
    from toon_rooms import driveway, frosty_car, driveway_light, CHAD_STEP, MOM_DW
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    beat0, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_COLD, ("pull", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    b3 = next(b for b in ep["beats"] if b.get("key") == "dry")
    b6 = next(b for b in ep["beats"] if b.get("key") == "reel")
    if su is None:
        cover = 0.6 * max(0.0, min(1.0, (t - b3["t0"]) / max(0.1, b6["t1"] - b3["t0"])))
        snow = 0.0
    else:
        cover = 0.6 + 0.4 * min(1.0, su / 0.6)
        snow = max(0.0, min(1.0, (su - 0.45) / 1.4))
    pm = dict(P["mom"])
    if beat0.get("key") == "cold":                     # she scrapes through her first line
        wl = pm.get("wL", (-270, -660))
        pm["wL"] = (wl[0] + 34 * math.sin(tc * 11), wl[1] + 12 * math.sin(tc * 11))
    cleared = min(1.0, 0.35 + t / 3.0)
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    driveway(ink, t, cover, 0.0)
    T.boil(key, 1.2 / z)
    frosty_car(ink, t, cleared)
    T.boil(key, 1.7 / z)
    pc = P["chad"]
    chad(ink, CHAD_STEP[0], CHAD_STEP[1], pc)
    T.boil(key, 1.7 / z)
    mom(ink, MOM_DW[0], MOM_DW[1], pm)
    T.boil(key, 0.0)
    _breath(ink, t, tracks["mom"], MOM_DW[0] + 40, MOM_DW[1] - 900, 1)
    _breath(ink, t, tracks["chad"], CHAD_STEP[0] - 40 + pc.get("lean", 0) * 18, CHAD_STEP[1] - 420, -1)
    if snow > 0:
        from toon_rooms import _snow
        _snow(ink, t, -500, -500, 1580, 2000, n=int(150 * snow), seed=31, size=(3, 7), speed=(70, 150), a=0.95)
    driveway_light(ink, t, cover)
    c.restore()
    overlay(ep, c, t, beat)



# ------------------------------------------------------------------ Itchy Sweater (Dec 18): an office holiday party

# Script: render_cutscene.EPISODES["chad_sweater"]. National Ugly Christmas Sweater Day (the third Friday of December).
# At the office party the friend, in a loud red sweater, scratches his neck: he's allergic to wool. The chad, seated at
# the party desk with a bag of chips: almost nobody is; fibres thicker than about 30 microns poke the skin, and thick
# polyester does it too (Zallmann et al., Acta Derm Venereol 2017). The big moment: on "polyester" the friend pulls out
# his collar tag and the camera pushes in on it: 100% ACRYLIC. Tag: he wins the contest (a 1ST rosette, confetti) and
# keeps scratching; the chad gets 2ND for a plain black tee.
EPISODES["toon_sweater"] = {
    "voice_from": "chad_sweater",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "sweater",
    "chars": ("friend", "chad"),
    "hook": "ugly sweater day|with the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.3, 0.35, 0.0, 0.6], [_SWITCH, 0.25, 0.25, 0.0, 0.3]],
    "beats": [
        {"who": "friend", "cam": "friend_open", "key": "allergic",
         "friend": {"top": "sweater", "arms": "scratch", "brow": 1.0, "lid": 0.2, "look": (0.3, 0.3), "turn": 0.1,
                    "smile": -0.45},
         "chad": {"arms": "chips", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "nobody",
         "chad": {"arms": "eat", "turn": -0.4, "lean": 0.1},
         "friend": {"top": "sweater", "arms": "scratch1", "look": (0.9, -0.1), "brow": 0.6}},
        {"who": "friend", "cam": "friend", "key": "itch",
         "friend": {"top": "sweater", "arms": "scratch", "brow": 1.0, "lid": 0.0, "look": (0.9, -0.1), "smile": -0.3},
         "chad": {"arms": "chips"}},
        {"who": "chad", "cam": "pull", "key": "30", "cap": "Fibers thicker than|30 microns|poke your skin.",
         "chad": {"arms": "two", "turn": -0.3, "lean": 0.1},
         "friend": {"top": "sweater", "arms": "scratch1", "brow": 0.8, "lid": 0.0, "look": (0.9, 0.0)}},
        {"who": "chad", "cam": "label", "key": "polyester",
         "chad": {"arms": "chips", "turn": -0.35},
         "friend": {"top": "sweater", "arms": "label", "brow": 1.0, "lid": 0.0, "look": (0.3, 0.9), "smile": -0.4},
         "sfx": [[_CLOTH, 0.05, 0.3, 0.0, 0.5]]},
        {"who": "friend", "cam": "friend", "key": "told",
         "friend": {"top": "sweater", "arms": "scratch1", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.2}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "friend": {"top": "sweater", "arms": "scratch1", "lid": 0.6, "brow": -0.3}},
        {"stunt": 2.8, "cam": "tag", "lead": 0.45,
         "friend": {"top": "sweater", "arms": "scratch", "lid": 0.1, "brow": 0.9, "look": (0.2, 0.6), "smile": 0.2},
         "chad": {"arms": "scroll", "turn": -0.15}},
    ],
    "tail": 0.15,
}

CAMS_SWEAT = {"friend_open": ((310, 985, 1.7), (312, 977, 1.77)),
              "friend": ((300, 1040, 1.9), (302, 1032, 1.96)),
              "chad": ((800, 1040, 2.0), (802, 1032, 2.06)),
              "pull": ((790, 1040, 2.0), (540, 1000, 1.05)),
              "label": ((360, 1120, 1.6), (345, 1180, 3.0)),
              "chad_push": ((800, 1030, 1.9), (800, 990, 2.45)),
              "tag": ((540, 1020, 1.05), (530, 1030, 1.14))}


def _confetti(ink, t, u):
    rng = np.random.default_rng(55)
    cols = ["#e8c04a", "#e84a4a", "#3a9a5a", "#6ad0ff", "#ffffff"]
    for i in range(90):
        x0 = rng.uniform(-200, 1280)
        sp = rng.uniform(260, 520)
        y = -200 + rng.uniform(-300, 0) + sp * u
        x = x0 + 30 * math.sin(u * rng.uniform(2, 5) + i)
        a = u * rng.uniform(3, 9) + i
        w, h = 14 * abs(math.cos(a)) + 3, 9
        ink.fill(T.poly([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]), cols[i % len(cols)], a=0.95)


def render_sweater(ep, t, f, tracks, surf):
    from toon_rooms import office_party, office_desk, office_light
    from toon_cast import rosette
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["friend"][0]) - 1)
    beat0, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_SWEAT, ("pull", "label", "chad_push", "tag"))
    su = _stunt_u(ep, t)
    if not hasattr(render_sweater, "font"):
        render_sweater.font = common.font("Bricolage-800", 40)
    pf = dict(P["friend"])
    pf["top"] = "sweater"
    if beat0.get("friend", {}).get("arms", "").startswith("scratch") or su is not None:
        for side, ph in (("L", 0.0), ("R", 1.7)):          # he never stops scratching
            w = pf.get("w" + side)
            if w and w[1] < -800:
                pf["w" + side] = (w[0] + 16 * math.sin(tc * 26 + ph), w[1] + 10 * math.sin(tc * 31 + ph))
    if su is not None:
        pf["first"] = min(1.0, max(0.0, (su - 0.25) / 0.2))
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    office_party(ink, t, font=render_sweater.font)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_DESK[0], CHAD_DESK[1], P["chad"])
    if su is not None and su > 0.55:
        T.boil(key, 0.0)
        rosette(ink, CHAD_DESK[0] + 70, CHAD_DESK[1] - 330, "2ND", color="#c9ccd2",
                s=0.8 * min(1.0, (su - 0.55) / 0.2))
    T.boil(key, 1.7 / z)
    friend(ink, FRIEND_DESK[0], FRIEND_DESK[1], pf)
    T.boil(key, 1.0 / z)
    office_desk(ink, t)
    T.boil(key, 0.0)
    if su is not None:
        _confetti(ink, t, su)
    office_light(ink, t)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ The Light Bill (Dec 18): the tree goes off

# Script: render_cutscene.EPISODES["chad_lightbill"]. A living room at night lit only by the tree's LED string. Mom
# yanks the plug ("Tree goes off") and the room drops to the cold blue of the snow outside: the light that moves. The
# chad, on the couch: 56 cents, for forty nights, twelve hours a day, LED lights, says the Energy Department. "When was
# this?" "Two thousand eight." (the honest year is the punchline: the DOE estimate on the archived Energy Savers page
# used 2008 prices). Tag, the big moment: she plugs it back in and the room comes back warm.
EPISODES["toon_lightbill"] = {
    "voice_from": "chad_lightbill",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "lightbill",
    "chars": ("mom", "chad"),
    "hook": "mom unplugging the tree|to save money",
    "off_after": 0.85,
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_SWITCH, 0.32, 0.5, 0.0, 0.4], [_CLOTH, 0.0, 0.3, 0.0, 0.5]],
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "costs",
         "mom": {"arms": "plug_in", "turn": -0.3, "look": (-0.6, 0.4), "brow": -0.3, "lid": 0.25, "smile": 0.1},
         "chad": {"arms": "rest", "turn": -0.5},
         "sfx": [[_SWITCH, 0.85, 0.5, 0.0, 0.4]]},
        {"who": "chad", "cam": "chad", "key": "56", "cap": "56 cents.",
         "chad": {"arms": "shrug", "turn": -0.4, "lean": 0.1},
         "mom": {"arms": "plug_up", "look": (0.9, -0.1), "brow": 0.2, "smile": 0.0}},
        {"who": "mom", "cam": "mom", "key": "tonight",
         "mom": {"arms": "plug_up", "brow": 0.6, "lid": 0.1, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "pull", "key": "LED", "cap": "For 40 nights.|12 hours a day.|LED lights.",
         "chad": {"arms": "chest", "turn": -0.3, "lean": 0.1},
         "mom": {"arms": "plug", "brow": 0.8, "lid": 0.0, "look": (0.9, 0.0)}},
        {"who": "mom", "cam": "mom", "key": "who",
         "mom": {"arms": "plug", "brow": -0.4, "lid": 0.4, "look": (0.9, -0.1), "smile": -0.15}},
        {"who": "chad", "cam": "chad", "key": "Energy",
         "chad": {"arms": "wave", "turn": -0.35}, "mom": {"arms": "plug", "lid": 0.3, "brow": 0.0}},
        {"who": "mom", "cam": "mom", "key": "When",
         "mom": {"arms": "plug_up", "lid": 0.55, "brow": -0.5, "look": (0.9, -0.1), "smile": -0.1}},
        {"who": "chad", "cam": "chad_push", "key": "2008", "chad": {"arms": "rest", "turn": -0.15},
         "mom": {"arms": "plug", "lid": 0.6, "brow": -0.3}},
        {"stunt": 2.8, "cam": "tag", "lead": 0.45,
         "mom": {"arms": "plug_in", "lid": 0.1, "brow": 0.3, "look": (-0.6, 0.2), "turn": -0.3, "smile": 0.25},
         "chad": {"arms": "scroll", "turn": -0.15}},
    ],
    "tail": 0.15,
}

CAMS_LB = {"mom_open": ((380, 1000, 1.45), (384, 992, 1.51)),
           "mom": ((520, 900, 1.9), (522, 892, 1.96)),
           "chad": ((960, 990, 2.0), (962, 982, 2.06)),
           "pull": ((960, 990, 2.0), (600, 1000, 1.0)),
           "chad_push": ((960, 990, 1.9), (960, 960, 2.45)),
           "tag": ((520, 1000, 0.9), (505, 990, 0.95))}


def _tree_lit(ep, t):
    b0 = ep["beats"][0]
    su = _stunt_u(ep, t)
    if su is not None:
        u = su - 0.32
        if u < 0:
            return 0.0
        return 1.0 if u > 0.3 or int(u / 0.06) % 2 == 0 else 0.3        # it sputters on
    return 1.0 if t < b0["t0"] + ep["off_after"] else 0.0


def render_lightbill(ep, t, f, tracks, surf):
    from toon_rooms import living_room, led_tree, lr_cord, living_light, MOM_LR, CHAD_LR, LR_OUTLET
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    beat0, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_LB, ("pull", "chad_push", "tag"))
    lit = _tree_lit(ep, t)
    pm = P["mom"]
    wl = pm.get("wL", (-80, -600))
    plugged = lit > 0
    plug = LR_OUTLET if plugged else (MOM_LR[0] + wl[0], MOM_LR[1] + wl[1])
    pm = dict(pm)
    if plugged:                                     # her hand is on the plug at the outlet
        pm["wL"] = (LR_OUTLET[0] - MOM_LR[0], LR_OUTLET[1] - MOM_LR[1] + 30)
        pm["hL"] = "fist"
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    living_room(ink, t, lit)
    led_tree(ink, t, lit)
    T.boil(key, 0.0)
    lr_cord(ink, plug, lit)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_LR[0], CHAD_LR[1], P["chad"])
    T.boil(key, 1.7 / z)
    mom(ink, MOM_LR[0], MOM_LR[1], pm)
    T.boil(key, 0.0)
    living_light(ink, t, lit, 1.0 if P["chad"].get("hL") == "phone" else 0.0)
    c.restore()
    overlay(ep, c, t, beat)

# ------------------------------------------------------------------ Bad Wrapping (Dec 19): the kitchen table

# Script: render_cutscene.EPISODES["chad_wrap"]. Wrapping day. His girlfriend stands over the thing he wrapped (brown tape,
# a shoelace, a hole through to the box) next to her own neat stack. The chad: people like a gift better sloppy, because
# nice wrapping gets your hopes up; it only works on friends (Rixom, Mas and Rixom 2019). Tag, the big moment: the lump
# gives up and bursts by itself, it's a WORLD'S OKAYEST GIRLFRIEND mug, and she loves it. The study holds.
_PRESENT = "344 Audio - Christmas Vol. 1/MAGMisc_Wrapping Paper, Opening Present 1_344 Audio_Christmas.wav"
EPISODES["toon_wrap"] = {
    "voice_from": "chad_wrap",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "wrap",
    "chars": ("gf", "chad"),
    "hook": "he wrapped|the presents",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_PRESENT, 0.42, 0.6, 0.0, 1.0], [_CLOTH, 1.2, 0.3, 0.0, 0.5]],
    "beats": [
        {"who": "gf", "cam": "gf_open", "key": "wrapped",
         "gf": {"top": "home", "arms": "aghast", "turn": -0.5, "look": (-0.6, 0.9), "brow": 1.0, "lid": 0.0, "smile": -0.5},
         "chad": {"arms": "rest", "turn": 0.5}},
        {"who": "chad", "cam": "chad", "key": "sloppy",
         "chad": {"arms": "shrug", "turn": 0.4, "lean": 0.1},
         "gf": {"arms": "one_palm", "look": (-0.9, 0.0), "brow": 0.5}},
        {"who": "gf", "cam": "gf", "key": "don't",
         "gf": {"arms": "cross", "brow": -0.5, "lid": 0.5, "look": (-0.9, 0.0), "smile": -0.3}, "chad": {"arms": "rest"}},
        {"who": "chad", "cam": "boxes", "key": "hopes", "cap": "There's a study.|Nice wrapping|gets your hopes up.",
         "chad": {"arms": "wave", "turn": 0.3}, "gf": {"look": (-0.4, 0.8), "lid": 0.25, "brow": 0.2}},
        {"who": "gf", "cam": "gf", "key": "boss",
         "gf": {"arms": "one_palm", "brow": 0.7, "lid": 0.2, "look": (-0.9, 0.0), "smile": 0.1}},
        {"who": "chad", "cam": "pull", "key": "friends", "chad": {"arms": "chest", "turn": 0.35, "lean": 0.1},
         "gf": {"arms": "cross", "lid": 0.4, "brow": 0.0}},
        {"who": "gf", "cam": "gf", "key": "told",
         "gf": {"arms": "cross", "lid": 0.55, "brow": -0.5, "look": (-0.9, 0.0), "smile": -0.2}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": 0.15},
         "gf": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 3.0, "cam": "tag", "lead": 0.45,
         "gf": {"arms": "one_palm", "lid": 0.0, "brow": 1.0, "look": (-0.6, 0.9), "turn": -0.4, "smile": 0.0},
         "chad": {"arms": "scroll", "turn": 0.15}},
    ],
    "tail": 0.15,
}

CHAD_KT = (280, 1470)
GF_KT = (800, 1990)
CAMS_WRAP = {"gf_open": ((735, 1120, 1.5), (722, 1126, 1.56)),
             "gf": ((780, 1120, 1.75), (778, 1116, 1.81)),
             "chad": ((285, 1040, 2.0), (283, 1032, 2.06)),
             "boxes": ((560, 1260, 1.75), (760, 1245, 1.75)),
             "pull": ((430, 1090, 1.3), (545, 1060, 1.03)),
             "chad_push": ((280, 1030, 1.9), (280, 990, 2.45)),
             "tag": ((640, 1130, 1.35), (665, 1140, 1.55))}


def render_wrap(ep, t, f, tracks, surf):
    from toon_rooms import kitchen, kitchen_table, kitchen_light, LUMP_AT
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["gf"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_WRAP, ("pull", "boxes", "chad_push", "tag"))
    su = _stunt_u(ep, tc)
    POP = 0.5                                              # seconds into the tag that the tape lets go
    pg = dict(P["gf"])
    lump, puff, mug = 1.0, 0.0, 0.0
    if su is not None:
        puff = max(0.0, min(1.0, su / POP)) * (0.6 + 0.4 * math.sin(su * 60))
        if su >= POP:
            lump, mug = 0.0, max(0.05, T.back((su - POP) / 0.25))
        if su >= POP + 0.75:                               # she reads it, and she loves it
            g, k = GEST_GF["cheeks"], T.back((su - POP - 0.75) / 0.25)
            for side in "LR":
                w = pg["w" + side]
                pg["w" + side] = (lerp(w[0], g[side][0], k), lerp(w[1], g[side][1], k))
                pg["h" + side] = "fist"
            pg.update({"smile": 2.2 * k, "lid": 0.3, "brow": 1.2, "open": 0.75 * min(1.0, max(0.0, k)), "round": 0.0, "head_dy": -7 * abs(math.sin(su * 9)),
                       "tilt": 7 * k, "lean": -0.5 * k})
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    kitchen(ink, t)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_KT[0], CHAD_KT[1], P["chad"])
    T.boil(key, 1.7 / z)
    gf(ink, GF_KT[0], GF_KT[1], pg)
    T.boil(key, 1.0 / z)
    kitchen_table(ink, t, lump, puff, mug)
    T.boil(key, 0.0)
    if su is not None and su >= POP:                       # wrapping paper and tape in the air
        rng = np.random.default_rng(31)
        u = su - POP
        for i in range(46):
            an, sp, spin, r = rng.uniform(math.pi * 1.05, math.pi * 1.95), rng.uniform(420, 1250), rng.uniform(3, 10), rng.uniform(12, 34)
            x = LUMP_AT[0] + math.cos(an) * sp * u * math.exp(-0.5 * u)
            y = LUMP_AT[1] - 90 + math.sin(an) * sp * u * math.exp(-0.5 * u) + 720 * u * u
            if y > LUMP_AT[1] + 260:
                continue
            w = r * (0.35 + 0.65 * abs(math.cos(u * spin + i)))
            ink.part(T.poly([(x - w, y - r * 0.5), (x + w * 0.5, y - r * 0.7), (x + w, y + r * 0.4), (x - w * 0.4, y + r * 0.6)]),
                     ["#cf3a3a", "#f6ece0", "#cf3a3a", "#c9a066"][i % 4], k=0.5, shade=0.08)
    kitchen_light(ink, t)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Airport Gravy (Dec 19): the security line

# Script: render_cutscene.EPISODES["chad_gravy"]. Mom hugs a quart jar of gravy at the checkpoint while a blue glove reaches
# in for it. Gravy over 3.4 oz can't go in a carry-on; pie can (tsa.gov), and TSA's food test is spill, spread, spray,
# pump or pour. The pie shows up orange on the X-ray monitor: OK. Tag, the big moment: she drinks the gravy.
_GULP = "Cinematic Sound Design - Cartoon & Animation Vol 2/Cartoon Bubbles Short.wav"
EPISODES["toon_gravy"] = {
    "voice_from": "chad_gravy",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "gravy",
    "chars": ("mom", "chad"),
    "hook": "flying home|with mom's food",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_CLOTH, 0.05, 0.35, 0.0, 0.5]] + [[_GULP, 0.5 + 0.455 * k, 0.3, 0.0, 0.4] for k in range(6)],
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "gravy",
         "mom": {"arms": "jar_hug", "turn": -0.4, "look": (-0.9, 0.2), "brow": 0.9, "lid": 0.0, "smile": -0.5},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "liquid",
         "chad": {"arms": "rest", "turn": -0.4, "lean": 0.1},
         "mom": {"look": (0.9, 0.0), "turn": 0.3, "brow": 0.2}},
        {"who": "mom", "cam": "mom", "key": "side",
         "mom": {"arms": "jar_up", "turn": 0.3, "brow": -0.6, "lid": 0.25, "look": (0.9, 0.0), "smile": -0.2}},
        {"who": "chad", "cam": "pull", "key": "liquid", "cap": "If you can spill it,|spread it or pour it,|it's a liquid.",
         "chad": {"arms": "wave", "turn": -0.3, "lean": 0.1}, "mom": {"arms": "jar_hug", "lid": 0.3, "brow": 0.3}},
        {"who": "mom", "cam": "mom", "key": "pie",
         "mom": {"arms": "jar_point", "brow": 1.0, "lid": 0.0, "look": (0.7, 0.6), "smile": -0.4}},
        {"who": "chad", "cam": "scan", "key": "solid", "cap": "Pie's fine.|Pie's a solid.",
         "chad": {"arms": "shrug", "turn": -0.3}, "mom": {"arms": "jar_hug", "look": (0.8, -0.6)}},
        {"who": "mom", "cam": "mom", "key": "told",
         "mom": {"arms": "jar_hug", "lid": 0.55, "brow": -0.5, "look": (0.9, 0.0), "smile": -0.15}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "mom": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 3.3, "cam": "tag", "lead": 0.45,
         "mom": {"arms": "chug", "lid": 0.9, "brow": 0.2, "look": (0.0, -0.4), "turn": 0.0, "smile": 0.0},
         "chad": {"arms": "rest", "turn": -0.7}},
    ],
    "tail": 0.15,
}

MOM_SEC = (300, 1990)
CHAD_SEC = (850, 1510)
CAMS_GRAVY = {"mom_open": ((240, 1080, 1.6), (242, 1072, 1.66)),
              "mom": ((330, 1060, 1.8), (332, 1052, 1.86)),
              "chad": ((845, 1080, 2.0), (843, 1072, 2.06)),
              "pull": ((835, 1080, 2.0), (545, 1000, 1.05)),
              "scan": ((560, 720, 1.5), (548, 690, 2.5)),
              "chad_push": ((850, 1070, 1.9), (850, 1030, 2.45)),
              "tag": ((430, 1060, 1.5), (400, 1050, 1.72))}


def render_gravy(ep, t, f, tracks, surf):
    from toon_rooms import security_hall, belt_front, security_light, gravy_jar, gloved_hand
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_GRAVY, ("pull", "scan", "chad_push", "tag"))
    su = _stunt_u(ep, tc)
    tag0 = next(b for b in ep["beats"] if "stunt" in b)["t0"]
    scan = "pie" if beat["cam"] == "scan" else "bags"
    pm = dict(P["mom"])
    if su is not None:
        gulp = 0.5 + 0.5 * math.sin(su * 2 * math.pi * 2.2)
        pm.update({"tilt": -9 * min(1.0, su / 0.3), "head_dy": -6 * gulp, "open": 0.3, "round": 0.8, "hR": "fist"})
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    security_hall(ink, t, scan)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_SEC[0], CHAD_SEC[1], P["chad"])
    T.boil(key, 1.7 / z)
    mom(ink, MOM_SEC[0], MOM_SEC[1], pm)
    T.boil(key, 0.0)
    if su is not None:
        k = T.back(min(1.0, su / 0.3))
        level = max(0.04, 0.86 - 0.34 * max(0.0, su - 0.3))
        gravy_jar(ink, MOM_SEC[0] + 14, MOM_SEC[1] - 906 + pm["head_dy"], 1.0, -118 * k, level=level, lid=False)
        hand(ink, MOM_SEC[0] + 112, MOM_SEC[1] - 862 + pm["head_dy"], -80, "fist", SKIN_M, 1)      # closed under the jar
    if t < ep["beats"][1]["s0"]:                            # the glove comes in for it
        gloved_hand(ink, 70 + 70 * ease(min(1.0, t / 0.5)) + 8 * math.sin(tc * 9), 1240)
    T.boil(key, 1.0 / z)
    belt_front(ink, t, pie_t=tag0 + 1.2)
    T.boil(key, 0.0)
    security_light(ink, t, scan)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Grandma's Tinsel (Dec 23): the attic

# Script: render_cutscene.EPISODES["chad_tinsel"]. Mom lifts a fistful of 1965 tinsel out of the XMAS box under a bare
# bulb she bumped on the way up, so it swings the whole scene. The chad: back then it could be lead, before that real
# silver (Wikipedia, Tinsel: silver strands from Nuremberg around 1610; lead foil for decades; makers stopped lead
# tinsel after Jan 1 1972 at the FDA's urging, not a ban). The big moment: on "lead" the bulb stops dead and the camera
# lands on her. Tag: she lowers it back into the box at arm's length and the flaps fold shut in a puff of dust.
_RUSTLE = "344 Audio - Christmas Vol. 1/MAGMisc_Wrapping Paper, Opening Present 1_344 Audio_Christmas.wav"
EPISODES["toon_tinsel"] = {
    "voice_from": "chad_tinsel",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "tinsel",
    "chars": ("mom", "chad"),
    "hook": "mom found|grandma's tinsel",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_RUSTLE, 0.15, 0.35, 0.0, 0.8], [_CLOTH, 1.55, 0.45, 0.0, 0.5], [_RUSTLE, 1.65, 0.3, 1.2, 0.5]],
    "beats": [
        {"who": "mom", "cam": "mom_open", "key": "tinsel",
         "mom": {"arms": "tinsel_up", "turn": 0.3, "look": (0.5, -0.6), "brow": 0.6, "lid": 0.15, "smile": 0.7},
         "chad": {"arms": "rest", "turn": -0.5}},
        {"who": "chad", "cam": "chad", "key": "dog",
         "chad": {"arms": "rest", "turn": -0.4, "lean": 0.1},
         "mom": {"arms": "tinsel_fond", "look": (0.9, 0.0), "smile": 0.4}},
        {"who": "mom", "cam": "mom", "key": "tinsel",
         "mom": {"arms": "tinsel_flat", "turn": 0.4, "brow": -0.3, "lid": 0.45, "look": (0.9, 0.0), "smile": 0.0}},
        {"who": "chad", "cam": "lead", "key": "lead",
         "chad": {"arms": "shrug", "turn": -0.3}, "mom": {"arms": "tinsel_freeze", "lid": 0.0, "brow": 1.0, "look": (0.3, -0.7),
                                                         "smile": -0.6}},
        {"who": "chad", "cam": "pull", "key": "silver",
         "chad": {"arms": "wave", "turn": -0.3, "lean": 0.1}, "mom": {"arms": "tinsel_out", "brow": 0.9, "look": (0.9, -0.3)}},
        {"who": "mom", "cam": "mom", "key": "told",
         "mom": {"arms": "tinsel_out", "lid": 0.55, "brow": -0.5, "look": (0.9, 0.0), "smile": -0.2}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "scroll", "turn": -0.15},
         "mom": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.8, "cam": "tag", "lead": 0.45,
         "mom": {"arms": "tinsel_out", "lid": 0.3, "brow": 0.6, "look": (0.6, 0.8), "turn": 0.2, "smile": -0.5},
         "chad": {"arms": "scroll", "turn": -0.4}},
    ],
    "tail": 0.15,
}

MOM_ATT = (300, 1990)
CHAD_ATT = (880, 1510)
CAMS_TINSEL = {"mom_open": ((380, 1000, 1.6), (382, 992, 1.66)),
               "mom": ((330, 1050, 1.8), (332, 1042, 1.86)),
               "chad": ((870, 1080, 2.0), (868, 1072, 2.06)),
               "lead": ((380, 1040, 1.6), (330, 990, 2.35)),
               "pull": ((420, 1030, 1.9), (560, 960, 1.05)),
               "chad_push": ((880, 1070, 1.9), (880, 1030, 2.45)),
               "tag": ((420, 1120, 1.45), (380, 1160, 1.6))}


def render_tinsel(ep, t, f, tracks, surf):
    from toon_rooms import attic, attic_front, attic_light
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["mom"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_TINSEL, ("lead", "pull", "chad_push", "tag"))
    lead = next(b for b in ep["beats"] if b.get("cam") == "lead")
    # the bulb swings until "lead", then stops dead (a fast damp) and stays still
    swing = 1.0 if t < lead["t0"] else max(0.0, 1.0 - (t - lead["t0"]) / 0.25)
    su = _stunt_u(ep, tc)
    pm = dict(P["mom"])
    flaps, puff = 0.0, 0.0
    if su is not None:                                     # lower it back in at arm's length, then the flaps
        k = ease(min(1.0, su / 1.2))
        wx, wy = pm["wR"]
        pm["wR"] = (lerp(wx, 150, k), lerp(wy, -560, k))   # down into the box, out of sight
        if su > 1.3:
            flaps = T.back(min(1.0, (su - 1.3) / 0.3))
            pm["wR"], pm["hR"] = (180, -700), "fist"
            pm["wL"] = (lerp(-220, -120, flaps), lerp(-760, -700, flaps))
        if su > 1.55:
            puff = min(1.0, (su - 1.55) / 0.9)
        if su > 1.9:                                       # hands flat on the shut box, a look at him
            k2 = ease(min(1.0, (su - 1.9) / 0.3))
            pm["wL"] = (lerp(pm["wL"][0], -130, k2), lerp(pm["wL"][1], -690, k2))
            pm["wR"] = (lerp(180, 130, k2), -690)
            pm.update({"lid": 0.45, "brow": -0.4, "look": (0.9, 0.0), "smile": -0.3, "turn": 0.4})
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    attic(ink, t, swing)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_ATT[0], CHAD_ATT[1], P["chad"])
    T.boil(key, 1.7 / z)
    mom(ink, MOM_ATT[0], MOM_ATT[1], pm)
    T.boil(key, 1.0 / z)
    attic_front(ink, t, flaps, puff)
    T.boil(key, 0.0)
    attic_light(ink, t, swing)
    c.restore()
    overlay(ep, c, t, beat)


# ------------------------------------------------------------------ Jingle Bells In Space (Dec 23): holiday traffic

# Script: render_cutscene.EPISODES["chad_jingle"]. Dusk, a dead stop on the highway, seen from the hood: she sings along,
# brake lights ahead pulse red on their faces. The chad: first song played in space, Gemini 6A in December 1965, a
# harmonica and bells (Air and Space Museum; Mental Floss), after they told Houston they'd spotted Santa. The big
# moment: on "Santa" every brake light ahead goes out and the car lurches forward. Tag: she shakes a strap of sleigh
# bells at him from the gift bag while the traffic finally rolls.
_SLEIGH = "344 Audio - Christmas Vol. 1/MAGMisc_Sleigh Movement, Pulling_344 Audio_Christmas.wav"
_CABIN = "InMotionAudio - Car Interior Driving Ambience/VEHCar_TownDrivingAmbience06_InMotionAudio_CarInteriorDrivingAmbience.wav"
EPISODES["toon_jingle"] = {
    "voice_from": "chad_jingle",
    "take": "scene_s3-pro.wav",
    "turn_gap": 0.3,
    "render": "jingle",
    "chars": ("gf", "chad"),
    "hook": "holiday traffic|with the reel guy",
    "music": "calisthenics", "music_gain": 0.045, "music_duck": 0.45,
    "stunt_sfx": [[_SLEIGH, 0.25, 0.4, 0.0, 2.4]],
    "beats": [
        {"who": "gf", "cam": "gf_open", "key": "jingle",
         "gf": {"arms": "sing", "turn": 0.2, "look": (0.0, -0.3), "lid": 0.85, "brow": 0.5, "smile": 0.9},
         "chad": {"arms": "wheel", "turn": -0.2}},
        {"who": "chad", "cam": "chad", "key": "space",
         "chad": {"arms": "wheel", "turn": -0.4, "lean": 0.1},
         "gf": {"arms": "sing", "look": (0.9, 0.0), "lid": 0.2, "smile": 0.3}},
        {"who": "gf", "cam": "gf", "key": "wasn't",
         "gf": {"arms": "cross", "turn": 0.4, "brow": -0.4, "lid": 0.45, "look": (0.9, 0.0), "smile": -0.2}},
        {"who": "chad", "cam": "pull", "key": "harmonica",
         "cap": "1965. Two astronauts.|A harmonica|and bells.",
         "chad": {"arms": "wheel_one", "turn": -0.3}, "gf": {"arms": "cross", "lid": 0.3, "brow": 0.3}},
        {"who": "chad", "cam": "santa", "key": "Santa",
         "chad": {"arms": "wheel", "turn": -0.2, "lean": 0.1}, "gf": {"arms": "one_palm", "brow": 1.0, "lid": 0.0, "look": (0.9, -0.2),
                                                                     "smile": -0.4}},
        {"who": "gf", "cam": "gf", "key": "told",
         "gf": {"arms": "cross", "lid": 0.55, "brow": -0.5, "look": (0.9, 0.0), "smile": -0.15}},
        {"who": "chad", "cam": "chad_push", "key": "reel", "chad": {"arms": "wheel_shrug", "turn": -0.15},
         "gf": {"lid": 0.6, "brow": -0.3}},
        {"stunt": 2.6, "cam": "tag", "lead": 0.45,
         "gf": {"arms": "bells", "lid": 0.2, "brow": 0.6, "look": (0.9, 0.0), "turn": 0.3, "smile": 1.0},
         "chad": {"arms": "wheel", "turn": -0.6, "lid": 0.5}},
    ],
    "tail": 0.15,
}

GF_CAR = (330, 1990)
CHAD_CAR = (860, 1510)
CAMS_JINGLE = {"gf_open": ((360, 1040, 1.65), (362, 1032, 1.71)),
               "gf": ((340, 1060, 1.8), (342, 1052, 1.86)),
               "chad": ((850, 1080, 2.0), (848, 1072, 2.06)),
               "pull": ((560, 1080, 1.25), (560, 1060, 1.1)),
               "santa": ((560, 1060, 1.1), (560, 1030, 1.4)),
               "chad_push": ((860, 1070, 1.9), (860, 1030, 2.45)),
               "tag": ((560, 1070, 1.15), (540, 1060, 1.25))}


def render_jingle(ep, t, f, tracks, surf):
    from toon_rooms import car_inside, car_front, car_light, brake_red
    tc = math.floor(t * TWOS + 1e-6) / TWOS
    fc = min(int(round(tc * FPS)), len(tracks["gf"][0]) - 1)
    _, P = generic_state(ep, tc, fc, tracks)
    beat, (cx, cy, z) = _camera(ep, t, CAMS_JINGLE, ("pull", "santa", "chad_push", "tag"))
    go = next(b for b in ep["beats"] if b.get("cam") == "santa")
    go_t = next(w[1] for w in go["words"] if "santa" in w[0].lower())      # the lights die on the word itself
    red = brake_red(t, go_t)
    du = t - go_t
    roll = max(0.0, du) * 260 * min(1.0, max(0.0, du) / 0.6)              # the traffic behind slides once we move
    pg, pc = dict(P["gf"]), dict(P["chad"])
    if 0 <= du < 0.5:                                                      # the lurch: everyone rocks back
        k = math.sin(du / 0.5 * math.pi) * math.exp(-du * 3)
        cy += 22 * k
        pg["head_dy"] = pg.get("head_dy", 0) + 18 * k
        pc["head_dy"] = pc.get("head_dy", 0) + 18 * k
    if beat is ep["beats"][0]:                                             # she conducts to her own singing
        sw = math.sin(tc * 2 * math.pi * 1.1)
        pg["wR"] = (pg["wR"][0] + 30 * sw, pg["wR"][1] - 40 * abs(sw))
        pg["tilt"] = pg.get("tilt", 0) + 6 * sw
    su = _stunt_u(ep, tc)
    if su is not None:                                                     # the bells, shaken at him
        sh = math.sin(su * 2 * math.pi * 3.2)
        pg["wR"] = (pg["wR"][0] + 26 * sh, pg["wR"][1] + 14 * abs(sh))
    c, ink = _begin(surf, cx, cy, z)
    key = int(tc * TWOS) % 3
    T.boil(key, 0.9 / z)
    car_inside(ink, t, roll)
    T.boil(key, 1.7 / z)
    chad(ink, CHAD_CAR[0], CHAD_CAR[1], pc)
    T.boil(key, 1.7 / z)
    gf(ink, GF_CAR[0], GF_CAR[1], pg)
    T.boil(key, 1.0 / z)
    car_front(ink, t)
    T.boil(key, 0.0)
    car_light(ink, t, red)
    c.restore()
    overlay(ep, c, t, beat)


def main():
    name = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "video"
    ep = EPISODES[name]
    x, duration = build_timeline(ep, name)
    tracks = make_tracks(ep, x, duration)
    rf = globals()["render_" + ep["render"]] if ep.get("render") else render_frame
    out_dir = os.path.join(HERE, "out", name)
    surf = T.surface()
    if mode == "stills":
        from PIL import Image
        for i, b in enumerate(ep["beats"]):
            t = (b["s0"] + b["s1"]) / 2 if "stunt" in b else (b["t0"] + b["t1"]) / 2
            rf(ep, t, int(t * FPS), tracks, surf)
            Image.fromarray(T.grade(T.to_array(surf))).save(os.path.join(out_dir, f"beat{i}.png"))
        print("stills in", out_dir)
        return
    if mode in ("at", "stunt"):                    # frames at given times, or through the stunt
        from PIL import Image
        if mode == "stunt":
            st = next(b for b in ep["beats"] if "stunt" in b)
            times = [st["t0"] + d for d in (0.1, 0.2, 0.28, 0.34, 0.4, 0.5, 0.7, 1.1)]
        else:
            times = [float(a) for a in sys.argv[3:]]
        for t in times:
            rf(ep, t, int(t * FPS), tracks, surf)
            Image.fromarray(T.grade(T.to_array(surf))).save(os.path.join(out_dir, f"at_{t:.2f}.png"))
        print("frames at", [round(t, 2) for t in times], "in", out_dir)
        return
    wav = os.path.join(out_dir, f"{name}.wav")
    common.master_wav(mix(ep, x, duration), wav, duration)
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{T.W}x{T.H}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "17",
           "-threads", "4", "-x264-params", "rc-lookahead=20",     # Dec 7: ~1 GB less; the laptop's commit limit is tight
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", mp4]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(duration * FPS)
    for f in range(n):
        rf(ep, f / FPS, f, tracks, surf)
        enc.stdin.write(T.grade(T.to_array(surf)).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"{mp4}  {duration:.1f} s, {n} frames")


if __name__ == "__main__":
    main()
