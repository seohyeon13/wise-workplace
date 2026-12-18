"""Run on PressLayout.blend. Emit UV0 for the response bake and a separate print sheet."""
import bpy,bmesh,sys,math,json,subprocess,os
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from catalog_blender import *
out=root/'SourceArt/Press/Patina'
d.out=out
out.mkdir(exist_ok=True)
def hardware():
    # Extended cast crown, radiused corners and sheet-metal return with a recessed seam.
    box(G,(0,-9,248.6),(109,112,19),2.05)
    box(J,(0,-8,239.1),(108.2,110.2,.45))
    box(G,(0,46,248.8),(103,3,17),.93)
    for s in (-1,1):
        cyl(S,42*s,-30,257.5,5.35,2.3)
        ring(J,s*42,-30,263,4.35,1.56,18)
        box(G,(s*37,1,186),(22,82,10),1.48)
        box(N,(s*37,33,179),(8,12,7),.52)
        bolt(s*43,47.5,248,1.27)
        # Motor enclosure and access covers replace the toy-like end cap.
        box(G,(s*65,-20,200),(6.8,98,91),3.22)
        box(S,(s*68.45,-20,199),(1.3,87,81),.53)
        box(G,(s*69.1,-20,199),(1.55,85,79),.66)
        for i in range(9):
            box(F,(s*70,-38,185+i*3.24),(.64,31,1.6))
            box(G,(s*70.38,-38,185.78+i*3.24),(1.27,31.6,1.37))
        for y in [-59,18]:
            for z in [164,199,234]:axle(S,69.9*s,y,z,1.25,1.45*s,6)
        axle(N,69*s,1,221,6.2,2.3*s)
        axle(F,71*s,1,221,4.4,2*s,6)
        # Drive cable comes down the side, terminates in a steel gland.
        for i in range(3):
            pts=[(s*(71+i*.8),3-i*4,219),(s*(73+i*.8),3-i*4,213)]
            pts+=[(s*(74+i*.8),2-i*4-13*(1-math.cos(j*math.pi/12)),210-j*6.25) for j in range(13)]
            pts+=[(s*71,-26-4*i,127),(s*65,-30-4*i,121),(s*49,-30-4*i,118)]
            rod([T,S,T][i],pts,1.15,9)
            axle(N,47*s,-30-i*4,118,2.25,8*s,6)
        for z in [175,151]:
            box(S,(s*74,-15 if z==175 else -26,z),(8,19,2.7))
        # Height adjusters and compression pads.
        for y in [-62,48]:
            cyl(J,38*s,y,0,11,3.5)
            cyl(Y,38*s,y,3.5,10.4,3.85)
            cyl(S,38*s,y,7.35,6.5,1.55)
            cyl(N,38*s,y,8.9,3,2.7,6)
        box(G,(s*38,41,49),(17,25,72),2.6)
        box(G,(s*38,32,14),(17,38,14),1.34)
        for z in (27,48,67):
            bolt(s*38,53.62,z,1.08)
        box(F,(s*23.5,34,141),(4.6,19,37),.8)
        for z in (126,135,144,153):
            bolt(s*24,43.43,z,.94)
        # Column seals and guide rods.
        cyl(N,15*s,35,108,2.14,16)
        cyl(S,15*s,35,107,3.27,4)
        cyl(J,15*s,35,111,2.97,1.1)
        box(J,(s*20,38,95),(8,14,4),.61)
        bolt(s*20,45,95,1.25)
    box(R,(0,34,120),(46,22,7),.7)
    box('TrimDeep',(0,29,109),(43.5,32,4.8),.33)
    box(N,(0,26,105),(36,26,2.95),.45)
    box(N,(0,48.7,86.7),(91,2.1,7.8),.36)
    for x in range(-36,37,12):front(J,x,49.75,86.7,1.35,.2,12)
    box('TrimDeep',(0,53.3,82),(81,3,3.55),.44)
    box(G,(0,49,150),(39,3.6,25),1.25)
    box(F,(0,51,149),(36,.86,20),.41)
    for x in (-17,17):
        for z in (140.5,157.5):bolt(x,51.5,z,.58)
    # Weatherproof instrument case, hinges and trapped loom.
    box(G,(-66,41,109),(24,13,65),1.36)
    box(F,(-66,47.9,113),(22,1.35,56),.65)
    for z in (95,127):cyl(S,-78,45,z,1.5,8)
    for x in (-73,-67,-61):
        cyl(J,x,39,73,2.15,6)
        rod(T,[(x,39,74),(x-1,39,67),(x-2,37,60),(x+1,35,54),(x+9,28,51),(-42,27,51)],1.17)
    # Gear position indicator and steel instrument bezel.
    front(S,0,48,219,16.3,1.82,64)
    front(T,0,49.82,219,15.42,.84,64)
    ring(N,0,50.68,219,14.5,.58,56)
    for i in range(4):
        a=(i+.5)*math.pi*.5
        bolt(math.sin(a)*15,50.69,219+math.cos(a)*15,.44)
def export(name,objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH'},use_selection=True,
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,
        use_mesh_modifiers=True,mesh_smooth_type='FACE',path_mode='STRIP')
def build(group,name):
    objects=[obj for obj in d.press_base(group) if not obj.name.startswith('flywheel__')]
    press()
    hardware()
    mod=d.emit(name,[],False)
    objects.insert(0,mod)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    # Keep the original UVs on all existing legends and warning signs.
    triangles=[]; tag=[]; owners=[]
    for obj in objects:
        if obj!=mod and not any(t in obj.name for t in ['press_green','press_yellow','steel_dark','switch_grey','box_orange']): continue
        ev=obj.evaluated_get(deps)
        mesh=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
        obj.modifiers.clear()
        obj.data=mesh
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free();mesh.update()
        if not mesh.uv_layers:mesh.uv_layers.new(name='UVMap')
        mesh.uv_layers[0].name='UVMap'
        p=np.array([[v.co.x,-v.co.y,v.co.z] for v in mesh.vertices])*100
        faces=np.array([list(f.vertices) for f in mesh.polygons])
        triangles.extend(p[faces])
        owners.append((mesh,len(faces)))
    np.save(out/(name+'.npy'),np.asarray(triangles,dtype='f'))
    print('unwrap',name,len(triangles),flush=True)
    subprocess.run([os.environ['BAKE_PYTHON'],str(root/'Tools'/'patina_unwrap.py'),name],check=True)
    uv=np.load(out/(name+'_uv.npy'))
    idx=0
    for mesh,n in owners:
        mesh.uv_layers[0].data.foreach_set('uv',uv[idx:idx+n].astype('f').ravel())
        idx+=n
        mesh.update()
    export(name,objects)
    return dict(name=name,bounds=calculate(objects),new_slots=d.slots)
info={}
for a,n,g in [('SM_press_0','SM_Cast02','Hazard_SM_press_0'),('SM_press_14','SM_Cast01','Prop_022_SM_press_14')]:
    info[a]=build(g,n)
(out/'models.json').write_text(json.dumps(info,indent=2),'utf8')
print('READY PRESS',flush=True)
