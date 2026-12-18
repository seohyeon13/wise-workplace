"""Evaluate the imported driver, tines and load in a Play In Editor game."""
import runpy,unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
def absolute(p):return [p[0],p[1]-2760.,p[2]]
def shot(t,eye,target,fov):return [t,absolute(eye),absolute(target),fov]
views={
    'cross':shot(23.,[232,202,155],[-12,-300,106],50),
    'driver':shot(23.,[18,-121,162],[-67,-300,130],52),
    'profile':shot(23.,[-92,-525,148],[-63,-300,126],55),
    'enter':shot(2.42,[-107,409,206],[-495,92,103],62),
    'pockets':shot(4.72,[-352,144,42],[-513,222,30],49),
    'lift':shot(9.11,[-211,271,101],[-515,213,94],60),
    'rear':shot(12.63,[-674,-84,168],[-513,18,132],53),
    'back':shot(14.96,[-734,-56,179],[-508,-198,112],61),
    'steer':shot(26.46,[570,-119,160],[501,-315,129],56),
    'right':shot(27.,[262,-35,219],[562,-257,103],61),
    'drop':shot(34.55,[190,383,164],[642,208,100],58),
    'out':shot(42.84,[446,20,138],[814,285,100],54),
    'next':shot(55.54,[-226,38,158],[-754,298,76],47),
    'hall':shot(23.,[0,646,191],[0,-120,146],107),
    'gallery':shot(28.6,[204,578,167],[540,-66,96],70),
    'entry':shot(47.,[295,1037,166],[300,590,195],70),
    'directions':shot(0.,[-306,2160,166],[-277,1616,210],74),
    'reverseHand':shot(12.6,[-683,-11,160],[-522,20,135],52),
    'wristReach':shot(10.57,[-716,182,159],[-519,114,130],58),
    'rearCab':shot(15.21,[-710,-21,152],[-502,-196,124],55),
    'mount':shot(7.5,[-663,123,147],[-505,141,106],47),
    'levers':shot(23.,[26,-146,151],[-54,-298,114],36),
    'delivery':shot(34.96,[301,278,106],[640,234,95],54),
    'empty':shot(48.,[-148,157,166],[237,-300,101],45),
    'return':shot(50.,[-726,582,167],[225,690,197],77)
}
import json
for clip,sec,n,eye,aim,field,points in json.loads((root/'SourceArt/Press/Crew/dock-shots.json').read_text('utf8')):
    j=n//2
    views[clip]=[sec+j/30.,*points[j],field]
selection=root/'Saved'/'dock-select.txt'
if selection.exists():
    keys=selection.read_text('utf8').strip().split()
    selection.unlink()
    views={k:views[k] for k in keys}
runpy.run_path(str(root/'Tools/shift_review.py'),init_globals={'dock_views':views})
