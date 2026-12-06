#!/usr/bin/env python3
"""Measure how much of each shot's SUBJECT is covered by the graphics layer (L-036).

Reads the real rendered overlay (WebM/MOV with alpha) and, for sampled frames of each scene,
counts graphics pixels (alpha >= --alpha) that fall inside the annotated subject box.
  covered% = graphics pixels inside the subject box / subject box area
Subject boxes are human annotations measured on gridded frames (x0, y0, x1, y1 in output px):
this tool measures the graphics, it does not detect subjects.

  python -I text_subject_check.py overlay.webm --scenes scenes.json [--max 3.0] [--alpha 0.35]
scenes.json: [{"name": "...", "f0": 0, "f1": 54, "subject": [x0, y0, x1, y1]}, ...]
Exit code 1 if any scene exceeds --max percent.
"""
import argparse
import json
import subprocess
import sys

GW, GH = 108, 192           # analysis grid (10 px cells on a 1080x1920 frame)


def alpha_grid(video, frame, fps):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-ss", f"{frame / fps:.4f}", "-i", video,
                          "-frames:v", "1", "-vf", f"alphaextract,scale={GW}:{GH}:flags=area,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < GW * GH:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{frame / fps:.4f}", "-i", video, "-frames:v", "1",
                              "-vf", f"alphaextract,scale={GW}:{GH}:flags=area,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
    return raw


def covered(raw, box, w, h, thr):
    x0, y0, x1, y1 = box
    cx0, cy0 = int(x0 / w * GW), int(y0 / h * GH)
    cx1, cy1 = max(cx0 + 1, int(x1 / w * GW)), max(cy0 + 1, int(y1 / h * GH))
    cells = hits = 0
    for y in range(cy0, min(cy1, GH)):
        for x in range(cx0, min(cx1, GW)):
            cells += 1
            hits += raw[y * GW + x] >= thr * 255
    return 100.0 * hits / max(1, cells)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("overlay")
    ap.add_argument("--scenes", required=True)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--max", type=float, default=3.0, help="max percent of the subject box that graphics may cover")
    ap.add_argument("--alpha", type=float, default=0.35, help="alpha counted as covering (soft plates below are ignored)")
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--size", default="1080x1920")
    a = ap.parse_args()
    w, h = map(int, a.size.split("x"))
    scenes = json.load(open(a.scenes, encoding="utf-8"))
    worst, bad = [], 0
    for sc in scenes:
        n = sc["f1"] - sc["f0"]
        frames = [sc["f0"] + int(n * (k + 1) / (a.samples + 1)) for k in range(a.samples)]
        vals = [covered(alpha_grid(a.overlay, f, a.fps), sc["subject"], w, h, a.alpha) for f in frames]
        m = max(vals)
        ok = m <= a.max
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {sc.get('name', ''):24s} subject {sc['subject']}  max covered {m:5.1f}%  "
              f"samples {[round(v, 1) for v in vals]}")
        worst.append(m)
    print(json.dumps({"scenes": len(scenes), "failing": bad, "worst_percent": round(max(worst), 1) if worst else 0}))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
