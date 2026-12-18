"""Rebake one synchronization track without rebuilding people or fixed machines."""
import sys
from crew_equipment import *
def trace(tag,save=False):
    db=read(folder/'shift.json')
    name='SK_ShiftTrace'+tag
    assert not (root/'Content/SafeFactory/Press/Crew'/(name+'.uasset')).exists()
    palette['case']=(.072,.084,.088,.268,.442)
    cycle=RigTrack(actors())
    d=rigged(cycle)
    np.savez(cache/(name+'.npz'),**d)
    if save:
        assert (folder/(name+'.fbx')).is_file()
        db['roles']['Trace']['mesh']=name
        write(folder/'shift.json',db)
    print(name, 'frames',len(d['xyz']))
if __name__=='__main__':trace(sys.argv[1],'--apply' in sys.argv)

