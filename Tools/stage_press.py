"""Create editable Blender reference and reusable FBX modules for the first factory."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
art = root/'SourceArt'
out = art/'Press'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
stage=json.loads((art/'Layouts/s01.json').read_text(encoding='utf8'))
spec=json.loads((root/'Reference/shared/scenarios/s01.json').read_text(encoding='utf8'))
modules={}
placements=[]
lights=[]
def xyz(p):
    return Vector((p[0]/100,-p[1]/100,p[2]/100))

def paint(name,rgb):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*rgb,1)
    return mat

def stripes():
    objs=[]
    for i,zone in enumerate(spec['zones']):
        x,z,w,d = (zone[k] for k in ('x','z','w','d'))
        aisle=zone.get('kind')=='aisle'
        t=.10 if aisle else .08
        rgb=tuple((int(zone['color'][j:j+2],16)/255)**2.2 for j in (1,3,5))
        mat=paint('Line_%02d'%i,rgb)
        for sign in [-1,1]:
            pairs=[]
            if not aisle or d>=w: pairs.append((x+sign*w/2,z,t,d))
            if not aisle or d<w: pairs.append((x,z+sign*d/2,w,t))
            for px,pz,sx,sz in pairs:
                bpy.ops.mesh.primitive_plane_add(size=1,location=(px,-pz,.006))
                o=bpy.context.object
                o.scale=(sx,sz,1)
                o.data.materials.append(mat)
                objs.append(o)
    return objs

def emit(asset, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects: obj.select_set(True)
    assert objects,asset
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.fbx(filepath=str(out/(asset+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,
        add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True)
    modules[asset]=objects

def load(asset,path,state):
    bpy.ops.object.select_all(action='DESELECT')
    old=set(bpy.data.objects)
    status=bpy.ops.import_scene.gltf(filepath=str(art/'models'/path))
    assert 'FINISHED' in status,path
    incoming=[o for o in bpy.data.objects if o not in old]
    keep=[]
    for o in incoming:
        name=o.name.split('.')[0]
        if name.startswith('lamp_') and name[5:].isdigit():
            lights.append([round(n*100,3) for n in (o.matrix_world.translation.x,-o.matrix_world.translation.y,o.matrix_world.translation.z)])
        if o.type!='MESH':continue
        ancestor=o
        while ancestor is not None and state.get(ancestor.name.split('.')[0]) is not False:
            ancestor=ancestor.parent
        if ancestor is not None:continue
        if name in ('outside_light','window_glass'):
            mat=paint('SF_Daylight_'+name,(.79,.85,.9))
            mat.use_nodes=True
            shader=mat.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Emission Color'].default_value=(.87,.92,1,1)
            shader.inputs['Emission Strength'].default_value=.9
            o.data.materials.clear()
            o.data.materials.append(mat)
        keep.append(o)
    for o in keep:
        world=o.matrix_world.copy()
        o.parent=None
        o.matrix_world=world
        for m in o.data.materials:
            if m and not m.name.startswith('SF_'):m.name='SF_'+asset+'_'+m.name
    for o in incoming:
        if o not in keep: bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.update()
    emit(asset,keep)

def place(asset,key,pos,yaw):
    base=bpy.data.objects.new(key+'_'+asset,None)
    scene.collection.objects.link(base)
    base.location=xyz(pos)
    base.rotation_euler.z=math.radians(-yaw)
    for o in modules[asset]:
        dup=o.copy()
        scene.collection.objects.link(dup)
        dup.parent=base
    placements.append(dict(asset=asset,key=key,xyz=pos,yaw=yaw))

load('Hall','env/factory_01.glb',{})
place('Hall','Factory',[0,0,0],0)
emit('Lines',stripes())
place('Lines','Markings',[0,0,0],0)
variants={}
for row in stage['actors']:
    path=row['model']
    if path.startswith('characters/'):continue
    assert row['available'],path
    variant=(path,json.dumps(row['state'],sort_keys=True))
    if variant not in variants:
        asset='SM_'+Path(path).stem+'_'+str(len(variants))
        load(asset,path,row['state'])
        variants[variant]=asset
    place(variants[variant],row['key'],row['xyz'],row['yaw'])
for group in modules.values():
    for obj in group: bpy.data.objects.remove(obj,do_unlink=True)
for i,pt in enumerate(lights):
    loc=xyz(pt)
    data=bpy.data.lights.new('Ceiling_%02d'%i,'AREA')
    data.energy=210
    data.shape='DISK'
    data.size=.6
    obj=bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(obj)
    obj.location=loc-Vector((0,0,.16))
bpy.ops.object.camera_add(location=xyz(stage['camera']))
cam=bpy.context.object
cam.rotation_euler=(xyz(stage['target'])-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=23
scene.camera=cam
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Indoor')
scene.world.color=(.18,.2,.22)
manifest=dict(actors=placements,camera=stage['camera'],target=stage['target'],lights=lights)
(out/'scene.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(art/'PressLayout.blend'),compress=True)
print('S01_OK',len(modules),'modules',len(placements),'placements',len(lights),'fixtures')

