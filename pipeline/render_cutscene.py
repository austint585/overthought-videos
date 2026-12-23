"""Game-cutscene episodes (the @zeromrrclub look, built in code from Nov 24): MakeHuman characters at a patio table,
each with their own Drama 3 voice, talking mouths from the audio, heads that follow whoever speaks, camera cuts on
lines, and the pixel UI from cutscene_ui.py on top (stat tags over heads, outlined captions, hook text).

python render_cutscene.py <episode> times          voice the lines, print the timeline (no Blender)
python render_cutscene.py <episode> preview t1,t2  render those moments with the overlay into preview/
python render_cutscene.py <episode>                full render -> out/<slug>/<slug>.mp4
python render_cutscene.py <episode> encode         redo the overlay, sound and MP4 from the frames on disk

An episode is a dict in EPISODES: cast (who sits where, which voice), a frame-0 hook, and beats. A beat is a line
({"who", "say", "cam", "tag", "punch", "faces", "to"}) or a pause ({"pause": seconds, "cam", "faces"}).
"say" keeps Drama 3's [acting notes]; captions drop them. cam: "wide", "single", "close" (on the speaker unless
"on" names someone), "two" or "group" with "on": [a, b, ...]. tag: [label, value, color] or [label, value, color,
[extra, color]] pops over the speaker as the line starts. Any beat can also carry:
  look    {"name": "down" | "cam" | other name}: who looks where from this beat on (phones: "down")
  drops   [[name, "$0"], ...]: those tags tick to the new value one after another, 0.45 s apart
  insert  "lock" with "lock": {...cutscene_ui.lock_screen args}: a full-frame phone screen over the whole beat
  sfx     [[path under the Sonniss folder, offset s, gain], ...]
"""
import json, math, os, random, re, subprocess, sys
import numpy as np
import skia
import common
from common import ROOT, W, H, SR, new_track, add, save_wav
import kit3d
import cutscene_ui as UI
import sfx

FPS = 30
VOICE_DIR = os.path.join(ROOT, "out", "voice_tests")
REF_TEXT = ("Okay, so here's the thing nobody tells you about the stuff in your kitchen. "
            "Every single appliance is quietly doing something wild, and I'm going to show you exactly what.")
COLORS = {"green": UI.GREEN, "red": UI.RED, "yellow": UI.YELLOW, "white": UI.WHITE, "orange": UI.ORANGE}
# Music beds. "zeromrr" is the @zeromrrclub reel's own background track (Austin, Nov 24: "we need that background
# audio they use"), split from its dialogue with Demucs and cut to a seamless 4.67 s loop (1.02 to 5.69 s of their
# mix, before any of their sound effects). Source unidentified ("Original audio - zeromrrclub"), so assume it is
# copyrighted: it lives in out/ (gitignored) and is never committed to this public repo.
MUSIC = {"zeromrr": os.path.join(ROOT, "out", "ref", "zeromrr", "bed_loop.wav"),
         # Dec 1: the @calisthenics_arc_ reel's own bed (Austin's Nov 27 DM: "use one of the ones i've sent you";
         # the zeromrr bed "has the dings attached to it"). Demucs split, a 12-beat loop (4.02 to 8.59 s of their
         # mix, clear of their stunt effects). Same caveat: assume copyrighted, out/ only, never committed.
         "calisthenics": os.path.join(ROOT, "out", "ref", "calisthenics", "bed_loop.wav")}

EPISODES = {
    # 7 s look test (Nov 24): our own lines, never posted. The chad is the main character.
    "cutscene_test": {
        "cast": [{"name": "suit", "x": -0.6, "rot": -12, "arms": "crossed", "voice": "am_onyx"},
                 {"name": "chad", "x": 0.0, "rot": 0, "arms": "table", "voice": "am_michael"},
                 {"name": "overalls", "x": 0.6, "rot": 12, "arms": "table", "voice": "am_eric"}],
        "hook": "POV: the group chat finally meets up",
        "music": "zeromrr",
        "beats": [
            {"who": "suit", "say": "[smug, slow, pleased with himself] Finance. Two-forty.", "cam": "wide",
             "tag": ["FINANCE", "$240K", "green"], "faces": {"suit": "smug"}, "to": "chad"},
            {"who": "overalls", "say": "[calm, unbothered] Plumber. I'm off at two.", "cam": "single",
             "tag": ["PLUMBER", "OFF AT 2", "green"], "faces": {"overalls": "smug"}, "to": "chad"},
            {"who": "chad", "say": "[relaxed, warm, completely sure of himself] I don't work. Look at my hair.",
             "cam": "close", "tag": ["UNEMPLOYED", "AURA oo", "yellow"], "punch": True,
             "faces": {"chad": "smirk"}, "to": "suit"},
            {"pause": 1.3, "cam": "wide", "faces": {"suit": "shock", "overalls": "laugh", "chad": "smirk"}},
        ],
    },
}


RING = ["CB_Sounddesign - Applicable Sounds - Organic UI and Building Games SFX/"
        "UIMisc_Xylophone Ringtone 2_CB Sounddesign_APPlicable Sounds.wav"]
LAUGH = "Epic Stock Media - AAA Game Character Police Officer/VOXLaff_Police Officer Laugh Vocal Male 1.wav"

# Episode 1 with the chad (Nov 24, Austin: "get something that looks better then post stuff with him"). A remake of
# the @zeromrrclub reel he DMed (https://www.instagram.com/p/Df5RJMCNUlO/): same beats in the same order (a tease,
# three job-and-salary flexes, "you?", the hero's zero, a laugh, the phones, every tag to $0, the hero's offer, one
# friend's follow-up that shows he's in), our own words. Our twist: the plumber's phone stays quiet and his tag stays.
EPISODES["chad_couch"] = {
    "cast": [{"name": "jacket", "x": -0.75, "rot": -14, "arms": "table", "voice": "am_liam"},
             {"name": "suit", "x": -0.25, "rot": -5, "arms": "crossed", "voice": "am_onyx"},
             {"name": "chad", "x": 0.25, "rot": 5, "arms": "table", "voice": "am_michael"},
             {"name": "overalls", "x": 0.75, "rot": 14, "arms": "table", "voice": "am_eric"}],
    "hook": "POV: her friends brought their boyfriends",
    "music": "zeromrr",
    "beats": [
        {"who": "jacket", "say": "[friendly but condescending, a little smirk] So you're the one who's between things.",
         "cam": "group", "on": ["jacket", "suit", "chad"], "to": "chad", "faces": {"jacket": "smug"}},   # faces big at frame 0 (patrol)
        {"who": "suit", "say": "[smug, slow, pleased with himself] Finance. Two-forty.", "cam": "wide",
         "tag": ["FINANCE", "$240K", "green"], "faces": {"suit": "smug"}, "to": "chad"},
        {"who": "jacket", "say": "[casual, proud] Big tech. Three-ten.", "cam": "wide",
         "tag": ["BIG TECH", "$310K", "green"], "to": "chad"},
        {"who": "overalls", "say": "[calm, unbothered] Plumber. One-eighty. Cash.", "cam": "wide",
         "tag": ["PLUMBER", "$180K", "green"], "faces": {"overalls": "smug"}, "to": "chad"},
        {"who": "suit", "say": "[leaning in, smug] You?", "cam": "single", "on": "chad", "to": "chad"},
        {"who": "chad", "say": "[relaxed, warm, completely sure of himself] I don't work.", "cam": "close",
         "tag": ["UNEMPLOYED", "$0", "green", ["HAIR S+", "yellow"]], "to": "suit"},   # not their AURA bit
        {"pause": 1.5, "cam": "wide", "faces": {"jacket": "laugh", "suit": "laugh", "overalls": "laugh"},
         "sfx": [[LAUGH, 0.05, 0.5, 0.0, 1.6, 0.94], [LAUGH, 0.2, 0.4, 0.0, 1.4, 1.08]]},
        {"pause": 0.8, "cam": "wide", "look": {"jacket": "down", "suit": "down"},
         "faces": {"jacket": "neutral", "suit": "neutral"}, "sfx": [[RING[0], 0.0, 0.45, 0.0, 1.2]]},
        {"pause": 2.0, "insert": "lock",
         "lock": {"clock": "4:12", "day": "TUESDAY", "app": "HR", "sub": "Human Resources",
                  "title": "Your role has been eliminated", "body": "Please return your laptop"}},
        {"pause": 1.6, "cam": "wide", "drops": [["suit", "$0"], ["jacket", "$0"]],
         "faces": {"suit": "shock", "jacket": "shock", "overalls": "smug", "chad": "smirk"},
         "look": {"suit": "chad", "jacket": "chad", "overalls": "chad"}},
        {"who": "chad", "say": "[warm, generous, completely calm] Couch pulls out.", "cam": "close", "punch": True,
         "to": "suit"},
        {"who": "jacket", "say": "[quiet, dead serious] Is there room for a second monitor?", "cam": "single",
         "to": "chad", "faces": {"jacket": "neutral"}},
    ],
}


