"""Blender background export of stocked bays and continuous indoor utility details."""
from pathlib import Path
import json,sys,math,bpy,numpy as np,runpy
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import detail_press as d
out=root/'SourceArt/Press/Stores'
flow=json.loads((out.parent/'Flow/site.json').read_text('utf8')) if '--flow' in sys.argv else None
if flow:out=out.parent/'Flow'
campus=sys.argv[sys.argv.index('--campus')+1] if '--campus' in sys.argv else ''
if campus:
    assert flow and '--retool' in sys.argv and campus.isalnum()
    out=out.parent/'Campus'
d.out=out
slots=[bpy.data.materials.new(k) for k in ('StockMetal','StockPaper','StockPrint','StockFilm')]
only="--utilities-only" in sys.argv or bool(flow)
for record in [] if only else json.loads((out/'bays.json').read_text()).values():
    name=record['name'];shape=np.load(root/'Saved'/(name+'.npz'))
    mesh=bpy.data.meshes.new(name)
    p=shape['p']*np.array([.01,-.01,.01])
    q=shape['q']
    mesh.from_pydata(p.tolist(),[],q.tolist())
    for m in slots[:len(record['new_slots'])]:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',shape['ids'])
    for key in ('uv','shade'):
        layer=mesh.uv_layers.new(name=key)
        layer.data.foreach_set('uv',shape[key][q].astype('f').ravel())
    mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH'},use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
d.gallery(True,flow)
box,tube=d.box,d.tube
N,J,F,O,P,Y='TrimNickel','TrimJoint','TrimFrame','TrimOrange','TrimPipe','TrimOchre'
def chain(m,path,r,n=9):
    for a,b in zip(path,path[1:]):tube(m,a,b,r,n)
# The inner wall has a washable kick plate, aluminium glazing stops, split lights and seals.
for s in [-1,1]:
    for y in range(-1500,1501,600):
        for z in [119,222,260]:
            box(J,(1185*s,y,z),(9,202,4))
            box(N,(1180*s,y,z),(3.5,201,2.4))
        for t in [-99,-50,0,50,99]:
            box(J,(1185*s,y+t,190),(8,4,142))
            box(N,(1180*s,y+t,190),(3,2.4,141))
        box(N,(1175*s,y,116),(18,209,4.5))
        for t in [-82,82]:box(F,(1174*s,y+t,111),(17,4,7))
        for dy in [-12,12]:
            box(F,(1178*s,y+dy,218),(3,14,4))
    for y in range(-1800,1801,600):
        # Flanges, through bolts and gusset at column heads.
        for t in [-1,1]:
            box(F,(1144*s,y+t*14,249),(6,5,390))
            box(F,(1142*s,y+t*16,405),(7,8,82))
        for z in [78,162,368,419]:
            box(J,(1143*s,y,z),(6,36,18))
            for t in [-11,11]:
                for dz in [-5,5]:tube(N,(1140*s,y+t,z+dz),(1136*s,y+t,z+dz),1.85,6)
        for dx in [-1,1]:
            y0=y+dx*180
            if abs(y0)>1940:continue
            # The shared A1 kick plate is separate from the hall wall. Stop it
            # at the new jamb on both sides, leaving the entire crossing clear.
            lo,hi=y0-165,y0+165
            if campus and lo<1185 and hi>1015:hi=1014.
            assert hi>lo
            box(F,(1178*s,(lo+hi)/2,25),(3,hi-lo,48))
            box(N,(1175*s,(lo+hi)/2,49),(6,hi-lo,3))
    for z in [288,301,311]:
        tube(N,(1169*s,-1970,z),(1169*s,1970,z),2.24,12)
        for y in range(-1940,1961,200):
            box(F,(1172*s,y,z),(12,4,9))
    for y in [-1744,-520,690,1360]:
        box(J,(1164*s,y,168),(24,52,85))
        box(N,(1150*s,y,168),(5,49,81))
        for j in range(6):box(F,(1147*s,y,140+j*3),(1.35,30,1.4))
        for t in [-14,0,14]:
            tube(J,(1160*s,y+t,206),(1160*s,y+t,219),3.1,8)
            tube(N,(1160*s,y+t,219),(1160*s,y+t,288),2.4)
        box(Y,(1147*s,y,184),(1.6,13,13))
        box(J,(1146*s,y,186),(1,1.1,5))
        box(J,(1146*s,y,181),(1,1.1,1.1))
