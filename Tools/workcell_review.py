"""In-game detail views for each secondary duty and the linked line.
Each shot also records the real component poses and material clocks.
"""
from pathlib import Path
import runpy,unreal as u,json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
V={}
def shot(name,t,eye,focus,fov=52.):
    for i,moment in enumerate(t if isinstance(t,(tuple,list)) else [t]):
        V[name+(str(i) if isinstance(t,(tuple,list)) else '')]=[moment,eye,focus,fov]

shot('workbench',.5,[401,-340,158],[753,-362,155],61.)
shot('rollerCell',4.325,[437,412,165],[739,553,158],62.)
shot('spindle',[4.487,5.63,8.51,11.465,13.35],[701,493,149],[738,556,101],47.)
shot('driver',[1.17,4.487,8.211,10.74,14.86],[689,410,158],[703,553,126],51.)
shot('inspectionCell',70.3,[542,1050,171],[714,886,126],54.)
shot('readout',[.51,15.,27.,44.45,53.845,55.24,55.69,57.83,71.3,88.41,104.4],[695,909,138],[751,909,136],43.)
shot('writing',[14.23,16.,18.,70.21,98.31],[661,1001,154],[708,903,122],54.)
shot('page',[16.38,70.2,98.31],[691,881,145],[724,903,97],38.)
shot('height',[53.9,55.51],[685,748,162],[716,858,104],47.)
shot('payoff',[.18,1.41,2.25,3.76],[-345,-787,188],[-38,-791,117],78.)
shot('plate',[.18,1.41],[-154,-882,193],[-39,-886,132],80.)
shot('loop',[.18,1.41,2.25,3.76],[-176,-659,153],[-39,-661,106],55.)
shot('outfeed',6.22,[-317,-315,179],[-43,-300,112],67.)
for role,times,y1,y2,y3 in [('CP01',(47.,36.,20.79),-707,-841,-1071),('CP03',(46.,30.,67.),320,187,-44),('CP04',(2.,48.,32.),822,682,450)]:
    shot('blank'+role,times[0],[-444,y1+117,154],[-514,y1,111],56.)
    shot('panel'+role,times[1],[-487,y2+87,162],[-579,y2,123],57.)
    shot('tray'+role,times[2],[-424,y3+110,151],[-489,y3,103],52.)
shot('forming',20.376,[-382,748,160],[-526,623,112],56.)
shot('runnerID',[7.1,9.6,10.4],[-469,-292,151],[-419,-383,130],49.)
shot('dispatchID',[8.52,10.97],[762,-1351,161],[700,-1276,127],49.)
shot('dispatchWalk',80.7,[557,40,149],[357,99,102],67.)
shot('packliner',[1.62,3.086],[670,-1222,152],[703,-1102,115],50.)
shot('packlabel',[11.6,51.33],[681,-926,148],[757,-854,116],55.)
shot('sealer',[62.54,84.56],[687,-1037,151],[737,-963,120],61.)
shot('casePush',110.4,[645,-1217,152],[713,-1102,106],57.)
shot('tablet',[1.33,2.65,4.15,9.],[ -458,-338,153],[-512,-283,118],51.)
shot('uniform01',10.,[-213,-741,182],[-623,-897,147],49.)
shot('uniform02',11.,[-212,-296,184],[-633,-386,145],50.)
shot('uniform03',8.9,[-228,263,181],[-615,127,152],53.)
shot('uniform04',20.3,[-255,767,178],[-611,632,152],56.)
shot('uniform05',2.44,[-365,-246,178],[-38,-440,171],63.)
shot('uniform06',3.55,[-363,684,179],[-44,538,163],62.)
for number,y in enumerate((-910,-392,115,621),1):
    shot('press0'+str(number),[10.,11.,8.9,20.3][number-1],
         [-228,y+156,190],[-629,y+11,141],75.)
shot('press05',34.44,[-407,-207,209],[-38,-444,184],94.)
shot('press06',3.55,[-428,742,189],[-51,548,136],89.)
# Follow the fifth sheet into the tray, exchange, then watch that same
# numbered carrier reach the right-hand cabinet on the next advance.
shot('hpTrack',[35.61,38.35,38.842,39.17,39.54,39.82,40.41],[-265,429,174],[-67,532,122],56.)
shot('hpTray',[5.4,8.13,16.23,24.25,32.1,39.96],[-213.,495.,134.],[-127.,534.,77.],43.)
shot('hpFlow',[40.25,42.94,45.85],[-374.,554.,156.],[-120.,571.,90.],71.)
shot('hpStore',[80.54,82.87,83.81,85.73],[-245.,556.,142.],[-120.,653.,75.],52.)
shot('hpCount',[8.3,32.1,39.96,45.1],[-258.,514.,93.],[-133.,544.,61.],46.)
shot('hpWide',39.84,[-339.,575.,178.],[-76.,544.,132.],71.)
shot('hpDie',[33.98,35.47,37.67,38.74],[-212.,519.,161.],[-59.,531.,135.],38.)
shot('hpDown',[38.843,39.16,39.54,40.19],[-312.,442.,168.],[-73.,531.,106.],53.)
shot('hpArrive',[39.16,39.55,39.76],[-211.,486.,131.],[-123.,531.,83.],46.)
shot('hpStation',41.2,[-443.,641.,173.],[-87.,566.,142.],89.)
shot('lineup',5.,[-301,1121,177],[-649,537,139],54.)
shot('meterMT',[1.33,2.63,4.15],[-471,-293,169],[-515,-285,121],39.)
shot('family',29.,[-150,862,186],[-616,144,114],64.)
shot('scangun',[11.18,11.48,14.71],[737,-921,134],[756,-856,109],62.)
shot('barcode',[11.22,51.82,73.07,92.02],[731,-916,131],[781,-855,108],43.)
shot('screwHead',[4.74,4.86,5.63],[704,525,122],[740,550.925,100.16],29.)
shot('leftWrist',9.6,[-461,-353,163],[-421,-387,118],38.)
shot('rightWrist',10.97,[719,-1317,176],[703,-1272,125],41.)
# Additional hand-off views use the film's own camera coordinates.
for key,seconds,n,eye,focus,fov,*speed in runpy.run_path(str(root/'Tools/worker_cuts.py'))['cuts']:
    if key in ('loadFirst','inbox','collect','deliver','place','stack'):
        shot('handoff_'+key,seconds+(n-1)/60.,list(eye),list(focus),fov)
# Check all three production counters close up on both sides of the stroke.
for k,(_,stroke) in runpy.run_path(str(root/'Tools/press_counts.py'))['METERS'].items():
    y={'Count01':-844.,'Count03':181.,'Count04':687.}[k]
    shot(k,[stroke-.36,stroke+.43],[-541,y+9.,132.],[-590.,y,128.11],32.)
shot('serviceCount',40.,[-541,-325.,132.],[-590.,-334.,128.11],32.)
selection=root/'Saved/cell-selection.json'
if selection.is_file():
    prefs=json.loads(selection.read_text('utf-8-sig'))
    V.update(prefs.get('override',{}))
    if prefs.get('only'):V={k:V[k] for k in prefs['only']}
runpy.run_path(str(root/'Tools/shift_review.py'),init_globals={'cell_views':V})
