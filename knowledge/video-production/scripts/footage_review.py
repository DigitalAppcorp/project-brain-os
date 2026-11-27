#!/usr/bin/env python3
"""Footage review: the agent's substitute "eyes and ears" for raw clips.

For each clip: ffprobe triage (VFR, HDR, rotation, audio), a contact sheet of
evenly sampled frames (HDR tone-mapped for viewing), a waveform image, scene
changes, silences and EBU R128 loudness. Writes per-clip JSON plus REVIEW.md.

It does NOT watch motion or listen to audio: it produces evidence for an
editor's judgement and lists what still needs human viewing.
Requires ffmpeg/ffprobe on PATH. Standard library only.
"""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.mkv', '.avi', '.mts', '.m2ts', '.webm', '.3gp'}
HDR_TRANSFERS = {'arib-std-b67': 'HLG', 'smpte2084': 'PQ'}
TONEMAP = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,'
           'tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')


def run(cmd):
    return subprocess.run(cmd, text=True, encoding='utf-8', errors='replace',
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def ratio(value):
    try:
        num, den = value.split('/')
        return float(num) / float(den) if float(den) else 0.0
    except (ValueError, AttributeError):
        return 0.0


def probe(path):
    out = run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)])
    data = json.loads(out.stdout or '{}')
    v = next((s for s in data.get('streams', []) if s.get('codec_type') == 'video'), None)
    a = next((s for s in data.get('streams', []) if s.get('codec_type') == 'audio'), None)
    info = {'duration': float(data.get('format', {}).get('duration') or 0)}
    if v:
        r, avg = ratio(v.get('r_frame_rate')), ratio(v.get('avg_frame_rate'))
        rotation = 0
        for sd in v.get('side_data_list', []) or []:
            if 'rotation' in sd:
                rotation = int(float(sd['rotation']))
        rotation = rotation or int(v.get('tags', {}).get('rotate', 0) or 0)
        info['video'] = {
            'codec': v.get('codec_name'), 'width': v.get('width'), 'height': v.get('height'),
            'fps_nominal': round(r, 3), 'fps_avg': round(avg, 3),
            'vfr_suspected': bool(r and avg and abs(r - avg) / r > 0.01),
            'pix_fmt': v.get('pix_fmt'), 'color_transfer': v.get('color_transfer'),
            'hdr': HDR_TRANSFERS.get(v.get('color_transfer', '')),
            'field_order': v.get('field_order', 'unknown'), 'rotation': rotation,
        }
    if a:
        info['audio'] = {'codec': a.get('codec_name'), 'channels': a.get('channels'),
                         'sample_rate': a.get('sample_rate')}
    return info


def contact_sheet(path, info, out_dir, frames, cols):
    dur = info['duration']
    if not dur or 'video' not in info:
        return [], None
    frame_dir = out_dir / 'frames'
    frame_dir.mkdir(parents=True, exist_ok=True)
    pre = TONEMAP if info['video'].get('hdr') else ''
    times = [round(dur * (i + 0.5) / frames, 2) for i in range(frames)]
    for i, t in enumerate(times):
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', str(path), '-frames:v', '1',
             '-vf', pre + 'scale=480:-2', str(frame_dir / f'f_{i:03d}.jpg')])
    rows = -(-frames // cols)
    sheet = out_dir / 'contact_sheet.jpg'
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', '1', '-i', str(frame_dir / 'f_%03d.jpg'),
         '-vf', f'tile={cols}x{rows}:padding=4:margin=4', '-frames:v', '1', str(sheet)])
    return times, sheet if sheet.exists() else None


def analyse_audio(path, out_dir, noise_db, min_silence):
    res = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-vn', '-af',
               f'silencedetect=n={noise_db}dB:d={min_silence},ebur128=peak=true', '-f', 'null', '-'])
    log = res.stderr
    starts = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', log)]
    ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    silences = [[round(s, 2), round(e, 2)] for s, e in zip(starts, ends)]
    if len(starts) > len(ends):
        silences.append([round(starts[-1], 2), None])
    summary = log[log.rfind('Summary:'):] if 'Summary:' in log else ''
    def grab(pattern):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None
    loud = {'integrated_lufs': grab(r'I:\s+(-?[\d.]+) LUFS'), 'lra_lu': grab(r'LRA:\s+(-?[\d.]+) LU'),
            'true_peak_dbfs': grab(r'Peak:\s+(-?[\d.]+) dBFS')}
    wave = out_dir / 'waveform.png'
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-filter_complex',
         'aformat=channel_layouts=mono,showwavespic=s=1600x200', '-frames:v', '1', str(wave)])
    return silences, loud, wave if wave.exists() else None


def scenes(path, threshold, full=False):
    # Default: keyframes only (L-013). Full decode of 4K/60 phone footage took ~6x real time.
    skip = [] if full else ['-skip_frame', 'nokey']
    res = run(['ffmpeg', '-hide_banner', '-nostats', *skip, '-i', str(path), '-an', '-vf',
               f"scale=320:-2,select='gt(scene,{threshold})',showinfo", '-f', 'null', '-'])
    return [round(float(t), 2) for t in re.findall(r'pts_time:([\d.]+)', res.stderr)]


