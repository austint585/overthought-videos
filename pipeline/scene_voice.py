"""Whole-scene dialogue in one take (Dec 2 2026). Austin: the voices "dont sound smooth it still sounds like robots".

Until now every line was its own Drama 3 call, trimmed and laid on the timeline with a fixed 0.28 s gap, so no line
ever heard the one before it: same energy on every reply, same gap after every question. Fish's multi-speaker mode
takes the whole script with <|speaker:N|> tags and one reference per speaker, so the replies are performed as a
conversation (timing, pitch answering pitch). s3-pro (Dec 2026, #3 on the Artificial Analysis arena at 1342, against
1282 for drama-3) and drama-3 both support it.

    python scene_voice.py <episode> [model ...]     -> out/<episode>/scene_<model>.wav (+ .json with word times)
    python scene_voice.py <episode> s3-pro:v2       -> out/<episode>/scene_s3-pro_v2.wav (a retake; the old one stays)

Dec 3 (Austin: the voice "sounds slow and unrealistic"). Measured against the reels he sent (3.0 to 3.1 words a second
overall, 3.9 while talking, 0.25 to 0.45 s between lines), our takes ran 2.0 to 2.4 overall and 3.4 while talking,
with 0.45 to 1.1 s between lines. Two fixes:
- Acting notes are two or three words ("[dry]", "[casual, sure]"). Stacked mood words ("a tired old doctor, flat and
  dry, bored, calm, clear voice") slowed every line down; short notes read at 3.8 words a second.
- Fish's prosody speed (1.1) garbled words ("watch gym" came back "watched jim"), so it stays off. The dead air
  between lines is cut after the take instead: the episode's "turn_gap" in toon_episode.build_timeline.

The cast's designed references (render_cutscene.DESIGNED) are reused, so each character keeps their voice. Whisper
then times every word so the line boundaries, captions and lip-sync come from the take itself.
"""
import json, os, sys, wave
import msgpack
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from fish_worker import api_key   # noqa: E402

API = "https://api.fish.audio/v1/tts"
RATE = 44100


def scene_text(beats, order):
    """The script with speaker tags. Acting notes stay in (both models read bracketed notes as direction)."""
    parts = []
    for b in beats:
        if "say" in b:
            parts.append(f"<|speaker:{order.index(b['who'])}|>{b['say']}")
    return "".join(parts)


def tts_scene(model, text, refs, temperature=0.7, top_p=0.7):
    import urllib.request, urllib.error, time
    body = msgpack.packb({"text": text, "references": refs,
                          "format": "pcm", "sample_rate": RATE, "latency": "normal", "normalize": True,
                          "temperature": temperature, "top_p": top_p, "chunk_length": 300,
                          "condition_on_previous_chunks": True})
    key = api_key()
    for attempt in range(4):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/msgpack", "model": model})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = e.read()[:400].decode("utf-8", "replace")
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(3 * 2 ** attempt)
                continue
            sys.exit(f"fish {model}: HTTP {e.code}: {msg}")
    sys.exit(f"fish {model}: no answer")


def write_wav(path, pcm):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def word_times(path):
    """Whisper word timings of the take (the same local model the QA uses)."""
    import whisper_timed
    return whisper_timed.words(path)


def main():
    import render_cutscene as rc
    ep_name = sys.argv[1]
    models = sys.argv[2:] or ["s3-pro"]
    ep = rc.EPISODES[ep_name]
    voices = {c["name"]: c["voice"] for c in ep["cast"]}
    order = []
    for b in ep["beats"]:
        if "say" in b and b["who"] not in order:
            order.append(b["who"])
    refs = []
    for who in order:
        v = voices[who]
        refs.append([{"audio": open(rc.ref_clip(v), "rb").read(), "text": rc.DESIGNED.get(v, rc.REF_TEXT)}])
    text = scene_text(ep["beats"], order)
    out_dir = os.path.join(ROOT, "out", ep_name)
    os.makedirs(out_dir, exist_ok=True)
    for spec in models:
        model, _, tag = spec.partition(":")                 # "s3-pro:v2" -> scene_s3-pro_v2.wav (a retake beside the old)
        out = os.path.join(out_dir, f"scene_{model}{'_' + tag if tag else ''}.wav")
        if os.path.exists(out):
            print("have", out)
            continue
        pcm = tts_scene(model, text, refs)
        write_wav(out, pcm)
        print(f"{model}: {len(pcm) / 2 / RATE:.1f} s -> {out}  ({len(text.encode())} bytes of text)")


if __name__ == "__main__":
    main()
