#!/usr/bin/env python3
"""Voice editing tools for noisy real-world footage (kitchens, shops, street).

Promoted from the Cantuccio project after errors repeated (LEARNING_LOOP clause 9):
  levels    windowed RMS with the VALIDATED method (asetnsamples + astats reset=1; L-021)
  jumpcut   speech pieces inside a phrase, cutting valleys below p10 + 35% of the p10-p90 range (L-022)
  locate    find a single spoken word over noise with sliding 3 s whisper windows (L-025)
  roundtrip re-transcribe cut audio in >= 6 s blocks and compare to expected text (L-023)

Evidence only. Tone, intelligibility and lip sync remain NEEDS_HUMAN_LISTENING / VIEWING.
Requires ffmpeg; locate/roundtrip need whisper.cpp (env WHISPER_CLI, WHISPER_MODEL or defaults).
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
CLI = os.environ.get("WHISPER_CLI", str(LOCAL / "whisper.cpp" / "bin-b5907" / "Release" / "whisper-cli.exe"))
MODEL = os.environ.get("WHISPER_MODEL", str(LOCAL / "whisper.cpp" / "models" / "ggml-small.bin"))


def run(cmd):
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def levels(path, win=0.05, start=None, end=None):
    """[(t, rms_dB)] per window. Validated against an on/off fixture (~50 dB range)."""
    n = max(16, int(round(win * 16000)))
    seek = (["-ss", str(start)] if start is not None else []) + (["-to", str(end)] if end is not None else [])
    log = run(["ffmpeg", "-hide_banner", "-nostats", *seek, "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", "-af",
               f"asetnsamples=n={n}:p=0,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
               "-f", "null", "-"]).stderr
    out, t = [], None
    for line in log.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1)) + (start or 0)
            continue
        m = re.search(r"RMS_level=(-?[\d.]+|-inf)", line)
        if m and t is not None:
            out.append((round(t, 3), -120.0 if m.group(1) == "-inf" else float(m.group(1))))
    return out


def pct(vals, p):
    v = sorted(vals)
    return v[int(p * (len(v) - 1))] if v else float("nan")


def jumpcut(lv, a, b, quiet, min_gap=0.22, pad=0.06, min_piece=0.2):
    """Split [a,b] into speech pieces, removing level valleys below `quiet` lasting >= min_gap."""
    pieces, start, run_start = [], a, None
    for t, v in [x for x in lv if a <= x[0] < b] + [(b, 0.0)]:
        if v < quiet:
            run_start = t if run_start is None else run_start
            continue
        if run_start is not None and t - run_start >= min_gap:
            if run_start + pad - start > min_piece:
                pieces.append((round(start, 3), round(run_start + pad, 3)))
            start = t - pad
        run_start = None
    if b - start > min_piece:
        pieces.append((round(start, 3), round(b, 3)))
    return pieces


def norm(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFD", w.lower()) if c.isalnum()) for w in s.split()).strip()


def transcribe(path, start, dur, lang="es"):
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "w.wav"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(path), "-vn", "-ac", "1",
             "-ar", "16000", str(wav)])
        r = run([CLI, "-m", MODEL, "-f", str(wav), "-l", lang, "-t", "4", "-oj", "-of", str(Path(d) / "w")])
        js = Path(d) / "w.json"
        if not js.exists():
            sys.exit(f"whisper failed: {r.stderr[-400:]}")
        return " ".join(x["text"].strip() for x in json.loads(js.read_text(encoding="utf-8"))["transcription"])


def heard(w, i, x, g, thr=0.72):
    """Fuzzy presence: ASR mangles proper nouns ('Cantuccio'->'cantucho', 'Chef Gaudo'->'chewado').
    A word counts if it, or it joined with a neighbour, resembles a heard token or a joined heard pair."""
    cands = set(g) | {a + b for a, b in zip(g, g[1:])}
    probes = {w}
    if i + 1 < len(x):
        probes.add(w + x[i + 1])
    if i > 0:
        probes.add(x[i - 1] + w)
    return any(difflib.SequenceMatcher(None, p, c).ratio() >= thr for p in probes for c in cands)


def cmd_levels(a):
    lv = levels(a.file, a.win, a.start, a.end)
    vals = [v for _, v in lv]
    rep = {"windows": len(lv), "p10": round(pct(vals, .1), 1), "p50": round(pct(vals, .5), 1),
           "p90": round(pct(vals, .9), 1), "range_p10_p90": round(pct(vals, .9) - pct(vals, .1), 1),
           "suggested_quiet_dB": round(pct(vals, .1) + 0.35 * (pct(vals, .9) - pct(vals, .1)), 1)}
    print(json.dumps(rep))


def cmd_jumpcut(a):
    lv = levels(a.file, 0.05)
    seg = [v for t, v in lv if a.start <= t < a.end]
    # threshold relative to the noise->voice RANGE, not floor+4 dB: 50 ms windows of noise swing several dB
    # (fixture: floor+4 left noise above threshold). Cantuccio: p10 -22, p90 -8 -> -17 (the -18 that worked).
    quiet = a.quiet if a.quiet is not None else pct(seg, .1) + 0.35 * (pct(seg, .9) - pct(seg, .1))
    pieces = jumpcut(lv, a.start, a.end, quiet, a.min_gap, a.pad)
    kept = sum(y - x for x, y in pieces)
    print(json.dumps({"quiet_dB": round(quiet, 1), "pieces": pieces, "kept_s": round(kept, 2),
                      "removed_s": round((a.end - a.start) - kept, 2)}))


def cmd_locate(a):
    aliases = [norm(x) for x in (a.aliases.split(",") if a.aliases else [a.word])]
    hits = []
    for k in range(a.steps):
        s = round(max(0.0, a.approx - 2.0 + 0.5 * k), 2)
        txt = transcribe(a.file, s, 3.0, a.lang)
        ok = any(al and al in norm(txt).replace(" ", "") for al in aliases)
        hits.append({"start": s, "heard": ok, "text": txt[:60]})
    on = [h["start"] for h in hits if h["heard"]]
    rep = {"word": a.word, "windows_heard": on, "hits": hits}
    if len(on) >= 2:
        rep.update(zone=[max(on), round(min(on) + 3.0, 2)], verdict="LOCATED")
    else:
        rep["verdict"] = "LOW_CONFIDENCE" if on else "NOT_FOUND"   # one window only is not enough (L-025)
    print(json.dumps(rep, ensure_ascii=False))


def cmd_roundtrip(a):
    blocks = [tuple(map(float, b.split(":"))) for b in a.blocks.split(",")]
    expect = a.expect.split("|") if a.expect else [None] * len(blocks)
    out = []
    for (s, e), exp in zip(blocks, expect):
        if e - s < 6.0:
            print(f"warning: block {s}-{e} shorter than 6 s - whisper may hallucinate (L-023)", file=sys.stderr)
        got = transcribe(a.file, s, e - s, a.lang)
        row = {"block": [s, e], "heard": got}
        if exp:
            g, x = norm(got).split(), norm(exp).split()
            row["missing_words"] = [w for i, w in enumerate(x) if not heard(w, i, x, g)]
            row["coverage"] = round(1 - len(row["missing_words"]) / max(1, len(x)), 2)
            row["verdict"] = "PASS_EVIDENCE" if row["coverage"] >= 0.8 else "CHECK"
        out.append(row)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # -I ignores PYTHONIOENCODING; JSON must be UTF-8 on Windows
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("levels"); p.add_argument("file"); p.add_argument("--win", type=float, default=0.05)
    p.add_argument("--start", type=float); p.add_argument("--end", type=float); p.set_defaults(fn=cmd_levels)
    p = sp.add_parser("jumpcut"); p.add_argument("file"); p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True); p.add_argument("--quiet", type=float)
    p.add_argument("--min-gap", type=float, default=0.22); p.add_argument("--pad", type=float, default=0.06)
    p.set_defaults(fn=cmd_jumpcut)
    p = sp.add_parser("locate"); p.add_argument("file"); p.add_argument("--word", required=True)
    p.add_argument("--approx", type=float, required=True); p.add_argument("--aliases")
    p.add_argument("--steps", type=int, default=7); p.add_argument("--lang", default="es"); p.set_defaults(fn=cmd_locate)
    p = sp.add_parser("roundtrip"); p.add_argument("file"); p.add_argument("--blocks", required=True, help="s:e,s:e")
    p.add_argument("--expect", help="expected text per block, separated by |"); p.add_argument("--lang", default="es")
    p.set_defaults(fn=cmd_roundtrip)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
