"""Final gate for a render_cutscene.py episode's MP4 (Dec 1, ops/director.md section 6).

python qa_final.py <episode> [mp4]

Checks:
- length 12 to 45 s, and the file under 40 MB
- integrated loudness -14 +/- 1 LUFS and true peak at or under -0.9 dBTP (ffmpeg ebur128)
- qa_audio's steady-tone test
- the MP4's own Whisper transcript holds every scripted word
- writes a frame sheet (one frame a second) next to the MP4 to look at

Prints PASS or the failures.
"""
import os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def loudness(mp4):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s*(-?[\d.]+) LUFS", txt).group(1))
    tp = float(re.search(r"Peak:\s*(-?[\d.]+) dBFS", txt).group(1))
    return i, tp


def main(name, mp4=None):
    import render_cutscene as R
    import qa_lines
    ep = R.EPISODES[name]
    mp4 = mp4 or os.path.join(R.ROOT, "out", name, f"{name}.mp4")
    fails = []
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout)
    mb = os.path.getsize(mp4) / 1e6
    if not 12 <= dur <= 45:
        fails.append(f"length {dur:.1f} s")
    if mb > 40:
        fails.append(f"{mb:.0f} MB")
    i, tp = loudness(mp4)
    if abs(i + 14) > 1:
        fails.append(f"loudness {i:.1f} LUFS")
    if tp > -0.9:
        fails.append(f"true peak {tp:.1f}")
    qa = subprocess.run([sys.executable, os.path.join(HERE, "qa_audio.py"), mp4], capture_output=True, text=True).stdout
    tone = "no steady tones" in qa
    if not tone:
        fails.append("steady tone: " + qa.strip().splitlines()[-1])
    # transcript of the finished MP4
    from faster_whisper import WhisperModel
    wav = mp4[:-4] + "_qa16k.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", wav], check=True)
    import soundfile as sf
    x, _ = sf.read(wav)
    os.remove(wav)
    m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=os.path.join(R.ROOT, "vendor", "whisper"))
    segs, _ = m.transcribe(x.astype(np.float32), language="en", beam_size=5)
    heard = " ".join(s.text for s in segs)
    got = qa_lines.words(heard)
    want = [w for b in ep["beats"] if "say" in b for w in qa_lines.words(b["say"])]
    miss = [w for w in want if not qa_lines.heard_ok(w, got)]
    if miss:
        fails.append("not heard: " + ", ".join(miss))
    sheet = mp4[:-4] + "_sheet.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vf", "fps=1,scale=270:-2,tile=6x4", "-frames:v", "1",
                    sheet], check=True)
    print(f"{os.path.basename(mp4)}: {dur:.2f} s, {mb:.1f} MB, {i:.1f} LUFS, true peak {tp:.1f} dBTP, "
          f"{'no steady tones' if tone else 'TONE'}")
    print("heard:", heard.strip())
    print("sheet:", sheet)
    print("PASS" if not fails else "FAIL: " + "; ".join(fails))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
