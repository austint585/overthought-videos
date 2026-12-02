"""Voice against music while anyone talks, for a render_cutscene.py episode (Dec 1): the dialogue should sit 12 dB or
more above the bed. python qa_mix.py <episode>"""
import sys, numpy as np
sys.path.insert(0, ".")
import render_cutscene as R
from common import SR, new_track, add
ep = R.EPISODES[sys.argv[1]]
R.voice_lines(ep, "out/" + sys.argv[1])
dur = R.timeline(ep)
full = R.mix(ep, dur)
v = new_track(dur)
for b in ep["beats"]:
    if "say" in b:
        add(v, b["_t0"], R.voice_chain(b["_audio"]), 1.0)
rest = full[:len(v)] - v[:len(full)]
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
talk = np.abs(v) > 0
win = int(0.4 * SR)
vs, rs = [], []
for i in range(0, len(v) - win, win):
    a, b = v[i:i + win], rest[i:i + win]
    if db(a) > -40:
        vs.append(db(a)); rs.append(db(b))
print(f"while talking: voice {np.median(vs):.1f} dB, music+fx {np.median(rs):.1f} dB, gap {np.median(vs) - np.median(rs):.1f} dB (want 12+)")
print(f"loudest non-voice 0.4 s window {max(db(rest[i:i+win]) for i in range(0, len(rest)-win, win)):.1f} dB; voice peak window {max(vs):.1f}")
