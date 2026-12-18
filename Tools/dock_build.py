"""Build the FL-01 source meshes and 120 s animation clips for crew_export.py.
Only the exported Unreal assets are needed in the Windows release.
"""
import json,sys
from dock_parts import Rig,art,cache
import dock_cards as cards
import dock_motion as motion
import dock_hall as hall
import dock_ground as ground
import dock_truck as truck
import dock_lift as lift
import dock_driver as driver
folder=art/'Crew'
def build(rev,targets,manifest):
    v=motion.route()
    if 'truck' in targets:
        r=Rig()
        truck.main(r,v)
        lift.main(r,v)
        manifest['truck']=r.save('SK_DockTruck'+rev)
    if 'driver' in targets:manifest['driver']=driver.make(v,rev)
    if 'bay' in targets:
        r=Rig()
        hall.main(r)
        manifest['bay']=r.save('SM_StationDock'+rev)
    if 'slab' in targets:
        manifest['slab']=ground.slab(rev)
        ground.bake(rev,manifest['bay']['mesh'])
        manifest['floorVersion']=rev
    if 'cards' in targets:manifest.update(atlas=cards.page(rev),revision=rev)
    if 'link' in targets:manifest['link']='SM_DockLink'+rev
    manifest.update(period=120.,pitch=60.,fps=24,version=rev,origin=motion.BASE.tolist(),
        lights=[[x,y+motion.BASE[1],z] for x,y,z in hall.LIGHTS],
        footprint=[2400,1500],galleryY=hall.RAIL+motion.BASE[1],
        times=dict(dock=6.23,contact=7.38,raiseEnd=8.63,reverse=10.87,forward=19.01,
                   approach=25.59,stop=32.10,release=34.96,withdraw=36.73,handoff=39.88,
                   clear=45.44,supply=52.28,settle=58.39))
    out=folder/'dock.json'
    out.write_text(json.dumps(manifest,ensure_ascii=False,indent=1)+'\n','utf8')
    print(out,'FBX:',*[manifest[key]['mesh'] for key in targets if key in ('bay','driver','truck','slab')])
if __name__=='__main__':
    rev=sys.argv[1] if len(sys.argv)>1 else 'F01'
    targets=sys.argv[2:] or ['truck','driver','bay','slab','cards','link']
    src=folder/'dock.json'
    build(rev,targets,json.loads(src.read_text('utf8')) if src.is_file() else {})
