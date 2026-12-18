"""Summarize the packaged S01 fixed-view CSV capture, excluding startup frames."""
import argparse
import csv
import json
import math
import statistics
from pathlib import Path


def read_times(path):
    csv.field_size_limit(16 * 1024 * 1024)
    frame_index = None
    with path.open(encoding='utf-8-sig', errors='replace', newline='') as source:
        for row in csv.reader(source):
            if 'FrameTime' in row:
                frame_index = row.index('FrameTime')
                continue
            if frame_index is None or len(row) <= frame_index:
                continue
            if row[0].startswith('['):
                break
            try:
                milliseconds = float(row[frame_index])
            except ValueError:
                continue
            if math.isfinite(milliseconds) and milliseconds > 0:
                yield milliseconds


def summarize(path, skip):
    samples = list(read_times(path))
    frames = samples[skip:]
    if len(frames) < 60:
        raise ValueError(f'Only {len(frames)} usable frames in {path.name}')
    return {
        'source': path.name,
        'capture_frames': len(samples),
        'initial_frames_omitted': skip,
        'sample_frames': len(frames),
        'duration_seconds': round(sum(frames) / 1000, 3),
        'fps': round(1000 / statistics.mean(frames), 2),
        'median_ms': round(statistics.median(frames), 2),
        'p95_ms': round(sorted(frames)[math.ceil(len(frames) * .95) - 1], 2),
        'over_50_ms': sum(t > 50 for t in frames),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    parser.add_argument('--skip', type=int, default=60)
    args = parser.parse_args()
    if args.skip < 0:
        parser.error('skip must be non-negative')
    print(json.dumps(summarize(args.capture, args.skip), indent=2))