# Episode 2 with the chad (Nov 24, for Thanksgiving week): the "reel educated" bit from Austin's idea ("Instagram
# educated", see research_notes/2026-11-24_Series_And_Shirt_Concept.md). The fact is true and sourced in
# ops/episodes/2026-11-24-chad-tryptophan.md: turkey's tryptophan is about the same as chicken or beef (Harvard Health),
# and the after-dinner drowsiness comes from the big meal, the carbs and the alcohol (Harvard Health, Scientific
# American, Texas A&M).
EPISODES["chad_tryptophan"] = {
    "cast": EPISODES["chad_couch"]["cast"],
    "props": "friendsgiving",
    "hook": "POV: Friendsgiving with the guy who learned everything from reels",
    "music": "zeromrr",
    "beats": [
        {"who": "suit", "say": "[stuffed, tired, quick] Turkey's kicking in. I'm done.",
         "cam": "group", "on": ["jacket", "suit", "chad"], "tag": ["MBA", "$140K", "green"], "to": "jacket"},
        {"who": "jacket", "say": "[smug know-it-all, explaining slowly] Tryptophan. Turkey's loaded with it.",
         "cam": "wide", "tag": ["PRE-MED", "YEAR 3", "green"], "faces": {"jacket": "smug"}, "to": "suit"},
        {"who": "chad", "say": "[calm, casual, barely interested] That's a myth.", "cam": "close",
         "tag": ["EDUCATION", "REELS", "white"], "to": "jacket"},
        {"pause": 1.4, "cam": "wide", "faces": {"jacket": "laugh", "suit": "laugh", "overalls": "laugh"},
         "sfx": [[LAUGH, 0.05, 0.5, 0.0, 1.5, 0.94], [LAUGH, 0.2, 0.4, 0.0, 1.3, 1.08]]},
        {"who": "jacket", "say": "[still laughing, condescending] Okay. Let me just check.", "cam": "single",
         "look": {"jacket": "down"}, "faces": {"jacket": "smug"}},
        {"pause": 3.0, "insert": "search",
         "search": {"query": "does turkey make you sleepy", "source": "HARVARD HEALTH",
                    "title": "Turkey's tryptophan is about the same as chicken or beef",
                    "body": "The nap? Digesting a big meal."}},
        {"pause": 1.5, "cam": "wide", "drops": [["jacket", "WRONG"], ["chad", "REELS", "yellow"]],
         "faces": {"jacket": "shock", "suit": "shock", "overalls": "laugh", "chad": "smirk"},
         "look": {"jacket": "chad", "suit": "chad", "overalls": "chad"}},
        {"who": "suit", "say": "[sleepy, confused] Then why am I so tired?", "cam": "single", "to": "chad"},
        {"who": "chad", "say": "[deadpan] Four plates of stuffing.", "cam": "close", "to": "suit"},
        {"who": "jacket", "say": "[defeated, quiet] Where'd you even learn that?", "cam": "single", "to": "chad",
         "faces": {"jacket": "neutral"}},
        {"who": "chad", "say": "[warm, completely sure of himself] Saw it on a reel.", "cam": "close", "punch": True,
         "to": "jacket"},
    ],
}


# Episode 3 with the chad (Nov 26, for Black Friday, Nov 27): the "reel educated" bit again. Facts in
# ops/episodes/2026-11-26-chad-black-friday.md: Philadelphia police called the day after Thanksgiving "Black Friday" in
# the 1950s for the traffic chaos (History.com), and retailers' "in the black" story came in the late 1980s, which
# History.com calls inaccurate. "Same price in March" is the chad's joke on Which?'s yearly finding that most Black
# Friday deals are the same price or cheaper at other times of the year.
EPISODES["chad_black_friday"] = {
    "cast": EPISODES["chad_couch"]["cast"],
    "props": "blackfriday",
    "hook": "POV: Black Friday with the guy who learned everything from reels",
    "music": "zeromrr",
    "beats": [
        {"who": "suit", "say": "[confident, explaining, quick] Black Friday. Stores finally go in the black.",
         "cam": "group", "on": ["jacket", "suit", "chad"], "tag": ["MBA", "$140K", "green"], "to": "jacket",
         "faces": {"suit": "smug"}},
        {"who": "chad", "say": "[calm, casual, barely interested] Philly cops named it.", "cam": "close",
         "tag": ["EDUCATION", "REELS", "white"], "to": "suit"},
        {"pause": 1.4, "cam": "wide", "faces": {"jacket": "laugh", "suit": "laugh", "overalls": "laugh"},
         "sfx": [[LAUGH, 0.05, 0.5, 0.0, 1.5, 0.94], [LAUGH, 0.2, 0.4, 0.0, 1.3, 1.08]]},
        {"who": "suit", "say": "[still laughing, condescending] Okay. Let me just check.", "cam": "single",
         "look": {"suit": "down"}, "faces": {"suit": "smug"}},
        {"pause": 3.2, "insert": "search",
         "search": {"query": "why is it called black friday", "source": "HISTORY.COM",
                    "title": "Philadelphia police named it in the 1950s",
                    "body": "For the traffic chaos. The 'in the black' story came in the late 1980s."}},
        {"pause": 1.5, "cam": "wide", "drops": [["suit", "WRONG"], ["chad", "REELS", "yellow"]],
         "faces": {"suit": "shock", "jacket": "shock", "overalls": "laugh", "chad": "smirk"},
         "look": {"jacket": "chad", "suit": "chad", "overalls": "chad"}},
        {"who": "jacket", "say": "[excited, showing off a deal] Whatever. This TV's sixty percent off.",
         "cam": "single", "tag": ["BIG TECH", "$310K", "green"], "to": "chad", "faces": {"jacket": "smug"}},
        {"who": "chad", "say": "[deadpan] Same price in March.", "cam": "close", "to": "jacket"},
        {"who": "overalls", "say": "[slow, suspicious] Where are you getting all this?", "cam": "single",
         "to": "chad", "faces": {"overalls": "neutral"}},
        {"who": "chad", "say": "[warm, completely sure of himself] Saw it on a reel.", "cam": "close", "punch": True,
         "to": "overalls"},
    ],
}


# Episode 4 with the chad (Nov 27, for the weekend trees go up). Austin: "it doesn't always have to compare him to a
# group of other people" and "change up your scenery", so no friends, no salary tags, no phone check: the chad and his
# girlfriend decorating the tree at night (lowpoly_sets.living_room, rendered with render_ps2.py). Facts in
# ops/episodes/2026-11-27-chad-rudolph.md: Robert L. May, a Montgomery Ward copywriter, created Rudolph in 1939 for
# the store's Christmas giveaway booklet (Smithsonian), and he almost named him Reginald (Smithsonian Magazine).
EPISODES["chad_rudolph"] = {
    "cast": [{"name": "gf", "x": -0.28, "rot": 12, "arms": "table", "voice": "af_heart"},
             {"name": "chad", "x": 0.28, "rot": -12, "arms": "table", "voice": "am_michael"}],
    "hook": "Never decorate the tree with the reel guy",
    "music": "zeromrr",
    "beats": [
        {"who": "gf", "say": "[happy, cozy, a little dreamy] Rudolph's my favorite. He's so old-school.",
         "cam": "two", "on": ["gf", "chad"], "to": "chad", "faces": {"gf": "smile", "chad": "neutral"}},
        {"who": "chad", "say": "[deadpan, not looking up] He's an ad.", "cam": "close", "to": "gf",
         "pose": "sit_back"},
        {"who": "gf", "say": "[confused, half laughing] He's a what?", "cam": "single", "to": "chad",
         "faces": {"gf": "shock"}},
        {"who": "chad", "say": "[calm, matter-of-fact] A department store made him up. Nineteen thirty-nine.",
         "cam": "close", "to": "gf", "pose": "sit_hand"},
        {"who": "chad", "say": "[deadpan, a small shrug] Almost named him Reginald.", "cam": "wide", "to": "gf",
         "pose": "sit_palms", "faces": {"gf": "neutral"}},
        {"who": "gf", "say": "[quiet, horrified] Reginald?", "cam": "close", "to": "chad", "faces": {"gf": "shock"},
         "pose": "sit_lean"},
        {"who": "gf", "say": "[suspicious, slow] Where are you getting this?", "cam": "two", "on": ["gf", "chad"],
         "to": "chad", "faces": {"gf": "serious"}},
        {"who": "chad", "say": "[warm, completely sure of himself] Saw it on a reel.", "cam": "close", "punch": True,
         "to": "gf", "pose": "sit_back", "faces": {"chad": "smirk"}},
        {"pause": 1.2, "cam": "single", "on": "gf", "look": {"gf": "cam"}, "faces": {"gf": "serious"}},
    ],
}


