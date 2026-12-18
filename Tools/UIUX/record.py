"""Record the actual viewport for the picker. No learner saves, browser or network."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_replay_impact import FLAGS, root, test

work = root / 'Saved/UEPicker'
out = work / 'movies'
movies = json.loads((root / 'Content/FieldData/Shots.json').read_text('utf8'))['sequences']
fps = 24

def commands(ids):
    rows = []
    def step(op, key='', delay=1, **extras):
        rows.append(dict(do=op, key=key, delay=delay, **extras))
    step('log', 'Ready', 24)
    for case in ids:
        step('drill', n=int(case[1:]), delay=10)
        # Enter the cut on the next frame. Begin recording as the camera
        # finishes its three-frame preroll, without any playback hotkeys.
        step('enter', delay=0)
        step('await', case+'Start', 2, page=18, max=100)
        step('record', case, n=round(fps * movies[case]['duration']), delay=4)
        step('await', case+'End', 3, page=19, max=60)
        step('press', 'E', 8)
        step('await', case+'Work', 3, page=0, max=100)
    step('quit')
    return rows

def encode(name, ids):
    out.mkdir(exist_ok=True, parents=True)
    log = (root / f'Saved/Logs/Field-{name}.log').read_text('utf8', errors='ignore')
    originals = root / 'Saved/FieldReview' / name / 'Saved/FieldReview/Tests' / name
    for case in ids:
        total = movies[case]['duration']
        frames = round(total*fps)
        sequence = re.findall('SF_TAKE_SCENE '+case+r' S\d+ f=(\d+) t=([\d.]+) step=([\d.]+)', log)
        print(case, 'timing', sequence[:2], sequence[-1:], 'frames', len(list(originals.glob(case+'_*.png'))), flush=True)
        assert len(list(originals.glob(case+'_*.png'))) == frames
        assert sequence and all(abs(float(t) - max(0,(int(n)-1)/fps))<.006 for n,t,_ in sequence), case
        audio = root / 'Content/FieldData/Cues' / (case + '.pcm')
        # The same 24 kHz mono cues as Shoot::Sound. Repeat nothing beyond the cut.
        path = out / (case+'.mp4')
        temp = out / (case+'.pending.mp4')
        args = [str(root/'Saved/MediaTools/ffmpeg.exe'),'-nostdin','-y','-hide_banner','-loglevel','error',
            '-threads','2','-framerate',str(fps),'-i',str(originals/(case+'_%04d.png')),
            '-f','s16le','-ar','24000','-ac','1','-i',str(audio),'-t',str(total),
            '-vf','format=yuv420p','-c:v','libx264','-preset','medium','-threads','2','-crf','25',
            '-g',str(fps),'-movflags','+faststart','-c:a','aac','-b:a','48k','-af','volume=0.8,apad',str(temp)]
        subprocess.run(args, check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        temp.replace(path)
        print(case, path.stat().st_size, flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('ids',nargs='+',type=int)
    p.add_argument('--build',default=(root/'Web/game-build.txt').read_text().strip())
    p.add_argument('--skip-render', action='store_true')
    p.add_argument('--skip-encode', action='store_true')
    args=p.parse_args()
    codes = [f'S{i:02d}' for i in args.ids]
    assert set(codes)<=movies.keys() and len(codes)==len(set(codes))
    if not args.skip_render:
        test(commands(codes), args.build, args.name, profile=args.name, flags=FLAGS, size='960x540',
             fps=fps, seconds=max(180,85*len(codes)))
    if not args.skip_encode: encode(args.name,codes)
