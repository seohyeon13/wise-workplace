"""Blender background export. Each level shares the same local origin and UV set."""
from pathlib import Path
import sys,numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools'))
import crew_export as fb
fb.out=ROOT/'SourceArt/Field/Grove/Meshes'
fb.out.mkdir(exist_ok=True,parents=True)
def export():
    files=sorted((ROOT/'Saved/Grove').glob('SM_Park_Grove*_L?.npz'))
    kinds=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    assert len(files)>=4
    for p in files:
        if kinds and p.stem.split('Grove')[1].split('_')[0] not in kinds:continue
        with np.load(p) as data:
            fb.build(p.stem,dict(data))
        print('GROVE '+p.stem,flush=True)
if __name__=='__main__':export()
