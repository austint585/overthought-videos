"""Check every voiced line of a render_cutscene.py episode before any frame is rendered (Dec 1, "make everything crisp"):
the words Whisper hears against the script, the take's bandwidth (energy at 12 to 16 kHz: a 24 kHz reference left
every take at about -78 dB there, dull; a designed full-band voice gives -28 to -45 dB), rumble under 100 Hz,
clipping, and pace.

python qa_lines.py <episode>      prints one row per line and FAIL rows for what needs a retake
"""
import os, re, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "        "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def spell(n):
    """0 to 99 as words, so Whisper's numerals match the script's spelled numbers."""
    n = int(n)
    if n < 20:
        return [ONES[n]]
    return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])


# homophones Whisper can't tell apart (it hears the sound, not the spelling)
_GROUPS = [("gym", "jim"), ("reel", "real"), ("your", "you're"), ("there", "their", "they're"), ("to", "too", "two"), ("its", "it's"),
           ("pie's", "pi", "pies")]          # Dec 19: the gravy scene take heard "Pie's" right, the line takes "Pi is"
SAME = {w: set(g) for g in _GROUPS for w in g}


def heard_ok(w, got):
    return w in got or bool(SAME.get(w, set()) & set(got))


def spell_int(n):
    """0 to 9999 as words ("five hundred", "twenty four")."""
    n = int(n)
    out = []
    if n >= 1000:
        out += spell(n // 1000) + ["thousand"]
        n %= 1000
        if not n:
            return out
    if n >= 100:
        out += [ONES[n // 100], "hundred"]
        n %= 100
        if not n:
            return out
    return out + spell(n)


def spoken(tok):
    """One Whisper token as the words a person says (Dec 5): "500" -> five hundred, "0.08" -> point oh eight,
    "24" -> twenty four, "50-pound" -> fifty pound. Anything else comes back as is."""
    t = tok.lower().replace("’", "'")
    m = re.fullmatch(r"(\d{1,2})(st|nd|rd|th)", t)            # Dec 14: "15th" -> fifteenth (a date said aloud)
    if m:
        ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
               "twelve": "twelfth"}
        w = spell_int(m.group(1))
        last = w[-1]
        w[-1] = ORD.get(last, (last[:-1] + "ieth") if last.endswith("y") else last + "th")
        return [" ".join(w)] if len(w) > 1 else w
    m = re.fullmatch(r"(\d*)\.(\d+)", t)
    if m:
        a = spell_int(m.group(1)) if m.group(1) and int(m.group(1)) else []
        return a + ["point"] + ["oh" if d == "0" else ONES[int(d)] for d in m.group(2)]
    if re.fullmatch(r"1[1-9]\d\d", t) and int(t[2:]):        # Dec 7: a year, "1931" -> nineteen thirty one
        return spell_int(t[:2]) + (["oh"] + spell_int(t[3]) if t[2] == "0" else spell_int(t[2:]))
    if re.fullmatch(r"\d+", t) and int(t) < 10000:
        return spell_int(t)
    return [t]


def words(s):
    out = []
    s = s.replace("%", " percent ")                    # Whisper writes "ten percent" as "10%"
    s = re.sub(r"\[[^\]]*\]", "", s).lower().replace("’", "'").replace("-", " ")
    for w in re.findall(r"\d*\.\d+|[a-z0-9']+", s):
        out += spoken(w)
    return out


def bands(x, sr):
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    fr = np.fft.rfftfreq(len(x), 1 / sr)
    tot = S.sum() + 1e-20
    b = lambda a, c: 10 * np.log10(S[(fr >= a) & (fr < c)].sum() / tot + 1e-12)
    return b(12000, 16000), b(0, 90)


def main(name):
    import render_cutscene as R
    from faster_whisper import WhisperModel
    ep = R.EPISODES[name]
    out_dir = os.path.join(R.ROOT, "out", name)
    R.voice_lines(ep, out_dir)
    m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=os.path.join(R.ROOT, "vendor", "whisper"))
    bad = 0
    for i, b in enumerate(ep["beats"]):
        if "say" not in b:
            continue
        raw, sr = sf.read(b["_raw"])
        raw = raw.mean(1) if raw.ndim > 1 else raw
        hi, lo = bands(raw, sr)
        from scipy.signal import resample_poly
        w16, wsr = sf.read(b["_wav"])
        w16 = (w16.mean(1) if w16.ndim > 1 else w16)
        w16 = resample_poly(w16, 16000, wsr).astype(np.float32)        # an array: this faster_whisper's av can't open paths
        segs, _ = m.transcribe(w16, language="en", beam_size=5)
        heard = " ".join(s.text for s in segs).strip()
        want, got = words(b["say"]), words(heard)
        miss = [w for w in want if not heard_ok(w, got)]
        dur = len(raw) / sr
        wps = len(want) / max(0.3, dur)
        flags = []
        if miss:
            flags.append("words " + ",".join(miss))
        if len(got) > len(want) * 1.4 + 1:
            flags.append("repeated or extra words")
        if hi < -56:
            flags.append(f"dull {hi:.0f} dB at 12-16k")
        if np.abs(raw).max() > 0.995:
            flags.append("clipped")
        if wps > 4.2:
            flags.append(f"rushed {wps:.1f} w/s")
        bad += bool(flags)
        print(f"{'FAIL' if flags else 'ok  '} line{i:02d} {b['who']:8s} {dur:4.1f}s 12-16k {hi:6.1f} <90Hz {lo:6.1f} "
              f"{wps:3.1f} w/s  heard: {heard!r}  {'; '.join(flags)}")
    print("PASS" if not bad else f"{bad} line(s) need a retake: delete their _raw.wav in {out_dir}/voice and rerun")


if __name__ == "__main__":
    main(sys.argv[1])
