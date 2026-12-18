"""Run on the local PressLayout.blend in background. Geometry uses local centimetres."""
import math, json, bpy, bmesh
from mathutils import Vector, Matrix
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]
out=root/'SourceArt/Press/Detail'
out.mkdir(exist_ok=True)
if __name__=='__main__':
    # Project the real triangles of the installed equipment for the baked floor response.
    foot={}
    for obj in bpy.data.objects:
        if obj.type!='MESH' or not obj.parent or obj.parent.name.startswith(('Factory','Markings')):continue
        vs=[obj.matrix_world@v.co for v in obj.data.vertices]
        pts=[(round(p.x*100,2),round(-p.y*100,2),round(p.z*100,2)) for p in vs]
        faces=foot.setdefault(obj.parent.name,[])
        for tri in obj.data.loop_triangles:
            points=[pts[i] for i in tri.vertices]
            if min(p[2] for p in points)<350: faces.append(points)
    (out/'footprints.json').write_text(json.dumps(foot),encoding='utf8')
palette={}
def xyz(x,y,z):return Vector((x*.01,-y*.01,z*.01))
def part(mat):
    if mat not in palette:
        palette[mat]=bpy.data.materials.new(mat)
    if mat not in slots:slots.append(mat)
    return slots.index(mat)
def finish(verts,material):
    idx=part(material)
    for v in verts:
        for f in v.link_faces:f.material_index=idx
def box(mat,pos,dims,bevel=0,tilt=0):
    if bevel: prior=set(bm.faces)
    t=Matrix.Translation(xyz(*pos))@Matrix.Rotation(tilt,4,'Y')@Matrix.Diagonal((*[s*.01 for s in dims],1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=t)['verts']
    if bevel:
        edges=list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm,geom=edges,offset=bevel*.01,segments=3,affect='EDGES',clamp_overlap=True)
        idx=part(mat)
        for face in bm.faces:
            if face not in prior:face.material_index=idx
        return
    finish(verts,mat)
    for v in verts:v.tag=True
def tube(mat,a,b,r,n=12):
    d=xyz(*b)-xyz(*a)
    t=Matrix.Translation((xyz(*b)+xyz(*a))*.5)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
    verts=bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=n,radius1=r*.01,radius2=r*.01,depth=d.length,matrix=t)['verts']
    finish(verts,mat)
    for v in verts:
        v.tag=True
        for f in v.link_faces:
            if len(f.verts)==4 and n>7:f.smooth=True
def bolt(x,y,z,r=1):
    tube('TrimJoint',(x,y,z),(x,y+.32,z),r*1.42,14)
    tube('TrimNickel',(x,y+.32,z),(x,y+1.15,z),r,6)
def emit(name,objects,export=True):
    mesh=bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for key in slots:mesh.materials.append(palette[key])
    mod=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(mod)
    if not export:return mod
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects+[mod]:obj.select_set(True)
    bpy.context.view_layer.objects.active=mod
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH'},use_selection=True,
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,
        use_mesh_modifiers=True,mesh_smooth_type='FACE',path_mode='STRIP')
    print(name,len(mesh.polygons),'new polygons',slots)
    return mod

def clone_local(group):
    parent=bpy.data.objects[group]
    result=[]
    for obj in parent.children:
        dup=obj.copy()
        dup.data=obj.data.copy()
        m=parent.matrix_world.inverted()@obj.matrix_world
        dup.parent=None
        bpy.context.collection.objects.link(dup)
        dup.matrix_world=Matrix.Identity(4)
        dup.data.transform(m)
        key=obj.name.split('.')[0]
        if key in ('body__press_green','body__press_green_dark','body__switch_grey','slide__press_green_dark','body__box_orange'):
            # Weld split GLB normals before rounding the cast steel edges.
            b=bmesh.new()
            b.from_mesh(dup.data)
            bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.00002)
            bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
            b.to_mesh(dup.data)
            b.free()
            if dup.data.has_custom_normals:
                bpy.context.view_layer.objects.active=dup
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bev=dup.modifiers.new('Cast radii','BEVEL')
            bev.width=.016 if key=='body__press_green' else .005
            bev.segments=3
            bev.limit_method='ANGLE'
            bev.angle_limit=.6
            bev.harden_normals=True
            w=dup.modifiers.new('Casting normals','WEIGHTED_NORMAL')
            w.keep_sharp=True
        result.append(dup)
    return result