def flags(info):
    out = []
    v, a = info.get('video'), info.get('audio')
    if not v:
        out.append('NO_VIDEO_STREAM')
    else:
        if v['vfr_suspected']:
            out.append('VFR: normalise to CFR on export')
        if v['hdr']:
            out.append(f"HDR {v['hdr']}: tone-map to SDR bt709")
        if v['rotation']:
            out.append(f"rotation {v['rotation']} deg in metadata")
        if v['field_order'] not in ('progressive', 'unknown'):
            out.append('interlaced: deinterlace (bwdif)')
    if not a:
        out.append('NO_AUDIO')
    loud = info.get('loudness') or {}
    if loud.get('integrated_lufs') is not None and loud['integrated_lufs'] < -30:
        out.append('very quiet audio (< -30 LUFS)')
    if loud.get('true_peak_dbfs') is not None and loud['true_peak_dbfs'] > -0.5:
        out.append('possible clipping (peak > -0.5 dBFS)')
    # L-014 (retired) / L-022: high room/kitchen noise floor; absolute -35 dB silence detection finds nothing.
    if a and loud.get('lra_lu') is not None and loud['lra_lu'] < 5 and not info.get('silences_s'):
        out.append('FLAT_DYNAMICS (LRA < 5 LU, no silences at -35 dB): high noise floor - use a threshold relative to the measured floor (p10 + ~4 dB) and confirm with the transcript (L-022)')
    return out


def collect(inputs):
    files = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            files += sorted(f for f in p.rglob('*') if f.suffix.lower() in VIDEO_EXT)
        elif p.is_file():
            files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('inputs', nargs='+', help='video files or folders')
    ap.add_argument('--out', type=Path, required=True, help='review output folder')
    ap.add_argument('--frames', type=int, default=12)
    ap.add_argument('--cols', type=int, default=4)
    ap.add_argument('--scene', type=float, default=0.3, help='scene-change threshold 0..1')
    ap.add_argument('--silence-db', type=float, default=-35)
    ap.add_argument('--silence-min', type=float, default=0.5)
    ap.add_argument('--full-scenes', action='store_true', help='decode every frame for scene changes (slow on 4K)')
    ap.add_argument('--resume', action='store_true', help='skip clips that already have review.json')
    args = ap.parse_args()
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        ap.error('ffmpeg and ffprobe are required on PATH')
    files = collect(args.inputs)
    if not files:
        ap.error('no video files found')
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for idx, f in enumerate(files, 1):
        clip_dir = args.out / f'{idx:02d}_{re.sub(r"[^A-Za-z0-9_.-]", "_", f.stem)[:40]}'
        clip_dir.mkdir(parents=True, exist_ok=True)
        if args.resume and (clip_dir / 'review.json').is_file():
            info = json.loads((clip_dir / 'review.json').read_text(encoding='utf-8'))
            sheet = clip_dir / 'contact_sheet.jpg'
            rows.append((idx, f, clip_dir, info, sheet if sheet.exists() else None))
            print(f'[{idx}/{len(files)}] {f.name}: resumed', flush=True)
            continue
        info = probe(f)
        times, sheet = contact_sheet(f, info, clip_dir, args.frames, args.cols)
        info['sheet_times_s'] = times
        info['scene_changes_s'] = scenes(f, args.scene, args.full_scenes) if 'video' in info else []
        info['scene_precision'] = 'every frame' if args.full_scenes else 'keyframes only'
        if 'audio' in info:
            info['silences_s'], info['loudness'], _ = analyse_audio(f, clip_dir, args.silence_db, args.silence_min)
        info['flags'] = flags(info)
        info['source'] = str(f)
        info['not_verified'] = ['motion/shake', 'lip-sync', 'voice tone', 'music feel']
        (clip_dir / 'review.json').write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding='utf-8')
        print(f'[{idx}/{len(files)}] {f.name}: {", ".join(info["flags"]) or "no flags"}', flush=True)
        rows.append((idx, f, clip_dir, info, sheet))
    lines = ['# Footage review', '', 'Evidence for editing decisions. Frames are samples, audio is measured not heard.', '',
             '| # | Clip | Dur s | Video | Audio LUFS / peak | Scenes | Silences | Flags |',
             '|---|---|---|---|---|---|---|---|']
    for idx, f, clip_dir, info, sheet in rows:
        v = info.get('video') or {}
        loud = info.get('loudness') or {}
        vtxt = f"{v.get('width')}x{v.get('height')} @{v.get('fps_avg')}" if v else '-'
        atxt = f"{loud.get('integrated_lufs')} / {loud.get('true_peak_dbfs')}" if info.get('audio') else 'none'
        lines.append(f"| {idx} | {f.name} | {info['duration']:.1f} | {vtxt} | {atxt} | "
                     f"{len(info['scene_changes_s'])} | {len(info.get('silences_s', []))} | "
                     f"{'; '.join(info['flags']) or '-'} |")
    (args.out / 'REVIEW.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Review written to {args.out / "REVIEW.md"}')


if __name__ == '__main__':
    main()
