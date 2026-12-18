"""Check hand alignment during a live sidestep against the authored workpiece trajectory.

The expected pose comes from the original, unshifted 24 Hz clip. Comparing
the *change* in glove and part position avoids assuming a particular grip.
"""
import functools,json
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[1]
params=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))

@functools.lru_cache(None)
def data(role):
    rec=params['roles'][role]
    with np.load(root/'Saved/FlowData'/(rec['mesh']+'.npz')) as handle:
        p=handle['xyz']+rec['origin']
        return {k:p[:,i] for i,k in enumerate(handle['bones'].tolist())}
def size(a):return np.linalg.norm(a,axis=-1)
def mm(x):return round(float(x)*10.,3)

def measure(row,samples):
    role=row['role']
    def field(name):return np.asarray([s[name] for s in samples],float)
    t=field('t')*params['fps']
    i=t.astype(int)
    def original(who,bone):
        p=data(who)[bone]
        return p[i]+(p[i+1]-p[i])*(t-i)[:,None]
    assert len(samples)==row['frames']
    assert np.max(np.abs(field('dt')))<.001
    assert np.max(np.abs(np.diff(field('t'))-1./row['rate']))<.0002
    shift=field('offset')
    carry=22.326<samples[0]['t']<43.908 or 68.722<samples[0]['t']<95.261
    assert np.max(size(field('carry')-(shift if carry else 0.)))<.01
    delta=field('item')-original('Trace','formed')
    gloves=[]
    feet=[]
    heights=[]
    for side in ('L','R'):
        def measured(b):return np.array([s['joints'][b+side] for s in samples])
        gloves.append(measured('glove')-original(role,'glove'+side))
        boot=original(role,'boot'+side)
        # Only compare consecutive samples on which the original ankle was
        # still. A swing or toe roll should not count against foot planting.
        flat=size(np.diff(boot,axis=0))<.18
        live=measured('boot')
        feet.extend(size(np.diff(live,axis=0))[flat])
        heights.extend(np.abs(live[:-1,2]-boot[:-1,2])[flat])
    result=dict(route=row['route'],rate=row['rate'],frames=len(samples),carrying=carry,
                handOffsetErrorMm=mm(size(np.array(gloves)-shift[None]).max()),
                plantedSamples=len(feet),plantedHeightErrorMm=mm(np.max(heights)),
                meanPlantedDriftMm=mm(np.mean(feet)),maxPlantedDriftMm=mm(np.max(feet)))
    if carry:
        result.update(partOffsetErrorMm=mm(size(delta-shift).max()),
                      handPartRelativeErrorMm=mm(size(np.array(gloves)-delta[None]).max()))
    return result

def main():
    source=json.loads((root/'Saved/FlowData/crossing.json').read_text('utf8'))
    report=json.loads((root/'Review/crew-passage.json').read_text('utf8'))
    assert report['crossings']==source['results']
    checked=[]
    for row in source['results']:
        item=measure(row,source['frames'][row['route']])
        print(item['route'],item['meanPlantedDriftMm'],item['maxPlantedDriftMm'],item['plantedHeightErrorMm'],item.get('handPartRelativeErrorMm'))
        assert item['handOffsetErrorMm']<2.,item
        assert item.get('handPartRelativeErrorMm',0.)<1.,item
        assert item['plantedHeightErrorMm']<2.,item
        assert item['meanPlantedDriftMm']<2. and item['maxPlantedDriftMm']<12.,item
        checked.append(item)
    assert len(checked)==15 and sum(item['carrying'] for item in checked)==13
    assert sum(row['walking'] for row in source['results'])==7
    (root/'Review/aisle-motion.json').write_text(json.dumps(checked,indent=1)+'\n','utf8')
if __name__=='__main__':main()