def press_base(group):
    global bm,slots
    bm=bmesh.new()
    slots=[]
    objs=clone_local(group)
    # Recessed hatch, louvres, engraved plate, retaining bolts and slide guides.
    box('TrimJoint',(0,40.4,218),(63,1.1,38),.44)
    box('TrimEnamel',(0,41.7,218),(61,1.9,36),.8)
    for x in [-27,27]:
        for z in [204,232]:bolt(x,42.65,z,1.04)
    for i in range(7):
        z=209+i*2.9
        box('TrimJoint',(12,42.78,z),(19,.42,1.8),.14)
        box('TrimEnamel',(12,43.12,z+.55),(19.5,1.12,1.13),.38)
    box('TrimNickel',(-13,42.86,229),(18,.5,5),.18)
    box('TrimJoint',(-13,42.97,207),(18,.7,4),.14)
    for i in range(13):
        box('TrimNickel',(-20+i*1.13,43.37,207),(.34 if i%3 else .7,.1,1.8))
    box('TrimOchre',(-13,42.95,218),(8,.6,8),.25,pi/4)
    box('TrimJoint',(-13,43.4,219),(.86,.4,4.2))
    box('TrimJoint',(-13,43.4,215.8),(.86,.4,.88))
    for s in [-1,1]:
        box('TrimNickel',(s*23.6,41.6,148),(6.3,3.6,48),.35)
        for z in [129,166]:bolt(s*23.6,43.4,z)
        box('TrimJoint',(31*s,12,90.18),(2.35,52,.33))
        box('TrimNickel',(31*s,21,92),(10,7,3.45),.4)
        tube('TrimJoint',(31*s,21,93),(31*s,21,95),1.7,6)
        for z in [114,143]:bolt(-110+s*12.3,49.1,z,.68)
        for y in (-64,48):
            tube('TrimNickel',(s*38,y,8),(s*38,y,10),2.6)
            tube('TrimJoint',(s*38,y,10),(s*38,y,12),1.65,6)
    for i in range(8):
        angle=i*pi/4
        y=-20+36*cos(angle); z=182+36*sin(angle)
        tube('TrimJoint',(-65,y,z),(-65.5,y,z),2.55,12)
        tube('TrimNickel',(-65.5,y,z),(-66.65,y,z),1.7,6)
    for i in range(10):
        x=-19+i*4.5
        tube('TrimJoint',(x,-50,262),(x+.92,-50,262),18.06,24)
    for x in [10,18,26]:
        tube('TrimJoint',(x,55.08,74),(x,55.74,74),3.04,18)
    for y in [-54,-41]:
        for z in [138,172]:
            tube('TrimNickel',(44,y,z),(53,y,z),2.6,6)
        arc=[(52+10*sin(t*pi/16),y,155-17*cos(t*pi/16)) for t in range(17)]
        for a,b in zip(arc,arc[1:]):tube('TrimJoint',a,b,1.47,8)
    return objs
if __name__=='__main__':
    for name,group in [('SM_ForgedTraining','Hazard_SM_press_0'),('SM_ForgedLine','Prop_022_SM_press_14')]:
        emit(name,press_base(group))
