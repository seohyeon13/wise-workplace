"""Exercise the real field UI and capture just the native post-gesture shots.

Run with the project's media Python environment and an isolated QA build.
"""
from pathlib import Path
import argparse
import json
import re
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
import field_motion_reel as reel
from test_field import test

CLIPS = ROOT / 'Saved/Manual/Clips'
CLIPS.mkdir(exist_ok=True, parents=True)


def collect(build, cases, name, capture=False, fps=16, sync=False, recover=False, pointer=False, keyboard=False):
    db = reel.jobs()
    run = [reel.event('log', 'Start', 18)]
    actions = []
    e = reel.event
    for number in cases:
        n = abs(number)
        parts = db[n]['objects']
        chosen = {x['token'] for x in parts if not x['take']}
        ops, shots = reel.take(n, parts, fps, chosen if capture else set(), number < 0)
        for event in ops:
            if event['do'] == 'exercise':
                code = event['key']
                if pointer:
                    event['mouse'] = True
                    event['snapProgress'] = True
                elif keyboard:
                    event['mouse'] = False
                run.append(e('await', code, 3, page=25, max=98))
                run.append(e('snap', code, 3))
                if keyboard:
                    # Space must not change any gesture before the first real input.
                    event['probeSpace'] = True
                    run.extend([e('down', 'SpaceBar', fps), e('repeat', 'SpaceBar', fps),
                                e('up', 'SpaceBar', 1), e('await', code, 1, page=25, max=3)])
            run.append(event)
        if capture:
            actions.extend(shots)
    run.extend([e('log','Done',5),e('quit')])
    profile = 'PierTest'
    if not recover:
        test(run,build,name,'-FieldMenu -FieldLineQA -RenderOffscreen',
             size='800x450' if capture else '1280x720',seconds=60+115*len(cases),
             fps=fps,profile=profile,sync=sync,refresh=sync)
    log = (ROOT / f'Saved/Logs/Field-{name}.log').read_text('utf8',errors='ignore')
    manual = json.loads((reel.bank/'Manual.json').read_text('utf8'))
    pairs = [(int(n),int(t),k) for n,t,k in re.findall(r'SF_MANUAL_END S(\d+) token=(\d+) game=(\w+)',log)]
    expected = [(abs(i),x['token'],manual['operations'][f"{abs(i)}/{x['token']}"]['id'])
                for i in cases for x in reel.ordered(abs(i), db[abs(i)]['objects'], i<0) if not x['take']]
    assert pairs == expected, (pairs,expected)
    if keyboard:
        assert re.findall(r'SF_QA ignored Space (S\d+-\d+)', log) == [
            f'S{n:02}-{t:02}' for n,t,_ in expected]
    for n,t,k in pairs:
        key = f'S{n:02} token={t} '
        assert log.count('SF_MANUAL_STEP '+key) == len(manual['games'][k]['steps']), key
        assert log.index('SF_MANUAL_BEGIN '+key)<log.index('SF_MANUAL_END '+key)<log.index('SF_HAND_END '+key)
        if pointer:
            for i, step in enumerate(manual['games'][k]['steps']):
                if step['mode'] not in ('wipe', 'rotate'):
                    continue
                code = f'S{n:02}-{t:02}'
                match = re.search(rf'SF_QA partial {code} step={i} progress=([\d.]+)',log)
                assert match and .25 < float(match[1]) < .75, (key, i)
                if step['mode']=='rotate':
                    assert abs(float(match[1])-1/step['turns'])<.001, (key,i)
                shot=f'{code}-partial-{i}.png'
                src=ROOT/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name/shot
                (ROOT/'Saved/FieldReview/Tests'/name/shot).write_bytes(src.read_bytes())
    print('Verified',len(pairs),'manual gestures and matching action completions',flush=True)
    if capture:
        folder = ROOT/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name
        for a in actions:
            key=a['code']
            output=CLIPS/(key+'.mp4')
            if recover and output.is_file() and output.stat().st_size>4000:
                continue
            wav=folder/(key+'.wav')
            reel.wavfile.write(wav,reel.rate,reel.soundtrack(a))
            tmp = CLIPS / (key+'.next.mp4')
            subprocess.run([str(reel.ffmpeg),'-hide_banner','-loglevel','error','-nostdin','-y',
                '-framerate',str(fps),'-i',str(folder/(key+'_%04d.png')),'-i',str(wav),
                '-frames:v',str(a['frames']),'-map','0:v','-map','1:a','-c:v','libx264',
                '-vf','scale=768:432:out_color_matrix=bt709','-pix_fmt','yuv420p',
                '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                '-crf','25','-threads','2','-preset','veryfast','-c:a','aac','-b:a','48k',
                '-movflags','+faststart',str(tmp)],check=True)
            assert tmp.stat().st_size>4000
            tmp.replace(output)
            print(key,a['frames'],output.stat().st_size,flush=True)


if __name__ == '__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('build')
    cli.add_argument('name')
    cli.add_argument('cases',type=int,nargs='+')
    inputs=cli.add_mutually_exclusive_group()
    inputs.add_argument('--pointer',action='store_true')
    inputs.add_argument('--keyboard',action='store_true',
                        help='Check that holding Space has no effect, then use arrows where offered and the pointer elsewhere.')
    for flag in ('capture','sync','recover'):
        cli.add_argument('--'+flag,action='store_true')
    cli.add_argument('--fps',type=int,default=16)
    collect(**vars(cli.parse_args()))
