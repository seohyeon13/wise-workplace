"""Exercise S20 through actual double clicks and compare the two site states."""
import argparse
import json
import re

from test_field import root, test


def event(command, key='', delay=1, **values):
    return dict(do=command, key=key, delay=delay, **values)


def plan():
    commands = [event('log', 'Home', 21), event('drill', n=20, delay=6),
                event('enter', delay=8), event('align', 'worker', 10),
                event('press', 'E', 26), event('press', 'One', 6),
                event('answer', n=0, delay=4), event('await', 'Stopped', page=10, max=280),
                event('press', 'E', 8)]

    def tap(n):
        commands.extend([event('hand', n=n, delay=12), event('tap', n=n)])

    def perform(n, quiz=False):
        tap(n)
        if quiz:
            commands.append(event('answer', n=0))
        if n in (2, 3, 5, 7):
            commands.append(event('exercise', 'Action'+str(n), n=n, mouse=True))
        if n == 7:
            for tag, t in [('Mount', .9), ('Unfold', 4.0), ('Brake', 5.9)]:
                commands.extend([event('grip', tag, t=t, max=220), event('snap', tag, 0)])
        commands.extend([event('await', 'Action'+str(n), page=10 if quiz else 0, max=520),
                         event('checkhand', n=n)])
        if quiz:
            commands.append(event('press', 'E', 9))

    def compare(key):
        commands.extend([event('quiet', n=1),
                         event('cam', delay=10, fromPt=[-11011, -1630, 189],
                               to=[-10735, -2020, 83], fov=68),
                         event('snap', key), event('player', delay=3),
                         event('quiet', n=0), event('log', key)])

    # Either prop can be collected first. A premature placement never
    # consumes the fence or awards a completed heating intervention.
    perform(6)
    tap(7)
    commands.extend([event('log', 'TooSoon', 10), event('snap', 'StepNotice')])
    perform(4)
    perform(5)
    compare('ConeOnly')
    perform(7, True)
    compare('Both')
    for token in [1, 0, 3, 2]:
        perform(token, token == 2)
    commands.extend([event('log', 'Complete'), event('quit')])
    return commands


def verify(log):
    states = {k: (int(m), int(errors)) for k, m, errors in re.findall(
        r'SF_CHECK (TooSoon|ConeOnly|Both|Complete) act=20 .*?mask=(\d+).*?marks=(\d+)', log)}
    assert states == {'TooSoon': (128, 0), 'ConeOnly': (128, 0),
                      'Both': (130, 0), 'Complete': (131, 0)}, states
    ops = re.findall(r'SF_HAND_END S20 token=(\d+) pick=\d taken=([\da-f]+) placed=([\da-f]+) pack=(\d+) mask=(\d+)', log)
    assert [int(row[0]) for row in ops] == [6, 4, 5, 7, 1, 0, 3, 2], ops
    assert ops[2][1:] == ('50', '20', '1', '128'), ops
    assert ops[3][1:] == ('50', 'a0', '0', '130'), ops
    assert 'SF_MACHINE S20 token=5 ' not in log
    assert 'SF_MACHINE S20 token=7 ' in log
    assert 'SF_HAND_BLOCK' not in log and 'SF_BACKDROP_READ' not in log
    print('S20 PASS', states)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('build')
    parser.add_argument('--name', default='Joinery')
    parser.add_argument('--size', default='960x540')
    args = parser.parse_args()
    base = root / 'Builds' / args.build / 'Windows/SafeFactoryUE/Content/FieldData'
    site = json.loads((base / 'Main.json').read_text('utf8'))
    s = next(j for j in site['stations'] if j['number'] == 20)
    assert s['objects'][7]['depend'] == 1 << 5
    assert s['objects'][7]['source'] == 6
    assert s['objects'][5]['group'] == s['objects'][7]['group'] == (1 << 5 | 1 << 7)
    assert not any(g['key'] == 'S20 · removed' for g in site['meshes'])
    assert any(b[9:12] == [20, 2, 0] and b[3] > 220 for b in site['boxes'])
    del site
    test(plan(), args.build, args.name, profile='JoineryQA', size=args.size, fps=20, seconds=180,
         flags='-FieldMenu -FieldLineQA -FieldHandTrace -RenderOffscreen -NoRHIThread '
               '-ini:Engine:[HTTP]:bEnableHttp=False,[SystemSettings]:r.Streaming.PoolSize=176,'
               '[SystemSettings]:r.ShadowQuality=0,[SystemSettings]:r.ScreenPercentage=68,'
               '[SystemSettings]:r.Streaming.MipBias=2,[SystemSettings]:r.PSOPrecaching=0,'
               '[SystemSettings]:fx.GPUSimulationTextureSizeX=256,[SystemSettings]:fx.GPUSimulationTextureSizeY=256,'
               '[SystemSettings]:r.PhysicsField.ClipmapResolution=16,[SystemSettings]:r.RenderTargetPoolMin=48,'
               '[SystemSettings]:r.Streaming.UseFixedPoolSize=1,[SystemSettings]:r.Streaming.UsePerTextureBias=0,'
               '[SystemSettings]:r.AmbientOcclusionLevels=0,[SystemSettings]:r.BloomQuality=0,'
               '[SystemSettings]:r.PSOPrecache.GlobalShaders=0')
    verify((root / 'Saved/Logs' / ('Field-' + args.name + '.log')).read_text('utf8', errors='replace'))
