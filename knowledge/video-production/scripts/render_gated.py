#!/usr/bin/env python3
"""Fail-stop HyperFrames render: check -> render -> frame count. Nothing runs after a failed step.

Promoted after L-038 and L-050 (LEARNING_LOOP clause 9): twice a render ran after a failed
`hyperframes check` because steps were chained with `;`. This wrapper replaces the hand-written chain:

  1. npx --yes hyperframes@<ver> check --at-transitions <dir>       (telemetry off)
  2. ONLY if exit code 0 AND the output says "Check passed":
     npx --yes hyperframes@<ver> render <dir> --format webm --workers 1 --quiet --fps <fps> -o <out>
  3. the output exists, was written by THIS render (never measure a stale artifact, L-038) and its
     frame count (ffprobe -count_frames) equals round(data-duration * fps) +/- 1.

Duration and fps come from the root element of <dir>/index.html (data-composition-id, data-duration,
data-fps; fps defaults to 30 like HyperFrames). Exit codes: 0 pass, 1 check failed, 2 render failed,
3 output missing/stale/wrong frame count, 4 setup error. Technical evidence only: NEEDS_HUMAN_VIEWING.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

VERSION = "0.9.100"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


class GateError(Exception):
    def __init__(self, code, stage, msg, tail=""):
        super().__init__(msg)
        self.code, self.stage, self.msg, self.tail = code, stage, msg, tail


def run(cmd, env=None):
    """Single subprocess entry point (tests replace it)."""
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def summarize(stdout, stderr):
    """The lines that explain a failure: '✗' findings (+ their location line), verdict and report path.
    hyperframes prints findings on stdout and only progress ('check: craft 3/16') on stderr."""
    out = ANSI.sub("", stdout or "").splitlines()
    keep = []
    for i, ln in enumerate(out):
        if "✗" in ln or ("error" in ln.lower() and "0 error" not in ln):
            keep += out[i:i + 2]
        elif any(k in ln for k in ("Check failed", "Check passed", "Report:")):
            keep.append(ln)
    if keep:
        return "\n".join(dict.fromkeys(x for x in keep if x.strip()))
    err = [ln for ln in ANSI.sub("", stderr or "").splitlines() if not re.search(r"\b\d+/\d+\s*$|check: ", ln)]
    return ("\n".join(out[-25:]) + "\n" + "\n".join(err[-15:])).strip()


def composition_timing(project):
    """(duration_s, fps_str) from the root composition element of index.html."""
    html = (Path(project) / "index.html").read_text(encoding="utf-8")
    tag = next((m.group(0) for m in re.finditer(r"<[a-zA-Z][^>]*>", html) if "data-composition-id" in m.group(0)), None)
    if not tag:
        raise GateError(4, "setup", "index.html has no root element with data-composition-id")
    dur = re.search(r'data-duration\s*=\s*"([\d.]+)"', tag)
    if not dur:
        raise GateError(4, "setup", "root composition element has no data-duration")
    fps = re.search(r'data-fps\s*=\s*"([\d/.]+)"', tag)
    return float(dur.group(1)), (fps.group(1) if fps else "30")


def expected_frames(duration, fps):
    return int(round(duration * float(Fraction(fps))))


def count_frames(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)])
    m = re.search(r"\d+", r.stdout or "")
    if r.returncode != 0 or not m:
        raise GateError(3, "frames", f"ffprobe could not count frames of {path}", (r.stderr or "")[-400:])
    return int(m.group(0))


def gate(project, out, fps=None, version=VERSION, npx="npx", fmt="webm"):
    project, out = Path(project), Path(out)
    if not (project / "index.html").is_file():
        raise GateError(4, "setup", f"{project / 'index.html'} not found")
    duration, decl_fps = composition_timing(project)
    fps = fps or decl_fps
    want = expected_frames(duration, fps)
    env = dict(os.environ, DO_NOT_TRACK="1", HYPERFRAMES_NO_TELEMETRY="1")
    exe = shutil.which(npx) or npx   # Windows: npx.cmd
    hf = [exe, "--yes", f"hyperframes@{version}"]

    r = run([*hf, "check", "--at-transitions", str(project)], env)
    log = ANSI.sub("", (r.stdout or "") + "\n" + (r.stderr or ""))
    if r.returncode != 0 or "Check passed" not in log:
        why = f"exit {r.returncode}" if r.returncode != 0 else 'no "Check passed" in the output'
        raise GateError(1, "check", f"hyperframes check FAILED ({why}); render NOT started (L-038/L-050)",
                        summarize(r.stdout, r.stderr))

    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time() - 1.0   # 1 s slack for coarse filesystem timestamps
    r = run([*hf, "render", str(project), "--format", fmt, "--workers", "1", "--quiet", "--fps", str(fps),
             "-o", str(out)], env)
    if r.returncode != 0:
        raise GateError(2, "render", f"hyperframes render FAILED (exit {r.returncode})", summarize(r.stdout, r.stderr))
    if not out.is_file() or out.stat().st_size == 0:
        raise GateError(3, "output", f"render exited 0 but {out} does not exist or is empty",
                        summarize(r.stdout, r.stderr))
    if out.stat().st_mtime < t0:
        raise GateError(3, "output", f"{out} was not rewritten by this render (stale artifact, L-038)")

    got = count_frames(out)
    if abs(got - want) > 1:
        raise GateError(3, "frames", f"{out}: {got} frames, expected {want} (= round({duration} * {fps})) +/- 1")
    return {"status": "RENDER_GATED_PASS", "output": str(out), "frames": got, "expected_frames": want,
            "duration_s": duration, "fps": str(fps), "hyperframes": version, "check": "Check passed",
            "creative_qa": "NEEDS_HUMAN_VIEWING"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="HyperFrames project directory (contains index.html)")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--fps", help="override the composition fps (default: root data-fps, else 30)")
    ap.add_argument("--version", default=VERSION, help="hyperframes version (pinned)")
    a = ap.parse_args(argv)
    try:
        rep = gate(a.project, a.output, a.fps, a.version)
    except GateError as e:
        print(json.dumps({"status": "FAIL", "stage": e.stage, "error": e.msg}, ensure_ascii=False))
        if e.tail:
            print(e.tail, file=sys.stderr)
        print(f"render_gated: FAIL at {e.stage}: {e.msg}", file=sys.stderr)
        return e.code
    print(json.dumps(rep, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):   # -I ignores PYTHONIOENCODING; '✗' and JSON must be UTF-8 on Windows
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