# Career day (Nov 27). Austin DMed @unemployed_corp's "pov: your nephew at career day" (https://www.instagram.com/p/
# DgQrcRtAejh/): "like this" and "relate this with the same dialogue pacing". So every line starts where the
# reference's does ("at", from its word timings), the beats and shots are the reference's, the words are ours, and the
# uncle is our chad in that reel's look. Built in code (career_scene.py, MakeHuman people), not AI video.
# Facts: none claimed. Pack: ops/episodes/2026-11-27-chad-career-day.md.
EPISODES["chad_career"] = {
    "scene": "career_scene.py",
    "cast": [{"name": "teacher", "voice": "af_sarah"}, {"name": "nephew", "voice": "af_sky", "pitch": 2.5},
             {"name": "uncle", "voice": "am_michael"}, {"name": "cop", "voice": "am_onyx"},
             {"name": "doctor", "voice": "af_nicole"}, {"name": "lawyer", "voice": "am_liam"},
             {"name": "kid_a", "voice": "af_bella"}, {"name": "kid_b", "voice": "af_sky"},
             {"name": "kid_c", "voice": "af_nicole"}, {"name": "kid_d", "voice": "af_bella"},
             {"name": "kid_e", "voice": "af_sky"}, {"name": "kid_f", "voice": "af_sky"},
             {"name": "kid_g", "voice": "af_sky"}, {"name": "kid_h", "voice": "af_sky"},
             {"name": "kid_i", "voice": "af_sky"}] + [{"name": f"kid_{c}", "voice": "af_sky"} for c in "jklmn"],
    "hook": "pov: your nephew at career day",
    "hook_until": 3.75,
    "music": "zeromrr",
    "music_gain": 0.3,
    "beats": [
        {"who": "teacher", "say": "[a strict old schoolteacher, slow and dry, reading a list] A doctor,", "at": 0.1,
         "cam": "kid_a", "to": "kid_a", "faces": {"teacher": "stern", "kid_a": "proud"}},
        {"who": "teacher", "say": "[strict, slow, dry] a lawyer,", "at": 1.4, "cam": "kid_b", "to": "kid_b",
         "faces": {"kid_b": "proud"}},
        {"who": "teacher", "say": "[strict, slow, dry] a cop,", "at": 2.8, "cam": "salute", "to": "kid_c",
         "arms": {"cop": "salute"}},
        {"who": "teacher", "say": "[strict, dragging the word out] Aaand...", "at": 3.85, "cam": "over", "to": "nephew",
         "arms": {"cop": "down"}},
        {"who": "teacher", "say": "[strict, short] you?", "at": 5.75, "cam": "over", "to": "nephew"},
        {"who": "nephew", "say": "[a proud ten-year-old boy, loud and sure] Jobless. Like my uncle.", "at": 6.5,
         "cam": "over", "to": "teacher", "faces": {"nephew": "proud"}},
        {"who": "teacher", "say": "[slow, suspicious, lowering her voice] Is your uncle...", "at": 9.6,
         "cam": "teacher", "to": "nephew", "arms": {"teacher": "glasses"}, "faces": {"teacher": "squint"}},
        {"who": "teacher", "say": "[suspicious] here?", "at": 10.95, "cam": "teacher", "to": "nephew"},
        {"pause": 2.1, "at": 11.9, "cam": "pan", "arms": {"teacher": "hold"}},
        {"pause": 1.2, "at": 14.0, "cam": "uncle2", "look": {"uncle": "teacher"}},
        {"who": "uncle", "say": "[lazy, deadpan, not moving at all] Present.", "at": 15.2, "cam": "uncle2",
         "to": "teacher", "punch": True, "arms": {"uncle": "twofinger"}, "faces": {"uncle": "cool"}},
        {"who": "teacher", "say": "[stern, slow] And what does he do all day?", "at": 16.65, "cam": "teacher",
         "to": "nephew", "arms": {"uncle": "chips"}, "faces": {"teacher": "stern"}},
        {"who": "nephew", "say": "[proud, like it's the best job in the world] Watches reels.", "at": 18.85,
         "cam": "teacher", "to": "teacher", "faces": {"teacher": "squint"}},
        {"who": "kid_a", "say": "[a classroom of amazed kids] Whoaaa...", "at": 20.55, "cam": "wide", "to": "uncle",
         "chorus": [["kid_b", "af_sky", 3.0, 0.08], ["kid_c", "af_nicole", 3.5, 0.15], ["kid_d", "af_bella", 2.5, 0.05],
                    ["kid_e", "af_heart", 3.0, 0.2], ["nephew", "af_sky", 2.5, 0.1]],
         "pitch": 3.0,
         "mouths": [f"kid_{c}" for c in "fghijklmn"],
         "faces": {f"kid_{c}": "wow" for c in "abcdefghijklmn"},
         "look": {f"kid_{c}": "uncle" for c in "abcdefghijklmn"}},
        {"pause": 1.6, "at": 23.0, "cam": "cop2", "arms": {"cop": "notepad"}, "look": {"cop": "down"},
         "faces": {"cop": "stern"}},
        {"who": "uncle", "say": "[calm, unbothered, almost bored] It's research, officer.", "at": 24.6,
         "cam": "cop2", "to": "cop", "punch": True, "faces": {"uncle": "cool"}},
    ],
}


# Checkup (Dec 1, Austin's Nov 25 DM of @calisthenics_arc_ "POV: Calisthenics athletes at a doctor's appointment",
# picked on his Dec 1 "copy or build off of"): the reference's beats in our words, in the PS2-FMV look of career day.
# The uncle loads twice in checkup_scene.py: seated on the exam table, and in a human flag on the scale's height rod
# from the "flag" event on. Pack: ops/episodes/2026-12-01-chad-checkup.md.
_STUNT_SFX = [
    ["InMotionAudio - Foley T-Shirt/FOLYClth_ClothMovement24_InMotionAudio_FoleyT-Shirt.wav", 0.0, 0.5, 0.45, 0.55],
    ["344 Audio - Elemental Palette Designed Vol. 1/METLMisc_Metal, Slow Whoosh, Rattle, Pass By x4 01_344 Audio_Elemental Palette Designed Vol 1.wav", 0.02, 0.7],
    ["Epic Stock Media - HD Game Materials/METLImpt_Metal Old File Impact Tap Against Tire Iron Metallic Hit 01_ESM_HDGM.wav", 0.05, 0.55],
    ["Cinematic Sound Design - Paper Foley/A4 Printing Paper Rattle Page Turn Tail.wav", 0.12, 0.75],
]
EPISODES["chad_checkup"] = {
    "scene": "checkup_scene.py",
    "cast": [{"name": "gp", "voice": "gp_v1"}, {"name": "uncle", "voice": "chad_v2"},
             {"name": "nurse", "voice": "af_sarah"}],
    "crisp": True,
    "hook": "pov: unc's first checkup\nin six years",
    "music": "calisthenics",
    "music_gain": 0.1,          # crisp chain: voices sit at -17 dB RMS, so the bed comes down ~11 dB to stay 12+ under
    "music_duck": 0.45,
    "beats": [
        {"who": "gp", "say": "[matter-of-fact, glancing at the chart] Your BMI says you're overweight.",
         "cam": "open", "to": "uncle", "key": "overweight", "look": {"gp": "down"},
         "faces": {"gp": "stern", "uncle": "cool"}},
        {"who": "uncle", "say": "[casual, instantly] That's aura.", "cam": "unc", "to": "gp",
         "faces": {"uncle": "cool"}},
        {"who": "gp", "say": "[dry, quick] They all say that.", "cam": "doc", "cap_bottom": 1480, "look": {"gp": "down"},
         "faces": {"gp": "neutral"}},
        {"who": "gp", "say": "[dry] Any exercise?", "cam": "doc", "to": "uncle", "key": "exercise",
         "look": {"gp": "uncle"}},
        {"who": "uncle", "say": "[casual, totally sure] I watch gym reels.", "cam": "unc", "to": "gp",
         "faces": {"uncle": "cool"}},
        {"who": "gp", "say": "[flat, quick] So, none.", "cam": "doc_write", "look": {"gp": "down"},
         "faces": {"gp": "stern"}},
        {"pause": 0.5, "cam": "doc_write"},
        {"pause": 2.0, "cam": "flag_wide", "event": "flag", "sfx": _STUNT_SFX,
         "faces": {"gp": "shock", "nurse": "shock"}, "look": {"gp": "uncle", "nurse": "uncle"}},
        {"who": "gp", "say": "[stunned] Where did you learn that?", "cam": "doc_up", "to": "uncle",
         "faces": {"gp": "shock"}},
        {"who": "uncle", "say": "[casual, easy] Saw it on a reel.", "cam": "flag_med", "to": "gp",
         "punch": True, "faces": {"uncle": "cool"}},
    ],
}