def gallery(stores=False,flow=None):
    global bm,slots
    # Overhead infrastructure is above the crane travel envelope and inside the hall.
    bm=bmesh.new()
    slots=[]
    for s in [-1,1]:
        x=s*826
        tube('TrimNickel',(x,-1950,571),(x,1950,571),21,28)
        for y in range(-1900,1950,120):tube('TrimJoint',(x,y,571),(x,y+2.4,571),22,28)
        for y in range(-1800,1810,300):
            for i in [-1,1]:box('TrimNickel',(x+i*22,y,615),(1.2,4,92))
            box('TrimJoint',(x,y,548),(48,5,4))
        x=s*358
        tube('TrimPipe',(x,-1970,635),(x,1970,635),5.2,14)
        for y in range(-1650,1651,300):
            tube('TrimNickel',(x,y-4,635),(x,y+4,635),6.6)
            tube('TrimNickel',(x,y,641),(x,y,755),.98,8)
            tube('TrimPipe',(x,y,635),(x+s*252,y,635),2.6,10)
            tube('TrimPipe',(x+s*252,y,635),(x+s*252,y,621),2.6,10)
            tube('TrimOchre',(x+s*252,y,621),(x+s*252,y,617),3.5,10)
        for z in [337,350,362]:
            tube('TrimNickel',(s*1144,-1966,z),(s*1144,1966,z),3.1)
        for y in range(-1800,1801,300):
            box('TrimJoint',(s*1148,y,350),(6,5,44))
            for z in [337,350,362]:tube('TrimJoint',(s*1144,y-2,z),(s*1144,y+2,z),4.2)
    for x in [-742,-700]:box('TrimNickel',(x,0,590),(2,3900,10))
    for y in range(-1920,1921,36):box('TrimNickel',(-721,y,586),(43,3.5,1.7))
    for x in range(-736,-699,7):tube('TrimJoint',(x,-1950,590),(x,1950,590),2.55,8)
    for y in range(-1800,1801,150):
        for x in [-743,-699]:tube('TrimNickel',(x,y,585),(x,y,672),.85,6)
    # Conduit rings, corrugated hose sections and anchoring hardware.
    def hose(points,mat,r):
        for a,b in zip(points,points[1:]):tube(mat,a,b,r,10)
    def plaque(text,x,y,z,size,mat):
        c=bpy.data.curves.new('stamp','FONT')
        c.body=text
        c.align_x='CENTER'
        c.align_y='CENTER'
        c.size=size*.01
        c.extrude=.0008
        c.resolution_u=3
        obj=bpy.data.objects.new('stamp',c)
        bpy.context.collection.objects.link(obj)
        mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        mesh.transform(Matrix.Translation(xyz(x,y,z))@Matrix.Rotation(-pi/2,4,'Z')@Matrix.Rotation(pi/2,4,'X'))
        # Rotate the lettering to face the aisle (+X), reading from north to south.
        mesh.transform(Matrix.Translation(xyz(x,y,z))@Matrix.Rotation(pi,4,'Z')@Matrix.Translation(-xyz(x,y,z)))
        marker=part(mat)
        for f in mesh.polygons:f.material_index=marker
        bm.from_mesh(mesh)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)
    for j,y in enumerate(flow["press_y"] if flow else [-1100,-400,300,1000]):
        # Black data panel mounted on the control cabinet, with stamped bay ID.
        box('TrimJoint',(-590.67,y+110,111.8),(.55,23,5.8))
        plaque('P - 0'+str(j+1),-590.20,y+110,111.8,4.8,'TrimPaper')
        box('TrimJoint',(-599.73,y,190),(.78,46,10))
        plaque('SF    /    CP - 0'+str(j+1),-599.17,y,190,6.5,'TrimPaper')
        for side in [-1,1]:
            for z in [187,193]:
                tube('TrimNickel',(-599.7,y+side*21,z),(-598.85,y+side*21,z),.61,6)
        # Control pedestal cord with strain reliefs and a flexible return.
        hose([(-604,y+97,114),(-604,y+94,114),(-605,y+90,112),(-606,y+87,107),(-608,y+86,100),(-611,y+85,90),(-615,y+82,80),(-617,y+78,74),(-618,y+73,71),(-620,y+67,70),(-620,y+48,70)],'TrimJoint',1.32)
        tube('TrimNickel',(-604,y+99,114),(-604,y+92,114),2.25,6)
        tube('TrimNickel',(-620,y+52,70),(-620,y+47,70),2.25,6)
        for side in [-1,1]:
            box('TrimJoint',(-585,y+side*38,25),(1.9,11,34),.62)
            box('TrimEnamel',(-583.8,y+side*38,25),(1.5,9.8,32.8),.6)
            for z in [12,38]:tube('TrimNickel',(-583.3,y+side*38,z),(-582.25,y+side*38,z),1.35,6)
        for i in range(4):
            z=29+i*2.8
            box('TrimJoint',(-582.8,y-38,z),(.65,6.4,.89))
        for side in [-1,1]:
            tube('TrimNickel',(-584,y+side*38,1.9),(-584,y+side*38,6.9),2.2,6)
        for dx in [-23,23]:
            tube('TrimJoint',(-591,y+dx,82.45),(-588,y+dx,82.45),1.29,8)
        for n in range(5):
            a=2*pi*n/5
            tube('TrimJoint',(-660+12*cos(a),y+66.1,182+12*sin(a)),(-660+12*cos(a),y+68.5,182+12*sin(a)),1.62,6)
    # Each stack is split at its physical carton edges. Stagger the small adhesive labels.
    for bay,y in enumerate([] if stores else [-1300,-800,-300,200,700]):
        for l,z in enumerate([12.5,168.5,318.5]):
            tall=40 if l==2 else 80
            for side in [-1,1]:
                cy=y+side*68
                for k in [-1,1]:
                    ym=cy+k*28
                    box('TrimStrap',(-986.6,ym,z+tall/2),(.54,1.42,tall))
                    box('TrimStrap',(-1040,ym,z+tall+.38),(107,1.42,.5))
                ix=cy+side*(39 if (bay+l)%2 else -39)
                box('TrimPaper',(-986.57,ix,z+tall-19),(.63,19,12))
                box('TrimJoint',(-986.15,ix,z+tall-16.5),(.3,15,1.3))
                for i in range(9):
                    box('TrimJoint',(-986.14,ix-6.1+i*1.46,z+tall-21),(.32,.46 if i%3 else .86,4.5))
        for x in [-982,-1098]:
            for line in [-135,135]:
                for z in range(16,446,14):box('TrimJoint',(x+1.44,y+line,z),(1.6,1.7,3.3))
    # Closed ventilation housings, conduits and pipe collars on the end wall.
    for x in [-930,-632,874]:
        box('TrimJoint',(x,-1976,345),(162,16,153))
        for s in [-1,1]:
            box('TrimNickel',(x+80*s,-1965,345),(7,14,156))
            box('TrimNickel',(x,-1965,345+s*74),(158,14,6))
        for z in range(279,416,9):
            box('TrimNickel',(x,-1966,z),(150,13,4))
            box('TrimJoint',(x,-1964,z-3),(150,10,2))
        box('TrimNickel',(x,-1959,345),(3,6,147))
    for i in range(3):
        z=86+i*17
        tube('TrimNickel',(-1140,-1954,z),(-121,-1954,z),4)
        tube('TrimNickel',(-121+i*15,-1954,z),(-121+i*15,-1954,570),4)
        tube('TrimNickel',(-121,-1954,z),(-120+i*15,-1954,z),4)
        for x in range(-1090,-151,115):
            tube('TrimJoint',(x,-1954,z),(x+5,-1954,z),5)
    for x in [-1010,-540,-190,610,955]:
        box('TrimJoint',(x,-1957,100),(8,6,72))
        box('TrimNickel',(x,-1960,66),(8,36,4))
    for y in range(-1800,1810,600):
        for x in [-1150,1150]:
            box('TrimJoint',(x,y,32),(34,44,60))
            box('TrimOchre',(x,y,45),(36,45,10))
    if not stores:emit('SM_Gallery',[])
if __name__=='__main__':gallery()

