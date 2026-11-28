"""Fish Audio narration worker (Drama 3, Nov 24 2026: Austin found it through @jesserurka's reel). Same job file as
cb_worker.py and qwen_worker.py, so narrate_cb's take choice, voice_fix and qa_voice treat it like any other engine:

python fish_worker.py job.json
  {"ref": "<reference wav>", "ref_text": "<its exact words>", "model": "drama-3", "direction": "[calm, dry narrator]",
   "items": [{"text": ..., "out": "<wav>", "seed": 7}, ...]}

Drama 3 is a 35B model that needs about 48 GB of VRAM, so it runs on Fish's servers, not this laptop. The voice is
cloned per request from our own synthetic reference clip (Kokoro's am_michael, the same one Chatterbox uses), never
from a real person and never from a Fish library voice. "direction" is Drama 3's bracketed acting note; it goes in
front of every line that doesn't open with a note of its own, and is not spoken. narrate_cb sends the script line
with its notes left in and strips them everywhere else. Fish has no seed parameter: every call samples fresh, so the seed only names
the file. Skips items whose wav exists.

The key comes from FISH_API_KEY or ~/.overthought/fish_key.txt and is never printed. Billing is per UTF-8 byte of
text: drama-3 $10 per million through Nov 30 2026 and $50 after; s2.1-pro-free costs nothing. An 8-line shootout
with retakes is a few thousand bytes, well under a cent.
"""
import json, os, sys, time, wave
import urllib.error, urllib.request
import msgpack

API = "https://api.fish.audio/v1/tts"
RATE = 44100
PRICE = {"drama-3": 10.0, "s2.1-pro": 15.0, "s2-pro": 15.0, "s2.1-pro-free": 0.0}    # USD per million bytes (Nov 24)

def api_key():
    k = os.environ.get("FISH_API_KEY", "").strip()
    if not k:
        p = os.path.join(os.path.expanduser("~"), ".overthought", "fish_key.txt")
        if not os.path.exists(p):
            sys.exit("fish: no API key. Save it in ~/.overthought/fish_key.txt")
        k = open(p, encoding="utf-8").read().strip()
    return k

def tts(key, model, text, ref_audio, ref_text):
    """Raw 16-bit mono PCM at RATE. PCM rather than wav: a streamed wav header can't know its own length."""
    body = msgpack.packb({"text": text, "references": [{"audio": ref_audio, "text": ref_text}],
                          "format": "pcm", "sample_rate": RATE, "latency": "normal", "normalize": True})
    for attempt in range(4):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/msgpack", "model": model})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf-8", "replace")
            if e.code == 402:
                sys.exit(f"fish: 402 for {model}: the account has no API credit. Paid models (drama-3) need credit "
                         "added under API billing on fish.audio; s2.1-pro-free works without it.")
            if e.code == 401:
                sys.exit("fish: 401, the API key was refused")
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(3 * 2 ** attempt)
                continue
            sys.exit(f"fish: HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(3 * 2 ** attempt)
                continue
            sys.exit(f"fish: network error: {e}")

def main(job_path):
    job = json.load(open(job_path))
    model = job.get("model", "drama-3")
    direction = job.get("direction", "").strip()
    ref_audio = open(job["ref"], "rb").read()
    ref_text = job["ref_text"]
    key = api_key()
    sent = 0
    for it in job["items"]:
        if os.path.exists(it["out"]):
            continue
        text = it["text"]
        if direction and not text.lstrip().startswith("["):           # a line's own opening note replaces the default
            text = f"{direction} {text}"
        t = time.time()
        pcm = tts(key, model, text, ref_audio, ref_text)
        if len(pcm) < RATE // 2:                                   # under a quarter second of audio: not a real take
            sys.exit(f"fish: {model} returned {len(pcm)} bytes for: {it['text']}")
        with wave.open(it["out"], "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes(pcm)
        sent += len(text.encode("utf-8"))
        print(f"fish {model}: {len(pcm) / 2 / RATE:.1f} s in {time.time() - t:.1f} s  {os.path.basename(it['out'])}", flush=True)
    if sent:
        print(f"fish {model}: {sent} bytes billed, about ${sent / 1e6 * PRICE.get(model, 50.0):.4f}", flush=True)

if __name__ == "__main__":
    main(sys.argv[1])
