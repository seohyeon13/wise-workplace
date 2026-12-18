"""Compare matched offscreen game frames produced by Tools/test_replay_impact.py."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

CAPTURES = Path(__file__).resolve().parents[2] / 'Saved/FieldReview/Tests'
RED = np.array([200, 20, 10], dtype=np.float32)
STATES = ('Lead', 'Peak', 'Low', 'Clear', 'Brief', 'Duty')
EXTRA = ('Held','IgnoreR','IgnoreSpaceBar','IgnoreEnter','Wait')


def read(folder, stem):
    with Image.open(folder / (stem + '.png')) as picture:
        return np.asarray(picture.convert('RGB'), dtype=np.float32)


def regions(height, width):
    # Film.inl draws the visible film between title and subtitle bars in 1280x720 units.
    scale = min(width / 1280, height / 720)
    top, bottom = round(63 * scale), height - round(103 * scale)
    y, x = np.indices((height, width), dtype=np.float32)
    radius = np.hypot(x + .5 - width / 2, y + .5 - (top + bottom) / 2)
    radius /= np.hypot(width / 2, (bottom - top) / 2)
    inside = (y >= top) & (y < bottom)
    edges = inside & (radius > .80)
    center = inside & (radius < .40)
    bars = (y < top - 1) | (y > bottom + 1)
    falloff = np.clip((radius[edges, None] - .45) / .55, 0, 1)
    return edges, center, bars, falloff


def measure(before, after, masks):
    edges, center, bars, falloff = masks
    # Fit the opacity to the predicted RGB shift, independent of scene brightness.
    expected = (RED - before[edges]) * falloff
    delta = after - before
    opacity = np.sum(delta[edges] * expected) / np.sum(expected * expected)
    diff = np.abs(delta)
    values = (opacity, diff[edges].mean(), diff[center].mean(), diff[bars].mean())
    return [round(float(value), 4) for value in values]


def valid(state, values):
    opacity, edges, center, bars = values
    if state in ('Peak', 'Held'):
        return .60 < opacity < .70 and edges > 12 and center < 4 and bars < 3
    if state == 'Low':
        return .31 < opacity < .41 and edges > 6 and center < 4 and bars < 3
    return abs(opacity) < .045


def compare(baseline, candidate, cases):
    shape = read(candidate, f'S{cases[0]:02d}Peak').shape
    masks = regions(*shape[:2])
    result, failures = {}, []
    for number in cases:
        case = f'S{number:02d}'
        result[case] = {}
        for state in STATES + (EXTRA if number in (1, 20, 24) else ()):
            key = case + state
            old, new = read(baseline, key), read(candidate, key)
            if old.shape != shape or new.shape != shape:
                raise ValueError(f'{key} expected {shape}, got {old.shape} and {new.shape}')
            values = measure(old, new, masks)
            result[case][state] = values
            if not valid(state, values):
                failures.append(f'{key} {values}')
    return result, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', nargs='?', default='ShiftBaseline24')
    parser.add_argument('candidate', nargs='?', default='KeyImpact24')
    parser.add_argument('--cases', nargs='+', type=int, choices=range(1, 25), default=range(1, 25))
    parser.add_argument('--json', type=Path, help='Write opacity and mean absolute differences in edges, center, bars')
    args = parser.parse_args()
    result, failures = compare(CAPTURES / args.baseline, CAPTURES / args.candidate, args.cases)
    if args.json:
        args.json.write_text(json.dumps(result, indent=1), encoding='utf8')
    if failures:
        raise SystemExit('Failed frames (opacity, edges, center, bars)\n' + '\n'.join(failures))
    frames = sum(len(row) for row in result.values())
    print(f'PASS {len(result)} cases, {frames} frame pairs')
    for phase in ('Peak', 'Low'):
        samples = [row[phase][0] for row in result.values()]
        print(f'{phase} opacity {min(samples):.4f} - {max(samples):.4f}')


if __name__ == '__main__':
    main()
