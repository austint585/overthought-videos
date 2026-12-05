"""Design a new character voice (Dec 3 2026). Fish Drama 3 with no reference, given only a written description,
invents a voice and returns it full band; that clip then becomes the character's reference for every take
(render_cutscene.DESIGNED, vendor/voices/<name>.wav). No real person is cloned.

    python design_voice.py <name> "<description>" "<sample text>" [n]

Writes n candidates to out/voice_design/<name>_<i>.wav and prints each one's length and its energy at 12 to 16 kHz
(ops/director.md wants above -56 dB; dull takes come back near -78). Listen, keep the crispest that fits, and copy it
to vendor/voices/<name>.wav.
"""
import os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scene_voice import tts_scene, RATE   # noqa: E402


def hf_db(pcm):
    """Share of the energy at 12 to 16 kHz, measured the way qa_lines.bands does."""
    from qa_lines import bands
    return bands(np.frombuffer(pcm, np.int16).astype(np.float32) / 32768, RATE)[0]


def main():
    name, desc, text = sys.argv[1:4]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    out = os.path.join(HERE, "out", "voice_design")
    os.makedirs(out, exist_ok=True)
    for i in range(n):
        path = os.path.join(out, f"{name}_{i}.wav")
        if os.path.exists(path):
            print("have", path)
            continue
        pcm = tts_scene("drama-3", f"[{desc}] {text}", [], temperature=0.8, top_p=0.8)
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm)
        print(f"{path}: {len(pcm) / 2 / RATE:.1f} s, 12-16 kHz at {hf_db(pcm):.0f} dB ")


if __name__ == "__main__":
    main()
