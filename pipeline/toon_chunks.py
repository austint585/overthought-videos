"""Render a toon_episode in chunks of frames, each chunk in a fresh process, then encode once (Dec 8 2026).

The one-process render (python toon_episode.py <ep>) holds Python, the frames and x264 at once. On Dec 8 the laptop had
about 2 GB of commit left and that render died twice with an ArrayMemoryError partway through. This writes frames as
PNGs (out/<ep>/frames, delete them after QA), so a crash only loses its chunk, and ffmpeg runs alone at the end.

    python toon_chunks.py <episode> [chunk]      -> out/<episode>/<episode>.mp4
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def worker(name, f0, f1):
    sys.path.insert(0, HERE)
    import toon_episode as E
    import toon2d as T
    from PIL import Image
    ep = E.EPISODES[name]
    x, duration = E.build_timeline(ep, name)
    tracks = E.make_tracks(ep, x, duration)
    rf = getattr(E, "render_" + ep["render"]) if ep.get("render") else E.render_frame
    fdir = os.path.join(HERE, "out", name, "frames")
    surf = T.surface()
    for f in range(f0, min(f1, int(duration * E.FPS))):
        path = os.path.join(fdir, f"{f:05d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 50000:
            continue
        rf(ep, f / E.FPS, f, tracks, surf)
        Image.fromarray(E.T.grade(T.to_array(surf))).save(path, compress_level=1)


def audio(name):
    """The mix and the master in their own process: the 4x-oversampled limiter leaves the process holding over a GB,
    which starved the frame workers when the parent did it (Dec 8)."""
    sys.path.insert(0, HERE)
    import toon_episode as E
    import common
    ep = E.EPISODES[name]
    x, duration = E.build_timeline(ep, name)
    common.master_wav(E.mix(ep, x, duration), os.path.join(HERE, "out", name, f"{name}.wav"), duration)


def main():
    name = sys.argv[1]
    chunk = int(sys.argv[2]) if len(sys.argv) > 2 else 150
    sys.path.insert(0, HERE)
    out_dir =os.path.join(HERE, "out", name)
    fdir = os.path.join(out_dir, "frames")
    os.makedirs(fdir, exist_ok=True)
    wav = os.path.join(out_dir, f"{name}.wav")
    r = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {HERE!r}); import toon_episode as E; "
                        f"ep = E.EPISODES[{name!r}]; x, d = E.build_timeline(ep, {name!r}); print(int(d * E.FPS), d)"],
                       capture_output=True, text=True, check=True)
    n, duration = int(r.stdout.split()[-2]), float(r.stdout.split()[-1])
    FPS = 30
    for f0 in range(0, n, chunk):
        r = subprocess.run([sys.executable, __file__, "--worker", name, str(f0), str(f0 + chunk)])
        if r.returncode:
            sys.exit(f"chunk {f0} failed ({r.returncode}); rerun to resume")
        print(f"frames {f0}..{min(n, f0 + chunk)} of {n}", flush=True)
    if subprocess.run([sys.executable, __file__, "--audio", name]).returncode:
        sys.exit("audio failed")
    mp4 = os.path.join(out_dir, f"{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fdir, "%05d.png"),
                    "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-threads", "4",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", mp4], check=True)
    print(f"{mp4}  {duration:.1f} s, {n} frames")


if __name__ == "__main__":
    if sys.argv[1] == "--audio":
        audio(sys.argv[2])
    elif sys.argv[1] == "--worker":
        worker(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        main()
