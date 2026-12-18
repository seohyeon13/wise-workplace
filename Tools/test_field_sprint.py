"""Exercise the real forward sprint, including acceleration and release on a fresh QA slot."""
import argparse
from pathlib import Path
from test_replay_impact import FLAGS, root, test

def plan(fps, capture, side=False):
    rows=[]
    def act(op,key='',delay=0,**args):
        rows.append(dict(do=op,key=key,delay=delay,**args))
    act('log','Fresh',28)
    act('drill',n=0,delay=20)
    act('await','Gate',page=0,max=150,delay=4)
    act('avatar')
    act('quiet',n=1)
    act('log','AtGate')
    act('skin','Walk')
    act('down','W',fps-1)
    act('up','W',round(fps*.56))
    act('skin','Straight')
    act('down','W',1)
    act('up','W',1)
    act('down','W')
    act('pose','Start')
    if capture or side:
        at=dict(fromPt=[382.,-26.,0.],to=[0.,-26.,5.],fov=51.) if side else {}
        act('record','Run',n=round(2.4*fps),**at)
    else:
        for i in range(round(2.4*fps)):act('speed','Fast'+str(i))
    act('pose','End')
    act('up','W')
    act('skin','Stop',fps//2)
    act('skin','')
    act('player')
    act('log','Finish')
    act('quit')
    return rows

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build')
    parser.add_argument('name')
    parser.add_argument('--fps',type=int,default=30)
    parser.add_argument('--capture',action='store_true')
    parser.add_argument('--side',action='store_true')
    parser.add_argument('--size',default='1280x720')
    opts=parser.parse_args()
    flags=FLAGS.replace('-FieldMovies ','').replace('r.ScreenPercentage=72','r.ScreenPercentage=78').replace('r.Streaming.MipBias=2','r.Streaming.MipBias=1')
    test(plan(opts.fps,opts.capture,opts.side),opts.build,opts.name,profile=opts.name,size=opts.size,
         flags=flags,fps=opts.fps,seconds=140)
