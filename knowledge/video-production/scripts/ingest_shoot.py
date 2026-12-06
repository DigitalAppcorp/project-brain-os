#!/usr/bin/env python3
"""Ingest a shoot: inventory every clip and photo so the story can be found in the material (SHOOT_TO_APPROVAL.md §1).
First used on Cantuccio 2026-11-22 (38 clips, 21 photos, 0 errors; flags checked against the known material).

For each video: technical data, a 6-frame contact strip (seeking per frame, never decoding the 4K stream - L-033),
a local whisper.cpp transcript with timestamps (ALL audio is transcribed - L-037) and automatic flags:
  PRUEBA_DE_SONIDO  "uno dos / probando / prueba de sonido / test"  -> never use as content (L-037)
  SIN_VOZ           no speech (only [Música]/[Motor]-type tags)
  ALUCINACION       whisper looped the same token many times -> re-transcribe that stretch with context (L-023)
  CHARLA            several turns / question marks -> candidate conversation (L-047)
For each photo (HEIC/JPG/PNG): converted to JPG + a photo contact sheet (menus, signs: official names - L-051).
Writes shoots/<date>/INVENTARIO.md. Re-running skips what already exists (resume).

  python -I scripts/ingest_shoot.py --date 20261122 --src <camera folder> [--out shoots] [--no-transcribe]
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WHISPER = Path(os.environ.get("LOCALAPPDATA", "")) / "whisper.cpp"
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
# strong: a sound-test phrase anywhere; weak words only count at the start of a short clip
# ("para que vayan probando" = tasting the food: a real false positive on 20261122_163215)
TEST_STRONG = re.compile(r"\b(uno,? dos|probando (el )?(sonido|audio|micro)|prueba de (sonido|audio)|testing,? (uno|one|1))\b", re.I)
TEST_WEAK = re.compile(r"\b(probando|prueba|test|testing)\b", re.I)
TAG_RE = re.compile(r"^\s*[\[\(][^\]\)]*[\]\)]\s*$")


def run(cmd, check=True):
    r = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-600:])
    return r


def probe(f):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,avg_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", str(f)])
    d = json.loads(r.stdout)
    st = d["streams"][0]
    num, den = (st.get("avg_frame_rate") or "0/1").split("/")
    w, h = st.get("width", 0), st.get("height", 0)
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"dur": float(d["format"]["duration"]), "w": w, "h": h, "fps": round(float(num) / float(den or 1), 1)}


def strip(f, dur, dst, n=6):
    """n frames at fixed fractions, each by fast seek, tiled in one row."""
    if dst.exists():
        return
    tmp = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        p = dst.with_name(f"{dst.stem}_{i}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1", "-vf",
             f"scale=180:320:force_original_aspect_ratio=decrease,pad=180:320:(ow-iw)/2:(oh-ih)/2,"
             f"drawtext=fontfile='{FONT}':text='{t:.1f}s':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6", str(p)])
        tmp.append(p)
    args = []
    for p in tmp:
        args += ["-i", str(p)]
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", "".join(f"[{i}:v]" for i in range(n)) + f"hstack=inputs={n}", str(dst)])
    for p in tmp:
        p.unlink()


def whisper_bin():
    for p in WHISPER.rglob("whisper-cli.exe"):
        return p
    return None


def transcribe(f, wav, js, binp, model):
    if js.exists():
        return json.loads(js.read_text(encoding="utf-8"))
    run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    run([str(binp), "-m", str(model), "-l", "es", "-t", "4", "-oj", "-of", str(js.with_suffix("")), "-f", str(wav)])
    wav.unlink(missing_ok=True)
    return json.loads(js.read_text(encoding="utf-8"))


def segments(d):
    out = []
    for s in d.get("transcription", []):
        t = s["text"].strip()
        if t:
            out.append((s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000, t))
    return out


def flags(segs, dur):
    text = " ".join(t for _, _, t in segs)
    fl = []
    head = " ".join(t for a_, _, t in segs if a_ < 6.0)
    if TEST_STRONG.search(text) or (dur <= 15 and TEST_WEAK.search(head)):
        fl.append("PRUEBA_DE_SONIDO")
    if not [t for _, _, t in segs if not TAG_RE.match(t)]:
        fl.append("SIN_VOZ")
    for _, _, t in segs:
        words = re.findall(r"\w+", t.lower())
        if len(words) >= 12 and max(words.count(w) for w in set(words)) / len(words) > 0.6:
            fl.append("ALUCINACION")
            break
    if text.count("?") >= 1 and len(segs) >= 4:
        fl.append("CHARLA")
    return fl


def photos(src, date, out):
    pics = sorted([p for p in src.glob(f"{date}_*") if p.suffix.lower() in (".heic", ".jpg", ".jpeg", ".png")])
    if not pics:
        return []
    pd = out / "fotos"
    pd.mkdir(exist_ok=True)
    done = []
    for p in pics:
        dst = pd / f"{p.stem}.jpg"
        if not dst.exists():
            full = pd / "_full.png"
            # HEIF is a tile grid assembled by a complex filtergraph: decode first, scale in a second step
            run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-frames:v", "1", str(full)])
            run(["ffmpeg", "-v", "error", "-y", "-i", str(full), "-vf", "scale=1080:1080:force_original_aspect_ratio=decrease", "-q:v", "3", str(dst)])
            full.unlink(missing_ok=True)
        done.append(dst)
    return done


def sheet(images, dst, cols=7, w=240, h=320, labels=None):
    if not images:
        return
    args, fc = [], ""
    for k, im in enumerate(images):
        args += ["-i", str(im)]
        lab = (labels[k] if labels else im.stem[-6:]).replace(":", "\\:")
        fc += (f"[{k}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
               f"drawtext=fontfile='{FONT}':text='{lab}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7[v{k}];")
    n = len(images)
    if n == 1:
        fc += "[v0]copy"
    else:
        fc += "".join(f"[v{k}]" for k in range(n)) + f"xstack=inputs={n}:layout=" + \
              "|".join(f"{(k % cols) * w}_{(k // cols) * h}" for k in range(n)) + ":fill=black"
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-frames:v", "1", str(dst)])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="YYYYMMDD prefix of the camera files")
    ap.add_argument("--src", required=True, help="folder with the camera files (<date>_*.mp4 and photos)")
    ap.add_argument("--out", default="shoots")
    ap.add_argument("--no-transcribe", action="store_true")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out) / a.date
    (out / "tiras").mkdir(parents=True, exist_ok=True)
    (out / "transcripciones").mkdir(exist_ok=True)
    binp = whisper_bin()
    model = WHISPER / "models" / "ggml-small.bin"
    can_tx = not a.no_transcribe and binp and model.exists()
    if not can_tx and not a.no_transcribe:
        print("AVISO: whisper.cpp no encontrado; inventario sin transcripciones")
    vids = sorted(src.glob(f"{a.date}_*.mp4"))
    rows, mids, errors = [], [], []
    for i, f in enumerate(vids, 1):
        try:
            info = probe(f)
            tira = out / "tiras" / f"{f.stem}.jpg"
            strip(f, info["dur"], tira)
            mid = out / "tiras" / f"_mid_{f.stem}.jpg"
            if not mid.exists():
                run(["ffmpeg", "-v", "error", "-y", "-ss", f"{info['dur'] / 2:.2f}", "-i", str(f), "-frames:v", "1", "-vf", "scale=240:-2", str(mid)])
            mids.append(mid)
            segs, fl = [], []
            if can_tx:
                js = out / "transcripciones" / f"{f.stem}.json"
                segs = segments(transcribe(f, out / "transcripciones" / f"{f.stem}.wav", js, binp, model))
                fl = flags(segs, info["dur"])
                (out / "transcripciones" / f"{f.stem}.txt").write_text(
                    "\n".join(f"[{a_:7.2f}–{b_:7.2f}] {t}" for a_, b_, t in segs), encoding="utf-8")
            rows.append((i, f, info, fl, segs))
            print(f"{i:02d}/{len(vids)} {f.stem} {info['dur']:.1f}s {' '.join(fl)}", flush=True)
        except Exception as e:  # keep going, but report every failure
            errors.append(f"{f.name}: {e}")
            print(f"ERROR {f.name}: {e}", flush=True)
    sheet(mids, out / "HOJA_CLIPS.jpg", labels=[f"{k:02d} {m.stem[-6:]}" for k, m in enumerate(mids, 1)])
    fotos = photos(src, a.date, out)
    sheet(fotos, out / "HOJA_FOTOS.jpg")
    hh = lambda s: f"{s[9:11]}:{s[11:13]}" if len(s) >= 13 else ""
    md = [f"# Inventario de la grabación {a.date}", "",
          f"{len(vids)} clips · {len(fotos)} fotos · hoja de clips: `HOJA_CLIPS.jpg` · hoja de fotos: `HOJA_FOTOS.jpg`", "",
          "Marcas: **PRUEBA_DE_SONIDO** (nunca usar) · **SIN_VOZ** · **ALUCINACION** (retranscribir ese tramo con contexto) · **CHARLA** (posible conversación con clientes)", "",
          "| # | Clip | Hora | Dur. | Formato | Marcas | Qué se dice (inicio) |", "|---|---|---|---|---|---|---|"]
    for i, f, info, fl, segs in rows:
        said = " ".join(t for _, _, t in segs if not TAG_RE.match(t))[:160].replace("|", "/")
        md.append(f"| {i} | `{f.stem}` | {hh(f.stem)} | {info['dur']:.1f} s | {info['w']}×{info['h']} {info['fps']} fps | "
                  f"{' '.join(fl)} | {said} |")
    md += ["", "Tiras de 6 fotogramas por clip en `tiras/`; transcripciones completas con tiempos en `transcripciones/`."]
    if errors:
        md += ["", "## Errores", *[f"- {e}" for e in errors]]
    (out / "INVENTARIO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"OK {out / 'INVENTARIO.md'}  ({len(errors)} errores)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
