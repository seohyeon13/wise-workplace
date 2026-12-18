"""Build an editable, self-contained studio model from the runtime surface generator.
Run veyron.build first, then blender --background --factory-startup --python Tools/veyron/blender.py
"""
from pathlib import Path
from collections import defaultdict
from math import radians,pi
import time
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'SourceArt/Field/Veyron'
DATA=ROOT/'Saved/CarReview'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.name='G1  •  Veyron 16.4'
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='CENTIMETERS'
scene.render.engine='CYCLES'
scene.cycles.samples=56
scene.cycles.use_denoising=True
scene.cycles.device='CPU'
scene.cycles.max_bounces=7
scene.cycles.transmission_bounces=6
scene.cycles.transparent_max_bounces=10
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.render.fps=30
scene.frame_start=1
scene.frame_end=120
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-.74
try:scene.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
scene.world=bpy.data.worlds.new('Softbox surround')
scene.world.use_nodes=True
back=scene.world.node_tree.nodes['Background']
back.inputs[0].default_value=(.32,.37,.45,1)
back.inputs[1].default_value=.36
with np.load(DATA/'Coach.npz',allow_pickle=False) as f:
    car=dict(f)
def collection(title,parent=None):
    c=bpy.data.collections.new(title)
    (parent or scene.collection).children.link(c)
    return c
def insert(name,kind,group,at=(0,0,0)):
    obj=bpy.data.objects.new(name,kind)
    obj.location=at
    group.objects.link(obj)
    return obj
def look(obj,towards):
    obj.rotation_euler=(Vector(towards)-obj.location).to_track_quat('-Z','Y').to_euler()
def mat(name,colour,metal=0.,rough=.5):
    m=bpy.data.materials.new(name)
    rgba=(*[float(v) for v in colour],1.)
    m.diffuse_color=rgba
    m.metallic=float(metal)
    m.roughness=float(rough)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    def set_value(key,v):
        if key in p.inputs:p.inputs[key].default_value=v
    set_value('Base Color',rgba)
    set_value('Metallic',float(metal))
    set_value('Roughness',float(rough))
    return m,p,set_value

art=collection('01   Veyron | 16.4')
studio=collection('02   Studio | lighting')
views=collection('03   Cameras')
root=insert('Veyron • origin at floor',None,art)
root.empty_display_type='PLAIN_AXES'
root.empty_display_size=.28
root['Wheelbase (mm)']=2710
root['Nominal length (mm)']=4462
root['Nominal width (mm)']=1998
root['Material library']='G1 · Noir'
images={}
def embedded(which):
    if which not in images:
        img=bpy.data.images.load(str(BASE/('T_Coupe'+which+'.png')))
        img.pack()
        img.filepath='//T_Coupe'+which+'.png'
        images[which]=img
    return images[which]
