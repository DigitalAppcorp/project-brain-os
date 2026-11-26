#!/usr/bin/env python3
"""Motion trace: per-frame position of visible content around a seam.

Turns lessons L-001/L-002 into a check. For every frame in a window it reports the
bounding box of content brighter than the background (via cropdetect), then:
  - flags EMPTY frames (nothing visible: the dead-frame bug),
  - finds the cut (--cut seconds preferred; else largest position jump, which
    misfires on blurred/zoom seams - L-008),
  - compares exit velocity (last frame before the cut) with entry velocity
    (first frame after it): ratio outside 0.8..1.25 is a WARN (L-002),
  - reports direction on both sides.
Evidence only: smoothness at real speed still needs human viewing.
Standard library + ffmpeg/ffprobe.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys


def trace(path, start, end, threshold):
    vf = (f"format=gray,lut=y='if(gt(val\\,{threshold})\\,255\\,0)',"
          "cropdetect=limit=0.05:round=2:reset=1,metadata=print")
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-ss', str(start), '-t', str(end - start),
           '-i', str(path), '-vf', vf, '-f', 'null', '-']
    log = subprocess.run(cmd, text=True, encoding='utf-8', errors='replace',
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE).stderr
    frames, cur = [], None
    for line in log.splitlines():
        m = re.search(r'pts_time:([\d.]+)', line)
        if m:
            cur = {'t': round(float(m.group(1)) + start, 3)}
            frames.append(cur)
            continue
        m = re.search(r'lavfi\.cropdetect\.(x1|x2|y1|y2)=(\d+)', line)
        if m and cur is not None:
            cur[m.group(1)] = int(m.group(2))
    return frames


def analyse(frames, width, cut_frame=None):
    rows = []
    for i, f in enumerate(frames):
        empty = not all(k in f for k in ('x1', 'x2')) or f['x2'] <= f['x1'] or f['x1'] >= width - 2
        rows.append({'i': i, 't': f['t'], 'x1': f.get('x1'), 'cx': None if empty else (f['x1'] + f['x2']) / 2,
                     'cy': None if empty else (f.get('y1', 0) + f.get('y2', 0)) / 2, 'empty': empty})
    for prev, row in zip(rows, rows[1:]):
        row['dx'] = None if prev['empty'] or row['empty'] else row['x1'] - prev['x1']
    report = {'frames': len(rows), 'empty_frames': [r['t'] for r in rows if r['empty']]}
    moves = [r for r in rows if r.get('dx') is not None]
    if not moves:
        report['verdict'] = 'NO_MOTION_DATA'
        return rows, report
    cut = next((r for r in rows if r['i'] == cut_frame), None) if cut_frame is not None else \
        max(moves, key=lambda r: abs(r['dx']))
    before = [r for r in moves if r['i'] < cut['i'] and r['dx'] != 0]
    after = [r for r in moves if r['i'] > cut['i'] and r['dx'] != 0]
    report['cut_t'] = cut['t']
    if before and after:
        v_out, v_in = before[-1]['dx'], after[0]['dx']
        ratio = abs(v_in) / abs(v_out) if v_out else float('inf')
        report.update({'exit_px_per_frame': v_out, 'entry_px_per_frame': v_in,
                       'speed_ratio': round(ratio, 2),
                       'same_direction': (v_out > 0) == (v_in > 0)})
    problems = []
    if report['empty_frames']:
        problems.append('EMPTY_FRAMES')
    if 'speed_ratio' in report and not 0.8 <= report['speed_ratio'] <= 1.25:
        problems.append('SPEED_MISMATCH')
    if report.get('same_direction') is False:
        problems.append('DIRECTION_FLIP')
    report['verdict'] = 'PASS_EVIDENCE' if not problems else 'WARN:' + ','.join(problems)
    return rows, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    ap.add_argument('--start', type=float, required=True, help='window start, seconds')
    ap.add_argument('--end', type=float, required=True, help='window end, seconds')
    ap.add_argument('--threshold', type=int, default=25, help='luma counted as content (0-255). Keep it just above the background; raising it turns faint frames into false EMPTY (L-008)')
    ap.add_argument('--cut-frame', type=int, help='index of first frame after the cut, inside the window')
    ap.add_argument('--cut', type=float, help='cut time in seconds (first frame of the incoming side); preferred over auto-detection')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        ap.error('ffmpeg and ffprobe are required on PATH')
    if args.end <= args.start:
        ap.error('--end must be after --start')
    width = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                'stream=width', '-of', 'csv=p=0', args.video],
                               text=True, stdout=subprocess.PIPE).stdout.strip() or 0)
    frames = trace(args.video, args.start, args.end, args.threshold)
    cut_frame = args.cut_frame
    if args.cut is not None:
        cut_frame = next((i for i, f in enumerate(frames) if f['t'] >= args.cut - 1e-3), None)
    rows, report = analyse(frames, width, cut_frame)
    if args.json:
        print(json.dumps({'report': report, 'rows': rows}, indent=2))
    else:
        for r in rows:
            print(f"{r['i']:3d} t={r['t']:.3f} " + ('EMPTY' if r['empty'] else f"x1={r['x1']} dx={r.get('dx')}"))
        print(json.dumps(report, indent=2))
    return 0 if report['verdict'] == 'PASS_EVIDENCE' else 1


if __name__ == '__main__':
    sys.exit(main())