# Cookies (Dec 3, timely: Christmas cookie season). Voiced in one take by scene_voice.py and staged by the figurine
# kit (fig_episode.py fig_cookies). Grandpa guards the cookie tray; the chad cites the 1994 placebo study
# (Hoover & Milich, J Abnorm Child Psychol 22:501); see ops/episodes/2026-12-03-chad-cookies.md.
EPISODES["chad_cookies"] = {   # notes cut to two or three words on Dec 3 (the long ones read slow; scene_voice.py)
    "cast": [{"name": "gp", "voice": "gp_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "pov: unc at the\ncookie table",
    "beats": [
        {"who": "gp", "say": "[firm] No more cookies. He'll be bouncing off the walls."},
        {"who": "uncle", "say": "[casual, mouth half full] Sugar doesn't do that."},
        {"who": "gp", "say": "[suspicious] Says who?"},
        {"who": "uncle", "say": "[casual] In ninety-four, scientists told moms their kid had sugar."},
        {"who": "uncle", "say": "[dry] It was a placebo."},
        {"who": "uncle", "say": "[dry] They still said he was hyper."},
        {"who": "gp", "say": "[thrown] So what is it?"},
        {"who": "uncle", "say": "[casual, sure] It's in your head."},
    ],
}


# Hat (Dec 3 night, 2D kit: toon_episode.EPISODES["toon_hat"] draws it; this dict is only the script scene_voice.py
# performs). The head is about 10% of the skin and loses about 10% of the heat; the old "40 to 45%" came from cold
# tests on people in winter gear with no hats (Vreeman and Carroll, "Festive medical myths", BMJ 2008;337:a2769).
EPISODES["chad_hat"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "pov: leaving the house\nin december",
    "beats": [
        {"who": "mom", "say": "[firm] Wear a hat. You lose most of your heat through your head."},
        {"who": "uncle", "say": "[casual] That's a myth. It's like ten percent."},
        {"who": "mom", "say": "[suspicious] Where'd you hear that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
        {"who": "mom", "say": "[dry] Then wear ten percent of a hat."},
    ],
}


# Tree Lot (Dec 5, the 2D kit): the employed friend balks at a tree's price at a night tree lot; the chad says it's
# about seven years old (NCTA via the Old Farmer's Almanac). Rendered by toon_episode.EPISODES["toon_treelot"].
EPISODES["chad_treelot"] = {
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "buying a christmas tree\nwith the reel guy",
    "beats": [
        {"who": "suit", "say": "[shocked] Ninety bucks for a tree?"},
        {"who": "uncle", "say": "[casual] It's like seven years old."},
        {"who": "suit", "say": "[flat] It's a tree."},
        {"who": "uncle", "say": "[casual] Seven years on a farm. Some take fifteen."},
        {"who": "suit", "say": "[suspicious] Where'd you even learn that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
        {"who": "suit", "say": "[dry] So the tree's had a job longer than you."},
    ],
}

# Poinsettia (Dec 6, the 2D kit): mom pulls a poinsettia off the cart so the baby can't eat it; the chad says a
# 50 lb kid would need about 500 leaves (POISINDEX, via Ohio State, Snopes and Missouri Extension). Rendered by
# toon_episode.EPISODES["toon_poinsettia"].
EPISODES["chad_poinsettia"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "holiday shopping\nwith the reel guy",
    "beats": [
        {"who": "mom", "say": "[sharp] Not that one. The baby will eat it and die."},
        {"who": "uncle", "say": "[casual] He'd need like five hundred leaves."},
        {"who": "mom", "say": "[skeptical] Five hundred?"},
        {"who": "uncle", "say": "[casual] For a fifty pound kid. Then maybe a stomach ache."},
        {"who": "mom", "say": "[suspicious] Says who?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
        {"who": "mom", "say": "[dry] Great. You go first."},
    ],
}

# All-Nighter (Dec 6, the 2D kit): finals week, 3:40 am in a library study room. The friend is pulling an
# all-nighter; the chad says 24 hours awake is like a 0.10 blood alcohol (CDC NIOSH, from Dawson and Reid, Nature
# 1997). Rendered by toon_episode.EPISODES["toon_allnighter"].
EPISODES["chad_allnighter"] = {
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "finals week\nwith the reel guy",
    "beats": [
        {"who": "suit", "say": "[wired] No sleep tonight. All-nighter."},
        {"who": "uncle", "say": "[casual] So you'll take the exam drunk."},
        {"who": "suit", "say": "[flat] I don't drink."},
        {"who": "uncle", "say": "[casual] Twenty four hours awake is like point one blood alcohol."},
        {"who": "uncle", "say": "Legal limit's point oh eight."},
        {"who": "suit", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
        {"who": "suit", "say": "[tired] How long have you been up?"},
        {"who": "uncle", "say": "[casual] Two days."},
    ],
}

# Santa's Red Suit (Dec 7, the 2D kit): in line for the mall Santa. The friend says Coca-Cola made Santa red; the
# chad says Coke's first Santa ad was 1931, red Santas are older (Nast 1881, Puck 1902: Public Domain Review), and
# Coke's own FAQ says it didn't create Santa. Rendered by toon_episode.EPISODES["toon_santa"].
EPISODES["chad_santa"] = {
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "waiting in the santa line\nwith the reel guy",
    "beats": [
        {"who": "suit", "say": "[proud] Fun fact. Coca-Cola made Santa red."},
        {"who": "uncle", "say": "[casual] He was red before Coke."},
        {"who": "suit", "say": "[scoffing] No he wasn't."},
        {"who": "uncle", "say": "[casual] Coke's first Santa ad was nineteen thirty one. Red Santas are way older."},
        {"who": "uncle", "say": "Coke's own website says they didn't make him."},
        {"who": "suit", "say": "[suspicious] Where'd you learn that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Spiked Cocoa (Dec 8, the 2D kit): the town tree lighting at night. Mom hands out cocoa "with a little something" to
# warm up; the chad says alcohol opens the blood vessels in your skin, so you feel warm while your core cools, and
# the CDC says not to give it to someone with hypothermia. Rendered by toon_episode.EPISODES["toon_cocoa"].
EPISODES["chad_cocoa"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "the town tree lighting\nwith the reel guy",
    "beats": [
        {"who": "mom", "say": "[warm] Cocoa with a little something. Warms you up."},
        {"who": "uncle", "say": "[casual] It makes you colder."},
        {"who": "mom", "say": "[scoffing] I feel warmer already."},
        {"who": "uncle", "say": "[casual] It opens the blood vessels in your skin."},
        {"who": "uncle", "say": "You feel warm while your core cools down."},
        {"who": "uncle", "say": "The CDC says don't give it to someone with hypothermia."},
        {"who": "mom", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
        {"who": "mom", "say": "[dry] Great. More for me."},
    ],
}

# Breakup Season (Dec 15, the 2D kit): a late-night diner booth. The friend's girlfriend just texted "can we talk";
# the chad, eating fries, says Facebook breakups peak in the two weeks before Christmas (the McCandless and Byron
# chart of status updates; NPR, The Week). Rendered by toon_episode.EPISODES["toon_breakup"].
EPISODES["chad_breakup"] = {
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "she texted 'can we talk'|in december",
    "beats": [
        {"who": "suit", "say": "[nervous] She wants to talk."},
        {"who": "uncle", "say": "[casual] It's December fifteenth."},
        {"who": "suit", "say": "[confused] So?"},
        {"who": "uncle", "say": "[casual] Facebook breakups peak the two weeks before Christmas."},
        {"who": "suit", "say": "[quiet] Why?"},
        {"who": "uncle", "say": "[dry] Nobody wants to bring you home."},
        {"who": "suit", "say": "[flat] Where'd you hear that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Too Cold To Snow (Dec 15, the 2D kit): a frosty driveway at 7 am. Mom, scraping the windshield, says at least it's
# too cold to snow; the chad says it's never too cold, only too dry, and most heavy snow falls at about 15 F or
# warmer (NSIDC). Rendered by toon_episode.EPISODES["toon_toocold"].
EPISODES["chad_toocold"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "mom says it's|too cold to snow",
    "beats": [
        {"who": "mom", "say": "[dry, satisfied] Well, at least it's too cold to snow."},
        {"who": "uncle", "say": "[casual] It's never too cold to snow."},
        {"who": "mom", "say": "[flat] Says who?"},
        {"who": "uncle", "say": "[casual] Cold air is just dry. It can still snow."},
        {"who": "uncle", "say": "Most big snows fall at fifteen degrees or warmer."},
        {"who": "mom", "say": "[suspicious] Where'd you hear that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Bad Wrapping (Dec 19, the 2D kit): a kitchen table in snowy daylight. His girlfriend sees how he wrapped a present; the
# chad says people like a gift more when it's wrapped badly, because neat paper raises expectations (Rixom, Mas and
# Rixom, Journal of Consumer Psychology 2019). It holds for friends; for an acquaintance neat wins.
# Rendered by toon_episode.EPISODES["toon_wrap"].
EPISODES["chad_wrap"] = {
    "cast": [{"name": "gf", "voice": "gf_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "he wrapped|the presents",
    "beats": [
        {"who": "gf", "say": "[horrified] You wrapped that?"},
        {"who": "uncle", "say": "[casual] People like it better sloppy."},
        {"who": "gf", "say": "[flat] No they don't."},
        {"who": "uncle", "say": "[casual] There's a study. Nice wrapping gets your hopes up."},
        {"who": "gf", "say": "[suspicious] So my boss gets one like that?"},
        {"who": "uncle", "say": "[casual] No. It only works on friends."},
        {"who": "gf", "say": "[flat] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Airport Gravy (Dec 19, the 2D kit): the security line. Mom's gravy gets pulled; by TSA's own rule, if you can spill,
# spread, spray, pump or pour it, it's a liquid, and pie goes through. Rendered by toon_episode.EPISODES["toon_gravy"].
EPISODES["chad_gravy"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "flying home|with mom's food",
    "beats": [
        {"who": "mom", "say": "[offended] They're taking my gravy."},
        {"who": "uncle", "say": "[casual] Gravy's a liquid."},
        {"who": "mom", "say": "[firm] It's a side dish."},
        {"who": "uncle", "say": "[casual] If you can spill it, spread it or pour it, it's a liquid."},
        {"who": "mom", "say": "[worried] What about my pie?"},
        {"who": "uncle", "say": "[casual] Pie's fine. Pie's a solid."},
        {"who": "mom", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Jingle Bells In Space (Dec 23, the 2D kit): stuck in holiday traffic at dusk, the girlfriend sings along. The chad:
# first song played in space. December 1965, Gemini 6A: Wally Schirra on a small harmonica, Tom Stafford on bells
# (National Air and Space Museum, "the first musical interlude from space"; Mental Floss, "the First Song Played in
# Space"). First they reported an object to Mission Control and teased that Santa was out there (Air and Space quotes
# the "object" report; Mental Floss the Santa tease). Rendered by toon_episode.EPISODES["toon_jingle"].
EPISODES["chad_jingle"] = {
    "cast": [{"name": "gf", "voice": "gf_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "holiday traffic|with the reel guy",
    "beats": [
        {"who": "gf", "say": "[singing, happy] Jingle bells, jingle bells..."},
        {"who": "uncle", "say": "[casual] First song ever played in space."},
        {"who": "gf", "say": "[flat] No it wasn't."},
        {"who": "uncle", "say": "[casual] Nineteen sixty-five. Two astronauts. A harmonica and bells."},
        {"who": "uncle", "say": "[casual] First they told Houston they'd spotted Santa."},
        {"who": "gf", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Grandma's Tinsel (Dec 23, the 2D kit): an attic under a swinging bare bulb. Mom lifts a fistful of 1965 tinsel out of
# the XMAS box; the chad says back then it could be lead, and before that real silver. Wikipedia (Tinsel): first made
# of silver strands around 1610 in Nuremberg; lead foil common for decades of the 20th century; makers stopped lead
# tinsel voluntarily after Jan 1 1972 at the FDA's urging (not a ban). Rendered by toon_episode.EPISODES["toon_tinsel"].
EPISODES["chad_tinsel"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "mom found|grandma's tinsel",
    "beats": [
        {"who": "mom", "say": "[fond] Grandma's tinsel. From sixty-five."},
        {"who": "uncle", "say": "[casual] Don't let the dog eat it."},
        {"who": "mom", "say": "[flat] It's tinsel."},
        {"who": "uncle", "say": "[casual] Back then, it could be lead."},
        {"who": "uncle", "say": "[casual] Before that, real silver."},
        {"who": "mom", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# The Light Bill (Dec 18, the 2D kit): a living room at night lit only by the tree. Mom pulls the plug to save money;
# the chad says LED lights on a 6 foot tree cost 56 cents for 40 nights at 12 hours a day, by the Energy Department's
# estimate, which was made at 2008 prices (archived DOE Energy Savers page, 10.5 cents a kWh). The honest year is the
# punchline. Rendered by toon_episode.EPISODES["toon_lightbill"].
EPISODES["chad_lightbill"] = {
    "cast": [{"name": "mom", "voice": "mom_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "mom unplugging the tree|to save money",
    "beats": [
        {"who": "mom", "say": "[firm] The tree goes off. You know what this costs?"},
        {"who": "uncle", "say": "[casual] Fifty-six cents."},
        {"who": "mom", "say": "[flat] For tonight?"},
        {"who": "uncle", "say": "[casual] For forty nights. Twelve hours a day. LED lights."},
        {"who": "mom", "say": "[suspicious] Says who?"},
        {"who": "uncle", "say": "[casual] The Energy Department."},
        {"who": "mom", "say": "[dry] When was this?"},
        {"who": "uncle", "say": "[short pause] Two thousand eight."},
    ],
}

# Itchy Sweater (Dec 18, the 2D kit, National Ugly Christmas Sweater Day): an office holiday party. The friend, in a
# loud red sweater, says he's allergic to wool; the chad says almost nobody is: itch comes from fibres thicker than
# about 30 microns pressing on the skin, in wool or synthetics (Zallmann et al., Acta Derm Venereol 2017).
# Rendered by toon_episode.EPISODES["toon_sweater"].
EPISODES["chad_sweater"] = {
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "ugly sweater day|with the reel guy",
    "beats": [
        {"who": "suit", "say": "[miserable] I'm allergic to wool."},
        {"who": "uncle", "say": "[casual] Almost nobody is."},
        {"who": "suit", "say": "[confused] Then why does it itch?"},
        {"who": "uncle", "say": "[casual] Fibers thicker than thirty microns poke your skin."},
        {"who": "uncle", "say": "Thick polyester does it too."},
        {"who": "suit", "say": "[flat] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Santa's Reindeer (Dec 8, the 2D kit): a reindeer pen at a Christmas market. His girlfriend coos at "Santa's boys";
# the chad says male reindeer drop their antlers in early winter and females keep theirs until spring (PBS NewsHour,
# Discover Wildlife), so antlered reindeer at Christmas are girls, or neutered boys, which also keep theirs.
# Rendered by toon_episode.EPISODES["toon_reindeer"].
EPISODES["chad_reindeer"] = {
    "cast": [{"name": "gf", "voice": "gf_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "visiting santa's reindeer\nwith the reel guy",
    "beats": [
        {"who": "gf", "say": "[soft, smiling] Aww. Santa's boys."},
        {"who": "uncle", "say": "[casual] Those are girls."},
        {"who": "gf", "say": "[confused] What?"},
        {"who": "uncle", "say": "[casual] Boy reindeer drop their antlers in early winter."},
        {"who": "uncle", "say": "Girls keep theirs till spring."},
        {"who": "gf", "say": "[flat] So Rudolph's a girl."},
        {"who": "uncle", "say": "[casual] Or a neutered boy."},
        {"who": "gf", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Mistletoe (Dec 7, the 2D kit): a hallway at a holiday party, a sprig of mistletoe over the doorway. His girlfriend
# says "look up"; the chad says birds eat the berries and poop the seeds onto branches, which is how mistletoe grows
# (Audubon). Rendered by toon_episode.EPISODES["toon_mistletoe"].
EPISODES["chad_mistletoe"] = {
    "cast": [{"name": "gf", "voice": "gf_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "never stand under\nmistletoe with the reel guy",
    "beats": [
        {"who": "gf", "say": "[soft, smiling] Look up."},
        {"who": "uncle", "say": "[casual] Bird poop."},
        {"who": "gf", "say": "[confused] What?"},
        {"who": "uncle", "say": "[casual] Birds eat the berries, then poop the seeds onto branches."},
        {"who": "uncle", "say": "That's how it grows."},
        {"who": "gf", "say": "[flat] So I'm standing under poop."},
        {"who": "uncle", "say": "[casual] Pretty much."},
        {"who": "gf", "say": "[suspicious] Who told you that?"},
        {"who": "uncle", "say": "[casual, sure] Saw it on a reel."},
    ],
}

# Wrapped (Dec 2, the overnight rethink: ops/director.md, research_notes/2026-12-01_Rethink.md): the employed friend
# drives the chad home at night and asks to see his Spotify Wrapped. car_scene.py builds the cabin, the streetlights
# that sweep through it (period and phase in "streetlights", shared with the road sound in mix()) and the city behind.
# The two phone cards are our own design (cutscene_ui.wrapped_card): no Spotify logo, colours or layout.
_SNAP = "Cinematic Sound Design - Interface & Infographics/Interface Percussion Snap.wav"
EPISODES["chad_wrapped"] = {
    "scene": "car_scene.py",
    "cast": [{"name": "suit", "voice": "friend_v1"}, {"name": "uncle", "voice": "chad_v2"}],
    "crisp": True,
    "hook": "pov: unc shows you\nhis Spotify Wrapped",
    "music": "calisthenics",
    "music_gain": 0.085,       # 0.1 left an 11.8 dB gap with the road bed under it
    "music_duck": 0.45,
    "road": True,
    "streetlights": {"period": 1.45, "phase": 0.35},
    "beats": [
        {"who": "suit", "say": "[upbeat and curious, clear voice] Let me see your Wrapped.", "cam": "dash", "to": "uncle",
         "faces": {"uncle": "cool"}},
        {"who": "uncle", "say": "[deadpan, unbothered, clear voice] Go ahead.", "cam": "unc", "to": "suit",
         "arms": {"uncle": "phone"}, "look": {"suit": "uncle"}, "faces": {"uncle": "cool"},
         "sfx": [["InMotionAudio - Foley T-Shirt/FOLYClth_ClothMovement29_InMotionAudio_FoleyT-Shirt.wav", 0.0, 0.35, 0.2, 0.5]]},
        {"who": "suit", "say": "[surprised, reading it off the phone, clear voice] Fourteen minutes?", "cam": "friend",
         "insert": "card", "card": {"label": "YOU LISTENED TO MUSIC FOR", "value": "14", "unit": "MINUTES", "palette": 0},
         "sfx": [[_SNAP, 0.0, 0.4]]},
        {"who": "uncle", "say": "[calm, completely unbothered, clear voice] I'm more of a visual learner.", "cam": "unc",
         "to": "suit"},
        {"who": "suit", "say": "[confused, clear voice] Who's Original Audio?", "cam": "friend",
         "insert": "card", "card": {"label": "YOUR TOP ARTIST", "value": "ORIGINAL AUDIO", "icon": "wave", "palette": 1},
         "sfx": [[_SNAP, 0.0, 0.4]], "gap": 0.6},
        {"who": "uncle", "say": "[deadpan, a little proud, clear voice] Underground.", "cam": "unc", "to": "suit",
         "faces": {"uncle": "cool", "suit": "squint"}},
        {"who": "suit", "say": "[squinting, suspicious, clear voice] Where'd you even hear him?", "cam": "friend",
         "to": "uncle", "faces": {"suit": "squint"}, "gap": 0.5},
        {"who": "uncle", "say": "[calm and deadpan, clear voice] Saw him on a reel.", "cam": "unc_push", "to": "suit",
         "punch": True, "cap_bottom": 1540, "event": "punch", "music_out": True, "faces": {"uncle": "cool"}},
        {"pause": 1.2, "cam": "dash", "look": {"suit": "road"}, "faces": {"suit": "stern"}, "arms": {"uncle": "lap2"}},
    ],
}


def strip_notes(s):
    return re.sub(r"\[[^\]]*\]", "", s).strip()


# ------------------------------------------------------------------ voices

# Designed voices (Dec 1). Every Kokoro reference is a 24 kHz clip, so it holds nothing above 12 kHz, and Drama 3
# copies the reference's sound: every take we made before Dec 1 was cut off at about 11 kHz (dull consonants, no
# air). These references were designed by Drama 3 itself from a written description (no reference, no real person),
# come back full band, and clone full band (-28 to -45 dB at 12 to 16 kHz against -78 before). One per character, kept
# in vendor/voices (gitignored) so each character keeps the same voice from episode to episode.
VOICE_TEXT = ("Okay, so here's the thing. I don't really plan my days. I wake up, I get coffee, and whatever happens, "
              "happens. People keep asking what I do. Honestly? A little bit of everything.")
DESIGNED = {
    "chad_v2": VOICE_TEXT,      # "a man in his early thirties with a low, smooth, relaxed voice, laid-back, confident"
    "friend_v1": VOICE_TEXT,    # "a twenty-six year old guy with a bright, slightly higher voice, excited, talkative"
    # Dec 3: "a woman in her early fifties, warm but no-nonsense mom voice, a little dry, clear voice" (design_voice.py,
    # candidate 1 of 3: median pitch 204 Hz, 12 to 16 kHz at -32 dB)
    "mom_v1": ("Okay, you're not leaving this house like that. It's freezing out. Put a coat on, take your keys, and "
               "text me when you get there."),
    # Dec 7: "a woman in her mid twenties, warm, clear voice, a little dry" (design_voice.py, candidate 1 of 4:
    # median pitch about 259 Hz, 12 to 16 kHz at -31 dB)
    "gf_v1": ("Okay, come here. No, stand right here. Look at me. Why are you being weird? It's a party, just relax "
              "for one second."),
    "gp_v1": ("Alright, let's take a look at your chart. Blood pressure is fine. Heart rate is fine. Now, I'm going to "
              "ask you a few questions, and I need you to be honest with me."),   # "a weary sixty-five year old doctor"
}


def ref_clip(voice):
    """A reference clip for Drama 3 to clone: a designed full-band voice (DESIGNED), else a synthetic Kokoro clip.
    Either way no real person is cloned."""
    if voice in DESIGNED:
        return os.path.join(ROOT, "vendor", "voices", f"{voice}.wav")
    path = os.path.join(VOICE_DIR, f"ref_{voice}.wav")
    if not os.path.exists(path):
        import soundfile as sf
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(ROOT, "vendor", "tts", "kokoro-v1.0.onnx"), os.path.join(ROOT, "vendor", "tts", "voices-v1.0.bin"))
        audio, sr = k.create(REF_TEXT, voice=voice, speed=1.0, lang="en-us")
        os.makedirs(VOICE_DIR, exist_ok=True)
        sf.write(path, audio, sr)
    return path


def voice_lines(ep, out_dir):
    """One Drama 3 take per line, in the speaker's voice; trimmed and resampled to 48 kHz mono. A cast member's
    "pitch" (or a beat's) shifts the take up that many semitones (the kids: Kokoro has no child voices). A beat's
    "chorus" [[name, voice, semitones, offset s], ...] adds more takes of the same line, mixed in (a class saying it)."""
    import hashlib
    import soundfile as sf
    vdir = os.path.join(out_dir, "voice")
    os.makedirs(vdir, exist_ok=True)
    voices = {c["name"]: c["voice"] for c in ep["cast"]}
    pitches = {c["name"]: c.get("pitch", 0.0) for c in ep["cast"]}
    jobs, takes = {}, []
    for i, b in enumerate(ep["beats"]):
        if "say" not in b:
            continue
        want = [(b["who"], voices[b["who"]], b.get("pitch", pitches[b["who"]]), 0.0)] + [tuple(c) for c in b.get("chorus", [])]
        b["_takes"] = []
        for j, (who, voice, semis, off) in enumerate(want):
            # new text, new take; a line's own take keeps the names episodes before Nov 27 were voiced with, so
            # re-encoding them reuses their takes (and their timing) instead of asking for new ones
            tag = f'{who}|{voice}|{b["say"]}' + ("" if j == 0 else f"|{j}")
            key = hashlib.sha1(tag.encode()).hexdigest()[:8]
            stem = f"line{i:02d}{'' if j == 0 else chr(96 + j)}_{key}"
            tk = {"raw": os.path.join(vdir, stem + "_raw.wav"),
                  "wav": os.path.join(vdir, stem + (f"_p{semis}" if semis else "") + ".wav"), "semis": semis, "off": off}
            b["_takes"].append(tk)
            jobs.setdefault(voice, []).append({"text": b["say"], "out": tk["raw"], "seed": i * 10 + j})
        b["_raw"], b["_wav"] = b["_takes"][0]["raw"], b["_takes"][0]["wav"]
    for voice, items in jobs.items():
        items = [it for it in items if not os.path.exists(it["out"])]
        if not items:
            continue
        job = os.path.join(vdir, f"job_{voice}.json")
        json.dump({"ref": ref_clip(voice), "ref_text": DESIGNED.get(voice, REF_TEXT), "model": "drama-3", "direction": "",
                   "items": items}, open(job, "w"), indent=1)
        subprocess.run([sys.executable, os.path.join(ROOT, "fish_worker.py"), job], check=True)
    for b in ep["beats"]:
        if "say" not in b:
            continue
        parts = []
        for tk in b["_takes"]:
            if not os.path.exists(tk["wav"]):
                af = ("silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,"
                      "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.06,areverse")
                if tk["semis"]:
                    r = 2 ** (tk["semis"] / 12)
                    af = f"aresample={SR},asetrate={SR * r:.0f},aresample={SR},atempo={1 / r:.5f}," + af
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tk["raw"], "-af", af, "-ar", str(SR), "-ac", "1",
                                tk["wav"]], check=True)
            x, _ = sf.read(tk["wav"])
            parts.append((x, tk["off"]))
        if len(parts) == 1:
            b["_audio"] = parts[0][0]
        else:                                          # the chorus: everyone's take, a little apart, evened out
            n = max(len(x) + int(o * SR) for x, o in parts)
            mixd = np.zeros(n)
            for x, o in parts:
                s = int(o * SR)
                mixd[s:s + len(x)] += x / (np.abs(x).max() + 1e-9)
            b["_audio"] = mixd / len(parts) ** 0.6


def mouth_curves(x):
    """Per video frame: how open the mouth is (0..1, from loudness) and its shape ('aa', 'oh', 'ee', 'mbp')."""
    hop = SR // FPS
    n = int(math.ceil(len(x) / hop))
    rms, shape = np.zeros(n), []
    freqs = np.fft.rfftfreq(hop * 2, 1 / SR)
    for i in range(n):
        seg = x[i * hop: i * hop + hop * 2]
        if len(seg) < hop * 2:
            seg = np.pad(seg, (0, hop * 2 - len(seg)))
        rms[i] = np.sqrt(np.mean(seg ** 2))
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        lo = sp[(freqs > 120) & (freqs < 900)].sum()
        mid = sp[(freqs >= 900) & (freqs < 2500)].sum()
        hi = sp[(freqs >= 2500) & (freqs < 8000)].sum()
        tot = lo + mid + hi + 1e-12
        if hi / tot > 0.42:
            shape.append("ee")
        elif lo / tot > 0.72:
            shape.append("oh")
        else:
            shape.append("aa")
    ref = np.percentile(rms[rms > 0], 92) if np.any(rms > 0) else 1.0
    op = np.clip((rms / (ref + 1e-9)) ** 0.8, 0, 1)
    op[op < 0.12] = 0.0
    for i in range(1, n - 1):                         # a sharp dip inside speech reads as lips closing (m, b, p)
        if op[i] < 0.35 * min(op[i - 1], op[i + 1]) and min(op[i - 1], op[i + 1]) > 0.4:
            shape[i] = "mbp"
    sm = op.copy()
    for i in range(1, n):                             # fast open, slower close
        sm[i] = op[i] if op[i] > sm[i - 1] else sm[i - 1] * 0.55 + op[i] * 0.45
    return sm.tolist(), shape


# ------------------------------------------------------------------ timeline

def timeline(ep, lead_in=0.45, gap=0.28, tail=0.6):
    t = lead_in
    for b in ep["beats"]:
        if "at" in b:                                  # pinned to a reference's timing
            t = b["at"]
        b["_t0"] = t
        if "say" in b:
            b["_dur"] = len(b["_audio"]) / SR
            t += b["_dur"] + b.get("gap", gap)
        else:
            b["_dur"] = b["pause"]
            t += b["pause"]
    for b in ep["beats"]:                              # tags that tick to a new value, one after another
        for i, d in enumerate(b.get("drops", [])):     # [who, new value] or [who, new value, color]
            tb = next(x for x in ep["beats"] if x.get("who") == d[0] and "tag" in x)
            tb["tick"] = [b["_t0"] + b.get("drop_delay", 0.3) + 0.45 * i, d[1]] + list(d[2:3])
    return t + tail


def timing_json(ep, duration):
    names = [c["name"] for c in ep["cast"]]
    NF = int(round(duration * FPS))
    chars = {n: {"mouth": [0.0] * NF, "shape": ["aa"] * NF, "look": [], "expr": [[0.0, "neutral", 1.0]],
                 "blinks": []} for n in names}
    shots, last_speaker = [], None
    for b in ep["beats"]:
        t0 = b["_t0"]
        speaker = b.get("who")
        cam = b.get("cam", "wide")
        on = b.get("on", speaker or last_speaker)
        shot = {"t0": max(0.0, t0 - 0.06), "cam": cam}
        if cam in ("single", "close"):
            shot["who"] = [on if isinstance(on, str) else on[0]]
        elif cam in ("two", "group"):
            shot["who"] = list(on)
        if not shots or shots[-1]["cam"] != shot["cam"] or shots[-1].get("who") != shot.get("who"):
            shots.append(shot)
        focus = speaker or last_speaker
        for n in names:                               # listeners watch the speaker; the speaker addresses `to`
            if n == focus:
                to = b.get("to") or next((m for m in names if m != n), "cam")
                chars[n]["look"].append([t0 - 0.1, to])
            else:
                chars[n]["look"].append([t0 + 0.05 + 0.08 * names.index(n), focus])
        for n, e in b.get("faces", {}).items():
            chars[n]["expr"].append([t0 + (0.15 if n == speaker else 0.35), e, 1.0])
        for i, (n, target) in enumerate(b.get("look", {}).items()):
            chars[n]["look"].append([t0 + 0.12 + 0.1 * i, target])
        for n, pose in b.get("arms", {}).items():      # arm gestures (career_scene.py): [t, pose name]
            chars[n].setdefault("arms", []).append([round(t0 + (0.05 if n == speaker else 0.0), 3), pose])
        if speaker:
            m, sh = mouth_curves(b["_audio"])
            f0 = int(round(t0 * FPS))
            for who in [speaker] + [c[0] for c in b.get("chorus", [])] + b.get("mouths", []):
                for i, (v, s) in enumerate(zip(m, sh)):
                    if f0 + i < NF:
                        chars[who]["mouth"][f0 + i] = v
                        chars[who]["shape"][f0 + i] = s
            last_speaker = speaker
    for n in names:
        chars[n]["look"].sort()
        chars[n]["expr"].sort()
        r = random.Random(names.index(n) + 11)
        t = r.uniform(0.6, 2.0)
        while t < duration:
            chars[n]["blinks"].append(round(t, 3))
            t += r.uniform(2.2, 4.8)
    cast = [{k: c[k] for k in ("name", "x", "rot", "arms") if k in c} for c in ep["cast"]]
    return {"fps": FPS, "duration": duration, "cast": cast, "shots": shots, "chars": chars, "samples": 24,
            "props": ep.get("props", "cafe"),
            "events": [[round(b["_t0"], 3), b["event"]] for b in ep["beats"] if b.get("event")],
            "streetlights": dict(zip(("period", "phase"), streetlight_timing(ep)))}


# ------------------------------------------------------------------ overlay and sound

def make_overlay(ep, T, A):
    tags = []
    for b in ep["beats"]:
        if "tag" in b:
            label, value, color = b["tag"][:3]
            extra = b["tag"][3] if len(b["tag"]) > 3 else None
            tags.append({"who": b["who"], "t": b["_t0"] + 0.12, "label": label, "value": value,
                         "color": COLORS[color], "tick": b.get("tick"), "extra": extra})
    inserts = [b for b in ep["beats"] if b.get("insert")]
    lines = [b for b in ep["beats"] if "say" in b]
    first_end = lines[0]["_t0"] + lines[0]["_dur"] if lines else 2.0
    first_cut = T["shots"][1]["t0"] if len(T["shots"]) > 1 else 1e9
    hook_end = min(first_end + 0.4, first_cut)          # the hook leaves at the first cut, never over a close-up
    hook_end = ep.get("hook_until", hook_end)

    def shot_at(t):
        return max((s for s in T["shots"] if s["t0"] <= t), key=lambda s: s["t0"], default=T["shots"][0])

    def overlay(c, t, F):
        for b in inserts:                                  # a full-frame phone screen covers everything
            if b["_t0"] <= t < b["_t0"] + b["_dur"]:
                if b["insert"] == "search":
                    UI.search_screen(c, t - b["_t0"], **b.get("search", {}))
                elif b["insert"] == "card":
                    UI.wrapped_card(c, t - b["_t0"], **b.get("card", {}))
                else:
                    UI.lock_screen(c, t - b["_t0"], **b.get("lock", {}))
                return
        if t < hook_end:
            UI.hook_text(c, ep["hook"], y=300)
        sh = shot_at(t)
        close = sh["cam"] in ("single", "close")
        placed = []                                        # boxes already drawn this frame, to keep tags apart
        for tg in tags:
            if t < tg["t"] or (close and tg["who"] not in sh.get("who", [])):
                continue
            a = kit3d.anchor(A, tg["who"], F)
            if not a or not (60 < a[0] < W - 60) or a[1] < 260:
                continue
            scale = 1.55 if close else 1.2
            value, color, shake = tg["value"], tg["color"], 0.0
            if tg["tick"]:
                value, color, shake = UI.tick(t, tg["tick"][0], tg["value"], tg["tick"][1], color_before=tg["color"],
                                              color_after=COLORS[tg["tick"][2]] if len(tg["tick"]) > 2 else UI.RED)
            half = (max(len(tg["label"]) * 24, len(value) * 40, len(tg["extra"][0]) * 28 if tg["extra"] else 0)
                    + 50) * scale / 2                      # keep the panel on screen
            hh = (62 + (34 if tg["extra"] else 0)) * scale
            x = min(max(a[0], half + 24), W - half - 24)
            y = max(330, a[1]) - 40 * scale

            def hit(x, y):
                return next((p for p in placed if abs(x - p[0]) < half + p[2] + 12 and abs(y - p[1]) < hh + p[3] + 8),
                            None)
            for _ in range(6):                             # overlapping an earlier tag: slide away, else stack above
                p = hit(x, y)
                if p is None:
                    break
                nx = min(max(p[0] + (half + p[2] + 12) * (1 if x >= p[0] else -1), half + 24), W - half - 24)
                if hit(nx, y) is None and abs(nx - p[0]) >= half + p[2] + 12:
                    x = nx
                else:
                    y = p[1] - (hh + p[3] + 10)
            placed.append((x, y, half, hh))
            rows = [(tg["label"], UI.WHITE, 24), (value, color, 40)]
            if tg["extra"]:
                rows.append((tg["extra"][0], COLORS[tg["extra"][1]], 28))
            UI.stat_tag(c, x, y, rows, scale=scale, t=t, t0=tg["t"], shake=shake)
        for b in lines:
            if b["_t0"] <= t < b["_t0"] + b["_dur"] + 0.18:
                UI.caption(c, strip_notes(b["say"]), color=UI.ORANGE if b.get("punch") else UI.WHITE,
                           bottom=b.get("cap_bottom", 1300),
                           key=b.get("key"))
    return overlay


def streetlight_timing(ep):
    """(period, phase) of the streetlights crossing the cabin. With a "punch" beat, the phase is set so a light crosses
    0.3 s into the punchline: the brightest sweep lands on the line, in the picture and in the road sound alike."""
    sl = ep.get("streetlights", {})
    period, phase = sl.get("period", 1.45), sl.get("phase", 0.0)
    punch = next((b["_t0"] for b in ep["beats"] if b.get("event") == "punch" and "_t0" in b), None)
    if punch is not None:
        phase = (punch + 0.3) % period
    return period, phase


def road_sound(ep, duration, n):
    """A car at night, from noise only (no tone, so qa_audio stays clean): low road rumble, a little tyre hiss, a slow
    swell as the car rolls, and a soft whoosh each time a streetlight passes, timed to the light in the picture."""
    from scipy import signal
    rng = np.random.default_rng(7)
    w = rng.standard_normal(n)
    rumble = signal.sosfilt(signal.butter(2, [35, 220], "bandpass", fs=SR, output="sos"), w)
    hiss = signal.sosfilt(signal.butter(2, [1800, 6000], "bandpass", fs=SR, output="sos"), rng.standard_normal(n))
    t = np.arange(n) / SR
    sway = 1 + 0.15 * np.sin(2 * np.pi * t / 3.7) + 0.08 * np.sin(2 * np.pi * t / 1.3)
    out = (rumble / (np.abs(rumble).max() + 1e-9) * 0.09 + hiss / (np.abs(hiss).max() + 1e-9) * 0.008) * sway
    period, phase = streetlight_timing(ep)
    k = 0
    while True:
        tc = phase + k * period                        # the moment a light crosses the cabin
        k += 1
        if tc > duration + 1:
            break
        if tc < 0:
            continue
        L = int(0.9 * SR)
        s0 = int((tc - 0.45) * SR)
        if s0 < 0 or s0 + L > n:
            continue
        burst = signal.sosfilt(signal.butter(2, [300, 2500], "bandpass", fs=SR, output="sos"), rng.standard_normal(L))
        env = np.hanning(L) ** 1.6
        out[s0:s0 + L] += burst / (np.abs(burst).max() + 1e-9) * env * 0.035
    fi = int(0.3 * SR)
    out[:fi] *= np.linspace(0, 1, fi)
    return out


def music_bed(path, duration, voices, gain=0.42, duck=0.55):
    """The music loop tiled to length, ducked under the voices (fast down, slow back up), faded at both ends."""
    import soundfile as sf
    from scipy.signal import resample_poly
    from scipy.ndimage import maximum_filter1d
    x, sr = sf.read(path)
    x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR:
        g = np.gcd(int(sr), SR)
        x = resample_poly(x, SR // g, int(sr) // g)
    n = len(voices)
    bed = np.tile(x, int(np.ceil(n / len(x))))[:n]
    bed = bed / (np.abs(bed).max() + 1e-9)
    env = maximum_filter1d(np.abs(voices), int(0.3 * SR))
    k = int(0.15 * SR)
    env = np.convolve(env, np.ones(k) / k, "same")
    ref = np.percentile(env[env > 1e-4], 80) if np.any(env > 1e-4) else 1.0
    g = 1 - duck * np.clip(env / ref, 0, 1)
    fi, fo, end = int(0.2 * SR), int(0.6 * SR), int(duration * SR)
    g[:fi] *= np.linspace(0, 1, fi)
    g[end - fo:end] *= np.linspace(1, 0, fo)
    g[end:] = 0
    return bed * g * gain


def voice_chain(x, target_db=-17.0):
    """Dialogue polish for one line (Dec 1, "make everything crisp"): 70 Hz high-pass (rumble), -2.5 dB at 300 Hz
    (box), +2 dB at 4 kHz (presence), +2.5 dB shelf from 10 kHz (air, now that the takes are full band), 8 ms fades so
    a trimmed edge never clicks, then loudness matched on the voiced parts so every line sits at the same level."""
    from scipy import signal
    x = np.asarray(x, dtype=np.float64)
    x = signal.sosfilt(signal.butter(2, 70, "highpass", fs=SR, output="sos"), x)

    def peak(x, f0, gain_db, q):
        A = 10 ** (gain_db / 40)
        w = 2 * np.pi * f0 / SR
        al = np.sin(w) / (2 * q)
        b = [1 + al * A, -2 * np.cos(w), 1 - al * A]
        a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
        return signal.lfilter(b, a, x)

    def shelf(x, f0, gain_db):
        A = 10 ** (gain_db / 40)
        w = 2 * np.pi * f0 / SR
        al = np.sin(w) / 2 * np.sqrt(2)
        c = np.cos(w)
        b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
             A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
        a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c),
             (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
        return signal.lfilter(b, a, x)
    x = peak(x, 300, -2.5, 1.0)
    x = peak(x, 4000, 2.0, 0.9)
    x = shelf(x, 10000, 2.5)
    n = int(0.008 * SR)
    if len(x) > 2 * n:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    frames = [x[i:i + 960] for i in range(0, len(x) - 960, 960)]
    rms = np.array([np.sqrt((f ** 2).mean()) for f in frames]) if frames else np.array([1e-9])
    voiced = rms[rms > rms.max() * 0.1] if rms.max() > 0 else rms
    level = 20 * np.log10(np.sqrt((voiced ** 2).mean()) + 1e-12)
    return x * 10 ** ((target_db - level) / 20)


def mix(ep, duration):
    tr = new_track(duration)
    for b in ep["beats"]:
        if "say" in b:
            add(tr, b["_t0"], voice_chain(b["_audio"]) if ep.get("crisp") else
                b["_audio"] / (np.abs(b["_audio"]).max() + 1e-9), 1.0)
    music = MUSIC.get(ep.get("music", ""))
    if music and os.path.exists(music):
        bed = music_bed(music, duration, tr.copy(), gain=ep.get("music_gain", 0.42), duck=ep.get("music_duck", 0.55))
        cut = next((b_["_t0"] for b_ in ep["beats"] if b_.get("music_out")), None)
        if cut is not None:                            # the music drops out just before the punchline, for good
            c0, f = int((cut - 0.12) * SR), int(0.08 * SR)
            bed[c0:c0 + f] *= np.linspace(1, 0, f)[:len(bed[c0:c0 + f])]
            bed[c0 + f:] = 0
        tr = tr + bed
    else:
        if music:
            print("music bed missing, using walla:", music)
        bed = sfx.bed("Jake Fielding - British Walla and Crowd/CRWDWalla_Pub Walla Atmos, Restaurant, Liverpool, Scouse,_Jake Fielding_11.wav",
                      duration, 0.06, lp=3500)
        add(tr, 0.0, bed, 1.0)
    if ep.get("road"):
        tr = tr + road_sound(ep, duration, len(tr))
    for b in ep["beats"]:
        for e in b.get("sfx", []):                     # [path, offset, gain] or [path, offset, gain, start, dur]
            kw = {"start": e[3], "dur": e[4]} if len(e) > 4 else {}
            if len(e) > 5:
                kw["rate"] = e[5]
            add(tr, b["_t0"] + e[1], sfx.clip(e[0], gain=e[2], **kw), 1.0)
        if "tag" in b:
            add(tr, b["_t0"] + 0.12, sfx.clip("Cinematic Sound Design - UI Interaction Elements/Ting Coins.wav", gain=0.22), 1.0)
        if b.get("tick"):
            add(tr, b["tick"][0], sfx.clip("Cinematic Sound Design - UI Interaction Elements/Deny Muted.wav", gain=0.3), 1.0)
    return tr


# ------------------------------------------------------------------ main

def blender_frames(tj, frames, which, NF, tries=6, script="cutscene_scene.py"):
    """Run the scene script until every asked-for frame is on disk. Blender 5.2 crashes now and then between frames
    once strand hair is in the scene (EXCEPTION_ACCESS_VIOLATION inside the renderer, about one run in four on
    Nov 24), so a crash just clears the half-written frame and the next run carries on from there."""
    want = list(range(1, NF + 1)) if which == "all" else list(which)
    for attempt in range(tries):
        for f in want:                                  # placeholders and partial writes from a crash
            p = os.path.join(frames, f"f_{f:05d}.png")
            if os.path.exists(p) and os.path.getsize(p) < 1000:
                os.remove(p)
        todo = [f for f in want if not os.path.exists(os.path.join(frames, f"f_{f:05d}.png"))]
        if not todo:
            return
        arg = "all" if which == "all" else ",".join(map(str, todo))
        r = subprocess.run([kit3d.BLENDER, "-b", "--factory-startup", "-noaudio", "-P",
                            os.path.join(ROOT, script), "--", tj, frames, arg])
        if r.returncode != 0:
            print(f"Blender exited with {r.returncode} (attempt {attempt + 1}); resuming")
    missing = [f for f in want if not os.path.exists(os.path.join(frames, f"f_{f:05d}.png"))]
    if missing:
        raise RuntimeError(f"frames still missing after {tries} runs: {missing[:10]}")


def rerender_black(tj, frames, NF, tries=2, script="cutscene_scene.py"):
    """Eevee sometimes writes an all-black frame (Nov 24: the first frame of a session, before its shaders were
    ready). Find any and render them again."""
    from PIL import Image
    for _ in range(tries):
        bad = []
        for f in range(1, NF + 1):
            p = os.path.join(frames, f"f_{f:05d}.png")
            im = Image.open(p).convert("L").resize((54, 96))
            if np.asarray(im).mean() < 4:
                bad.append(f)
        if not bad:
            return
        print("re-rendering black frames:", bad)
        for f in bad:
            os.remove(os.path.join(frames, f"f_{f:05d}.png"))
        blender_frames(tj, frames, bad, NF, script=script)


def main():
    name = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "full"
    ep = EPISODES[name]
    script = ep.get("scene", "cutscene_scene.py")
    out_dir = os.path.join(ROOT, "out", name)
    frames = os.path.join(out_dir, "frames")
    os.makedirs(frames, exist_ok=True)
    voice_lines(ep, out_dir)
    duration = timeline(ep)
    for b in ep["beats"]:
        print(f"{b['_t0']:6.2f}  {b.get('who', '-'):9s} {b.get('cam', ''):7s} {strip_notes(b.get('say', '(pause)'))}")
    print(f"duration {duration:.2f} s")
    if mode == "times":
        return
    T = timing_json(ep, duration)
    tj = os.path.join(out_dir, "timing.json")
    json.dump(T, open(tj, "w"))
    NF = int(round(duration * FPS))
    if mode == "preview":
        ts = [float(x) for x in sys.argv[3].split(",")]
        fl = [min(NF - 1, int(round(t * FPS))) for t in ts]
        for f in fl:
            p = os.path.join(frames, f"f_{f + 1:05d}.png")
            if os.path.exists(p):
                os.remove(p)
        blender_frames(tj, frames, [f + 1 for f in fl], NF, script=script)
        A = json.load(open(os.path.join(frames, "anchors.json")))
        kit3d.composite(frames, fl, FPS, make_overlay(ep, T, A), preview_prefix=name)
        print("previews in preview/")
        return
    if mode == "shots":                              # "shots doc,doc_write": redo only the frames of those cameras
        cams = set(sys.argv[3].split(","))
        S = T["shots"]
        redo = [f + 1 for f in range(NF) for i, s in enumerate(S)
                if s["cam"] in cams and s["t0"] <= f / FPS < (S[i + 1]["t0"] if i + 1 < len(S) else 1e9)]
        print(f"re-rendering {len(redo)} frames of {sorted(cams)}")
        for f in redo:
            p = os.path.join(frames, f"f_{f:05d}.png")
            if os.path.exists(p):
                os.remove(p)
        blender_frames(tj, frames, redo, NF, script=script)
        rerender_black(tj, frames, NF, script=script)
    elif mode != "encode":                           # "encode": overlay or sound changed, frames on disk are fine
        for f in os.listdir(frames):                 # Blender skips frames already on disk: start clean
            if f.startswith("f_") and f.endswith(".png"):
                os.remove(os.path.join(frames, f))
        blender_frames(tj, frames, "all", NF, script=script)
        rerender_black(tj, frames, NF, script=script)
    A = json.load(open(os.path.join(frames, "anchors.json")))
    wav = os.path.join(out_dir, f"{name}.wav")
    if ep.get("crisp"):
        common.master_wav(mix(ep, duration), wav, duration)
    else:
        save_wav(mix(ep, duration), wav, duration)
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    kit3d.composite(frames, range(NF), FPS, make_overlay(ep, T, A), out_mp4=mp4, out_wav=wav)
    print(mp4)


if __name__ == "__main__":
    main()
