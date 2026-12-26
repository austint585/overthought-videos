"""One-take narration for One Brain Cell (Dec 22 2026). python braincell_voice.py <episode> <take tag>"""
import os, sys, json   # FISH_MODEL=s3-pro-free when the API credit is out (free tier: non-commercial use only)
import numpy as np
from scene_voice import tts_scene, write_wav, RATE
from braincell_scripts import EPISODES
HERE = os.path.dirname(os.path.abspath(__file__))
REF_TEXT = ("Here is what we know so far. There are two of them, there is one of these, and nobody involved has thought about it "
            "for even a second. The results have been, frankly, impressive.")
ep, tag = sys.argv[1], sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "vendor", "voices", "narrator_v1.wav")
text = " ".join(EPISODES[ep]["lines"])
pcm = tts_scene(os.environ.get("FISH_MODEL", "s3-pro"), "[dry, deadpan, brisk] " + text, [{"audio": open(ref, "rb").read(), "text": REF_TEXT}])
out = os.path.join(HERE, "out", "braincell", f"{ep}_{tag}.wav")
write_wav(out, pcm)
from toon_episode import whisper_words
ws = whisper_words(out)
json.dump(ws, open(out[:-4] + ".json", "w"), indent=1)
d = len(pcm) / 2 / RATE
print(out, f"{d:.1f} s, {len(ws)/d:.2f} words/s")
print(" ".join(w[0] for w in ws))
