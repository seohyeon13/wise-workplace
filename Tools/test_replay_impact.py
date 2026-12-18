"""Render actual replay frames on an isolated test profile with the cooked game."""
import argparse
import json
from pathlib import Path

from test_field import root, test

FLAGS = ('-FieldMenu -FieldMovies -FieldLineQA -RenderOffscreen -NoRHIThread '
         '-ini:Engine:[HTTP]:bEnableHttp=False,[SystemSettings]:r.Streaming.PoolSize=176,'
         '[SystemSettings]:r.ShadowQuality=0,[SystemSettings]:r.ScreenPercentage=72,'
         '[SystemSettings]:r.Streaming.MipBias=2,[SystemSettings]:r.PSOPrecaching=0,'
         '[SystemSettings]:fx.GPUSimulationTextureSizeX=256,[SystemSettings]:fx.GPUSimulationTextureSizeY=256,'
         '[SystemSettings]:r.PhysicsField.ClipmapResolution=16,[SystemSettings]:r.RenderTargetPoolMin=48,'
         '[SystemSettings]:r.Streaming.UseFixedPoolSize=1,[SystemSettings]:r.Streaming.UsePerTextureBias=0,'
         '[SystemSettings]:r.AmbientOcclusionLevels=0,[SystemSettings]:r.BloomQuality=0,'
         '[SystemSettings]:r.PSOPrecache.GlobalShaders=0')

def make_plan(ids,baseline=False):
    sequences = json.loads((root / 'Content/FieldData/Shots.json').read_text('utf8'))['sequences']
    steps = []
    def add(op, key='', delay=1, **kw):
        steps.append(dict(do=op, key=key, delay=delay, **kw))

    add('log', 'Ready', 24)
    if baseline:add('baseline', n=1)
    for num in ids:
        case = f'S{num:02d}'
        movie = sequences[case]
        hit = movie['impact']
        assert .30 < hit < movie['duration']-1.50
        add('drill', n=num, delay=9)
        add('enter', delay=9)
        add('await', case+'Film', 5, page=18, max=100)
        if num in (1,20,24):
            add('at',case+'Running',1,t=1.0)
            for i,k in enumerate(('R','SpaceBar','Enter')):
                add('press',k,5)
                add('clockcheck',case+k,delay=1,t=1.15+.25*i)
        for key, delta in [('Lead', -.36), ('Peak', 0), ('Low', .1745), ('Clear', 1.62)]:
            add('seek', case+key, 5, t=round(hit+delta, 5))
            add('snap', case+key, 1)
            if key == 'Peak' and num in (1,20,24):
                add('snap', case+'Held', 2)
        if num in (1,20,24):
            # Only QA seek may freeze the clock. Former hotkeys must leave
            # the scrubbed timestamp, camera and frame intact.
            for key in ('R', 'SpaceBar', 'Enter'):
                add('press',key,4)
                add('snap',case+'Ignore'+key,1)
        add('press', 'Tab', 7)
        add('await', case+'Back', 2, page=19, max=80)
        add('snap', case+'Brief', 1)
        if num in (1,20,24):
            add('press', 'SpaceBar', 15)
            add('press', 'R', 15)
            add('press', 'Tab', 103)
            add('await',case+'Manual',2,page=19,max=24)
            add('snap',case+'Wait',1)
        add('press', 'E', 11)
        add('await', case+'Work', 3, page=0, max=100)
        add('snap', case+'Duty', 1)
    add('quit')
    return steps

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build')
    parser.add_argument('name')
    parser.add_argument('cases', nargs='*', type=int)
    parser.add_argument('--size', default='960x540')
    parser.add_argument('--baseline',action='store_true')
    args = parser.parse_args()
    ids = args.cases or [1,20,24]
    test(make_plan(ids,args.baseline), args.build, args.name, profile=args.name, flags=FLAGS,
         size=args.size, fps=20, seconds=max(110, len(ids)*17))
