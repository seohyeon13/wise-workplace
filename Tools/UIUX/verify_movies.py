"""Confirm the standalone picker contains playable, up-to-date UE recordings."""
import argparse
import base64
import json
import mmap
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / 'Saved/UEPicker/movies'
DEFAULT = ROOT / 'SafeFactoryUE_UIUX_Picker.html'


def check_video(encoder, path, duration, decode):
    args = [encoder, '-nostdin', '-hide_banner', '-nostats', '-xerror', '-threads', '1',
            '-i', str(path), '-map', '0:v:0', '-map', '0:a:0', '-progress', 'pipe:1']
    if not decode:
        args.extend(['-c', 'copy'])
    args.extend(['-threads', '1', '-f', 'null', '-'])
    process = subprocess.run(args, capture_output=True, encoding='utf8', errors='replace',
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=120)
    info = process.stderr
    if process.returncode or not re.search(r'Video: h264[^\n]+960x540[^\n]+24 fps', info):
        raise ValueError(path.name + ' cannot be decoded as expected\n' + info[-1500:])
    if not re.search(r'Audio: aac[^\n]+24000 Hz, mono', info):
        raise ValueError(path.name + ' missing mono 24 kHz audio\n' + info[-1000:])
    stats = dict(row.split('=', 1) for row in process.stdout.splitlines() if '=' in row)
    if (stats.get('progress') != 'end' or int(stats['frame']) != round(duration*24)
            or abs(int(stats['out_time_us'])/1_000_000-duration) > .125):
        raise ValueError(f'{path.name} invalid frame count or duration {stats}')
    return int(stats['frame'])


def verify(opts):
    local = ROOT / 'Saved/MediaTools/ffmpeg.exe'
    encoder = str(local) if local.is_file() else shutil.which('ffmpeg')
    if not encoder:
        raise FileNotFoundError('ffmpeg')
    entries = json.loads((ROOT/'Content/FieldData/Shots.json').read_text('utf8'))['sequences']
    if len(entries) != 24:
        raise ValueError('Unexpected case count')
    movie_bytes = count = 0
    with opts.html.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as page:
        if page.find(b'safefactoryue.current-picker.v1') < 0:
            raise ValueError('Missing original notes storage key')
        for case, entry in sorted(entries.items()):
            source = MEDIA / (case + '.mp4')
            marker = b'id="movie-' + case.encode('ascii') + b'">'
            cursor = page.find(marker)
            if cursor < 0:
                raise ValueError('Missing ' + case)
            cursor += len(marker)
            end = page.find(b'</script>', cursor)
            if end < cursor or page[cursor:end] != base64.b64encode(source.read_bytes()):
                raise ValueError('Embedded bytes differ from ' + source.name)
            count += check_video(encoder, source, entry['duration'], opts.decode)
            movie_bytes += source.stat().st_size
            print(case, 'OK', flush=True)
    print(opts.html.name, len(entries), 'movies,', count, 'frames,', movie_bytes, 'bytes,',
          'fully decoded' if opts.decode else 'stream audit')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--html', type=Path, default=DEFAULT)
    parser.add_argument('--decode', action='store_true')
    verify(parser.parse_args())
