"""Single atlas and draw section for all printed details. Run from blank Blender."""
import bpy,math,json,sys
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'SourceArt/Press/Patina'
stores='--stores' in sys.argv
flow=json.loads((out.parent/'Flow/site.json').read_text('utf8')) if '--flow' in sys.argv else None
verts=[];faces=[];uv=[]
for (u,v,w,h),(x,y,z),a,b,mode in json.loads((out/'plates.json').read_text()):
    if stores and x < -900:continue
    if flow:
        original=[-1100,-400,300,1000]
        k=min(range(4),key=lambda k:abs(y-original[k]))
        y+=flow['press_y'][k]-original[k]
    if mode=='dial':
        p=[(.5*math.cos(i*math.pi/32),.5*math.sin(i*math.pi/32)) for i in range(64)]
    else:p=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
    faces.append(list(range(len(verts),len(verts)+len(p))))
    for i,j in p:
        dx,dy=((i*a,0) if mode=='side' else (-i*a,0) if mode=='other' else (0,-i*a))
        verts.append(((x+dx)*.01,-(y+dy)*.01,(z+j*b)*.01))
        uv.append(((u+w*(.5+i))/2048,1-(v+h*(.5-j))/2048))
mesh=bpy.data.meshes.new('imprint')
mesh.from_pydata(verts,[],faces)
mesh.materials.append(bpy.data.materials.new('Print'))
layer=mesh.uv_layers.new(name='UVMap')
for loop in mesh.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
o=bpy.data.objects.new('imprint',mesh)
bpy.context.collection.objects.link(o)
bpy.ops.object.select_all(action='DESELECT')
o.select_set(True)
bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str((out.parent/'Flow/SM_CellLabels.fbx') if flow else (out.parent/'Stores/SM_PressTags.fbx') if stores else (out/'SM_PlateSet.fbx')),object_types={'MESH'},use_selection=True,axis_forward='-Y',axis_up='Z',add_leaf_bones=False,bake_anim=False,path_mode='STRIP')