materials=[]
for name,settings in zip(car['style_names'],car['settings']):
    name=str(name)
    *rgb,metal,rough,field=settings
    kind=int(field)
    colour=np.maximum(.00003,np.array(rgb)**2.2)
    m,p,assign=mat(name,colour,metal,rough)
    tree=m.node_tree
    def op(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    def link(out,inp):
        tree.links.new(out,inp)
    if kind==1:
        assign('Coat Weight',1.)
        assign('Coat Roughness',.063)
        assign('Coat IOR',1.56)
        assign('Metallic',.31)
        assign('Roughness',.23)
    if kind==2:
        assign('Anisotropic IOR Level',.17)
    if kind in (5,6):
        # A single thin sheet of laminated glazing. The transparent path avoids
        # the unwanted lensing produced by a solid-volume refraction shader.
        light=op('ShaderNodeBsdfTransparent',-220,460)
        light.inputs[0].default_value=(.70,.78,.84,1) if kind==5 else (.967,.984,1.,1.)
        fresnel=op('ShaderNodeFresnel',-430,684)
        fresnel.inputs[0].default_value=1.51
        mix=op('ShaderNodeMixShader',360,434)
        link(fresnel.outputs[0],mix.inputs[0])
        link(light.outputs[0],mix.inputs[1])
        link(p.outputs[0],mix.inputs[2])
        link(mix.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
        tree.nodes['Material Output'].location=(641,336)
        assign('Metallic',1.)
        assign('Base Color',(.92,.95,1.,1.))
        m.diffuse_color=(.115,.243,.324,.32)
    if kind in (7,9,10,3):
        # Physical fine-scale grain. Preserve the macroscopic normal field.
        coord=op('ShaderNodeTexCoord',-1020,-140)
        noise=op('ShaderNodeTexNoise',-768,-98)
        noise.inputs['Scale'].default_value=310. if kind==7 else 610.
        noise.inputs['Detail'].default_value=2.2
        bump=op('ShaderNodeBump',-454,-162)
        bump.inputs['Distance'].default_value=.00021
        bump.inputs['Strength'].default_value=.19
        link(coord.outputs['Object'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs['Normal'],p.inputs['Normal'])
        if kind==7:assign('Sheen Weight',.12)
    if kind in (11,12,14,15,19):
        assign('Emission Color',(*colour,1.))
        assign('Emission Strength',{11:.11,12:.52,14:1.1,15:.61,19:.19}[kind])
    if kind in (4,17,10):
        # A second UV channel stores the selective tyre lettering and enamel.
        uv=op('ShaderNodeUVMap',-1175,441)
        uv.uv_map='Insignia' if kind in (17,10) else 'Pattern'
        mix=op('ShaderNodeMixRGB',-419,375)
        mix.inputs[1].default_value=(*colour,1.)
        if kind==4:
            weave=op('ShaderNodeTexChecker',-887,461)
            weave.inputs['Scale'].default_value=1.65
            link(uv.outputs[0],weave.inputs['Vector'])
            mix.inputs[1].default_value=(.004,.006,.009,1.)
            mix.inputs[2].default_value=(.023,.025,.027,1.)
            link(weave.outputs['Fac'],mix.inputs[0])
        else:
            tex=op('ShaderNodeTexImage',-896,441)
            tex.image=embedded('Lettering')
            tex.extension='REPEAT' if kind==10 else 'CLIP'
            link(uv.outputs[0],tex.inputs['Vector'])
            mix.inputs[2].default_value=(.93,.91,.85,1.) if kind==17 else (.047,.048,.052,1.)
            link(tex.outputs['Color'],mix.inputs[0])
        link(mix.outputs[0],p.inputs['Base Color'])
    materials.append(m)

# Preserve X back, Y right, Z up in metres. Each part's vertices are relative to
# the real hinge/axle rather than to arbitrary mesh bounding boxes.
art_groups={}
points=car['p'].astype('f')
faces=car['tri']
indices=defaultdict(list)
for i,(name,group) in enumerate(zip(car['label'],car['group'])):
    if group=='Shadow':continue
    j,k=car['first'][i:i+2]
    indices[(str(group),str(name))].append(faces[j:k])
def axis(group):
    if group=='Steering':
        return [178.,-38.6,68.3]
    s=-1 if group.endswith('L') else 1
    if group.startswith('Door'):return [145.,89.*s,67.5]
    if 'Front' in group:return [92.9,85.7*s,34.]
    if 'Rear' in group:return [363.9,80.85*s,35.5]
    return [223.1,0.,0.]
def get_group(group):
    if group in art_groups:return art_groups[group]
    ref=np.array(axis(group),dtype='f')
    pretty={'Coach':'Body, lamps & cockpit','DoorL':'L • driver door','DoorR':'R • passenger door',
            'Steering':'Steering wheel'}.get(group,group.replace('Brake','Caliper · '))
    coll=collection(pretty,art)
    obj=insert('Axis  |  '+pretty,None,coll,(ref-[223.1,0.,0.])*.01)
    obj.parent=root
    obj.empty_display_size=.154
    obj.empty_display_type='ARROWS'
    obj['Game part']=group
    if group=='DoorL':
        for frame,angle in ((1,0.),(12,0.),(35,-61.),(69,-61.),(92,0.),(120,0.)):
            obj.rotation_euler.z=radians(angle)
            obj.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    art_groups[group]=(coll,obj,ref)
    return art_groups[group]
triangle_count=0
for (group,title),sets in indices.items():
    coll,base,anchor=get_group(group)
    tris=np.concatenate(sets)
    if not len(tris):continue
    old,remap=np.unique(tris.ravel(),return_inverse=True)
    remap=remap.reshape(-1,3)
    verts=(points[old]-anchor)*.01
    mesh=bpy.data.meshes.new(title)
    mesh.from_pydata(verts.tolist(),[],remap.tolist())
    mesh.update()
    if mesh.validate(verbose=False):raise ValueError('Invalid input triangles in '+title)
    obj=insert(title+' | '+group,mesh,coll)
    obj.parent=base
    obj['Game part']=group
    obj['Triangle count']=len(remap)
    triangle_count+=len(remap)
    hit,lookup=np.unique(car['style'][tris[:,0]],return_inverse=True)
    for key in hit:mesh.materials.append(materials[int(key)])
    mesh.polygons.foreach_set('material_index',lookup.ravel().astype(np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(remap),dtype=np.bool_))
    mesh.normals_split_custom_set_from_vertices(car['n'][old].tolist())
    uv=car['uv'][tris.ravel()].astype(np.float32)
    layer=mesh.uv_layers.new(name='Pattern')
    layer.data.foreach_set('uv',uv.ravel())
    k=car['settings'][car['style'][tris.ravel()],5]
    if np.any((k==17)|(k==10)):
        uv2=uv.copy()
        wheel=(k==10)
        uv2[:,1]=1.-uv[:,1]*.663
        # Repeat in the sampler to avoid stretching a whole word across a seam.
        uv2[wheel,0]=uv[wheel,0]*3.
        uv2[wheel,1]=1.-(.715+.258*np.mod(uv[wheel,1]/4.15,1.))
        uv2[wheel&((uv[:,1]<=28.)|(uv[:,1]>=33.))]=[-1.,-1.]
        other=mesh.uv_layers.new(name='Insignia')
        other.data.foreach_set('uv',uv2.ravel())
    occlusion=mesh.attributes.new('Baked visibility','FLOAT','POINT')
    occlusion.data.foreach_set('value',np.ascontiguousarray(car['ao'][old],dtype=np.float32))
    mesh.update()
# Seamless grey cyclorama for checking both the dark lacquer and silver highlight shapes.
floor=bpy.data.meshes.new('Cyclorama')
path=[(-20.,-.003),(6.,-.003)]
for a in np.linspace(0.,pi*.5,26)[1:]:
    path.append((6.+3.*np.sin(a),-.003+3.*(1.-np.cos(a))))
path.append((9.,18.))
coords=[(x,y,z) for y,z in path for x in (-31.,31.)]
floor.from_pydata(coords,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)])
floor.materials.append(mat('Studio • warm concrete',(.201,.207,.215),.01,.49)[0])
floor.update()
floor.polygons.foreach_set('use_smooth',np.ones(len(floor.polygons),dtype=np.bool_))
insert('Studio • infinity',floor,studio)
def softbox(name,at,focus,size,height,energy,tint=(1.,1.,1.)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=energy
    data.shape='RECTANGLE'
    data.size=size
    data.size_y=height
    data.color=tint
    obj=insert(name,data,studio,at)
    look(obj,focus)
softbox('Ceiling scrim',(-.6,-.3,5.4),(0.,0.,.52),6.3,2.4,490.,(.91,.96,1.))
softbox('Key • front left',(-4.6,-3.2,3.7),(-.5,0.,.42),4.7,2.1,330.,(1.,.965,.918))
softbox('Rim • high right',(.45,3.6,3.9),(0.,0.,.8),7.,.54,550.,(.81,.90,1.))
softbox('Sweep • quarter panel',(4.7,-2.1,2.7),(1.,0.,.59),3.1,1.7,347.)
softbox('Lower reflection',(-.65,-5.,.94),(.1,.1,.64),5.,.29,78.)
softbox('Grille • strip',(-5.54,1.1,1.2),(-1.5,0.,.61),.73,3.6,134.)
def camera(title,at,target,lens):
    data=bpy.data.cameras.new(title)
    data.lens=lens
    data.clip_start=.009
    data.clip_end=300.
    obj=insert(title,data,views,at)
    look(obj,target)
    return obj
scene.camera=camera('01 • Front three quarter',(-10.9,-6.19,1.77),(-.17,0.,.58),99.)
camera('02 • Profile',(0.,-8.4,1.13),(0.,0.,.60),56.)
camera('03 • Rear three quarter',(6.87,-5.65,2.02),(.15,0.,.61),61.)
camera('04 • Rear',(8.45,.03,1.27),(.1,0.,.55),79.)
camera('05 • Head on',(-8.35,.03,1.2),(-.73,0.,.60),81.)
camera('06 • Dash',(.14,-.385,.979),(-.71,-.163,.661),23.)
camera('07 • Rim detail',(-1.89,-2.21,.52),(-1.30,-.973,.37),35.)
camera('08 • Entry',(-4.1,-6.43,2.11),(.0,-.38,.64),48.)
for n,f in [('Closed',1),('Open',35),('Close door',69),('Latched',92)]:scene.timeline_markers.new(n,frame=f)
scene.frame_set(1)
scene['Runtime groups']=len(art_groups)
scene['Surface triangles']=triangle_count
scene['Authoring']='Tools/veyron/build.py + blender.py'
info=bpy.data.texts.new('Read me')
info.write('SafeFactory   /   G1   /   Veyron 16.4\n\n'
           'Coordinates are in metres. X runs from nose to tail, Y to the right, Z up.\n'
           'The model, material swatches and custom normals use the runtime surface generator.\n'
           'Use the Axis objects for door and wheel motion. The left door opens on frames 12–35.\n'
           'Front and rear calipers stay fixed when their wheels rotate.\n'
           'The floor and softboxes belong to the Studio collection. They are not game geometry.\n'
           'Switch cameras from the Cameras collection. All lettering is packed in this file.\n')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.region_3d.view_distance=5.95
            v.region_3d.view_location=(0.,0.,.55)
            v.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            v.shading.color_type='MATERIAL'
            v.shading.show_cavity=True
            v.shading.cavity_type='WORLD'
            v.overlay.show_overlays=False
            v.clip_start=.009
            v.lens=56.
assert triangle_count>150000 and len(art_groups)==12
print('G1 studio',len(indices),'components',len(materials),'finishes',triangle_count,'triangles')
bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'Veyron.blend'),compress=True,relative_remap=False)
