"""One uncut 60 second trip. All lenses share the FL-01 simulation clock.
Camera data are calculated offline. The truck plays at normal speed in PIE.
"""
import json
from pathlib import Path
import numpy as np
from dock_motion import ts,route,BASE,mat3,mult
v=route()
seconds=np.arange(1800)/30.+.2
poses=np.column_stack([np.interp(seconds,ts,p) for p in v.pos.T])
heads=mat3(np.interp(seconds,ts,v.yaw))
cuts=[]
def shot(name,end,fov,eye,aim):
    i=sum(k[2] for k in cuts)
    last=round((end-.2)*30.)
    n=last-i
    sl=slice(i,last)
    def path(a):
        if not isinstance(a,dict):a={'fixed':a}
        q=np.linspace(0.,1.,n)[:,None]
        w=q*q*(3.-2.*q)
        if 'cab' in a:return BASE+poses[sl]+mult(heads[sl],a['cab'])
        if 'chase' in a:return BASE+poses[sl]+a['chase']
        if 'fixed' in a:return np.broadcast_to(BASE+a['fixed'],(n,3))
        if 'dolly' in a:return BASE+np.array(a['dolly'][0])*(1.-w)+np.array(a['dolly'][1])*w
        raise TypeError(a)
    eye_v=path(eye)
    aim_v=path(aim)
    assert np.min(np.linalg.norm(aim_v-eye_v,axis=1))>73.
    trip=np.round(np.stack([eye_v,aim_v],axis=1),4).tolist()
    cuts.append([name,round(float(seconds[i]),7),n,trip[0][0],trip[0][1],fov,trip])

def cab(*values):return dict(cab=list(values))
def chase(*values):return dict(chase=list(values))
def dolly(a,b):return dict(dolly=[a,b])

shot('FL-A',3.5,64,dolly([-57,448,215],[-138,387,170]),[-510,116,98])
shot('FL-tines',6.2,52,[-365,151,48],[-510,222,31])
shot('FL-lever',7.7,43,cab(6,137,150),cab(-51,11,117))
shot('FL-lift',9.8,61,dolly([-226,221,78],[-175,258,111]),[-515,201,90])
shot('FL-check',13.6,52,cab(24,157,163),cab(-78,7,133))
shot('FL-back',17.9,56,dolly([-970,66,226],[-987,86,196]),cab(-18,0,101))
shot('FL-change',20.5,64,chase(-383,269,143),cab(-67,0,102))
shot('FL-loaded',24.9,53,chase(220,457,148),chase(-10,0,101))
shot('FL-steer',27.3,55,cab(-62,-88,165),cab(-36,-8,123))
shot('FL-turn',30.1,60,dolly([253,24,205],[269,125,176]),cab(-13,0,105))
shot('FL-B',33.1,56,dolly([206,450,175],[265,402,154]),[646,190,102])
shot('FL-bed',36.2,54,dolly([377,236,64],[351,283,74]),[645,243,52])
shot('FL-clear',39.6,53,cab(21,-176,164),cab(-68,-4,128))
shot('FL-dispatch',44.9,56,dolly([390,-47,155],[589,106,115]),dolly([638,276,67],[899,290,72]))
shot('FL-empty',48.2,61,dolly([196,357,182],[81,287,167]),cab(-11,0,108))
shot('FL-return',51.6,65,cab(-94,-403,112),cab(-23,0,109))
shot('FL-supply',55.8,51,dolly([-285,13,159],[-213,27,139]),dolly([-878,274,96],[-705,291,78]))
shot('FL-home',60.2,63,dolly([-44,388,220],[-50,445,209]),[-526,53,92])
assert sum(row[2] for row in cuts)==1800 and len({row[0] for row in cuts})==len(cuts)
path=Path(__file__).resolve().parents[1]/'SourceArt/Press/Crew/dock-shots.json'
path.write_text(json.dumps(cuts,separators=(',',':')),'utf8')
print(path,len(cuts))