# Rear of presses. Enclosed services stay below the crane rails.
for x in [-888,-874,-858]:
    tube(F,(x,-1920,386),(x,1340,386),3.1)
for y in range(-1850,1260,175):
    box(N,(-875,y,381),(52,5,5))
    box(J,(-1007,y,376),(315,5,4))
    tube(F,(-1158,y,415),(-898,y,377),2.8,6)
for i,y in enumerate(flow["press_y"] if flow else [-1100,-400,300,1000]):
    x=-793
    box(F,(x,y+96,164),(14,14,328))
    box(J,(x,y+96,6),(34,34,12))
    for t in [-12,12]:
        for j in [-12,12]:tube(N,(x+t,y+96+j,12),(x+t,y+96+j,15),2,6)
    box(J,(x+9,y+96,160),(31,59,106))
    box(N,(x+26,y+96,160),(5,56,102))
    box(F,(x+29,y+96,154),(2,39,24))
    for j in range(6):box(N,(x+30,y+96,145+j*3.6),(1.2,38,1.67))
    for j in range(3):
        x0=-888+j*15
        cy=y+81+15*j
        chain([J,P,N][j],[(x0,cy,386),(x0,cy,373),(x0+7,cy,363),(x-9,cy,363),(x,cy,354),(x,cy,211)],2.35,12)
        tube(F,(x,cy,211),(x,cy,221),3.5,8)
        chain(J,[(x+11,cy,112),(x+11,cy,78),(x+15,cy,57),(x+25,cy-9,50),(-727,y+39,54),(-687,y+28,66)],1.58)
    # Small articulated task light fixed to the back upright.
    chain(F,[(x,y+96,275),(-767,y+96,274),(-748,y+86,280),(-682,y+78,281),(-632,y+73,272)],2.32)
    tube(J,(-632,y+73,271),(-632,y+73,259),9,20)
    tube('TrimPaper',(-632,y+73,259),(-632,y+73,257.8),8.6,20)
# Light-gauge roof sections and battens split up the otherwise continuous sheet metal.
for y in range(-1900,1931,200):
    for s in [-1,1]:
        for j in [-1,1]:
            tube(F,(0,y+j*3,844),(1180*s,y+j*3,590),3.7,4)
        for x in [230,482,740,990]:
            roof=844-x*.215
            box(J,(x*s,y,roof-5),(13,18,8))
            tube(N,(x*s,y,roof-13),(x*s,y,roof),1.94,6)
for s in [-1,1]:
    x0=908*s
    for dx in [-26,26]:box(J,(x0+dx,0,554),(5,3900,8))
    for y in range(-1940,1941,35):box(N,(x0,y,553),(56,3,1.2))
    for j in range(-2,3):tube(J,(x0+j*8,-1940,557),(x0+j*8,1940,557),3.76,8)
    for y in range(-1940,1941,270):
        for t in [-1,1]:tube(N,(x0+t*25,y,554),(x0+t*25,y,646),1.12)
from finish_utilities import finish
retool='--retool' in sys.argv
if retool:assert flow
finish(d,flow,retool)
d.emit('SM_Park_Trim_'+campus if campus else 'SM_ServiceFlowD' if retool else 'SM_ServiceFlow' if flow else 'SM_Utilities',[])
sys.argv.append('--stores')
if not retool and (not only or flow):runpy.run_path(str(root/'Tools/plate_mesh.py'))

