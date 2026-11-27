#!/usr/bin/env python3
"""Fast timestamped filmstrip of a clip range, by seeking each instant (L-013 / L-033).

Never use `-vf fps=N` on long 4K/60 phone clips to sample frames: it decodes every frame
(a 120 s clip took >10 min). This tool seeks each timestamp (`-ss` before `-i`), so cost
scales with the number of samples, not the clip length. Use it to choose hero shots with
dense sampling (L-016) and to review seams.

  python -I filmstrip.py CLIP.mp4 --start 0 --end 12 --step 0.5 --out strip.jpg [--cols 12] [--width 200]
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

FONT = "C\\:/Windows/Fonts/arialbd.ttf"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=12)
    ap.add_argument("--width", type=int, default=200)
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        ap.error("ffmpeg required")
    times, t = [], a.start
    while t <= a.end + 1e-6:
        times.append(round(t, 3))
        t += a.step
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(times):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", a.clip, "-frames:v", "1", "-vf",
                            f"scale={a.width}:-2,drawtext=fontfile='{FONT}':text='{t:.2f}':fontsize=20:fontcolor=yellow:"
                            f"box=1:boxcolor=black@0.7:x=3:y=3", str(Path(d) / f"f_{i:03d}.jpg")], check=True)
        rows = -(-len(times) // a.cols)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(Path(d) / "f_%03d.jpg"),
                        "-vf", f"tile={a.cols}x{rows}:padding=2", "-frames:v", "1", a.out], check=True)
    print(f"{len(times)} frames -> {a.out}")


if __name__ == "__main__":
    main()
