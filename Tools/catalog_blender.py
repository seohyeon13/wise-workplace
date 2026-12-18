"""Blender 5.3 / PressLayout.blend. Rebuild reusable S01 meshes from measured local parts."""
import sys, bpy, bmesh, json, math
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import detail_press as d
d.out=root/'SourceArt/Press/Catalog'
d.out.mkdir(exist_ok=True)
scene=json.loads((root/'SourceArt/Press/scene.json').read_text())
parts=json.loads((root/'SourceArt/Press/Detail/parts.json').read_text('utf8'))
catalog={}
J,N,S,B,Y,G,R,I,T,F,O=['Trim'+t for t in ('Joint','Nickel','Steel','Blue','Ochre','Enamel','Pipe','Paper','Strap','Frame','Orange')]
box,tube,bolt=d.box,d.tube,d.bolt
def rod(m,pts,r,n=10):
    for a,b in zip(pts,pts[1:]):tube(m,a,b,r,n)
def front(m,x,y,z,r,l,n=20):tube(m,(x,y,z),(x,y+l,z),r,n)
def cyl(m,x,y,z,r,l,n=20):tube(m,(x,y,z),(x,y,z+l),r,n)
def axle(m,x,y,z,r,l,n=20):tube(m,(x,y,z),(x+l,y,z),r,n)
def label(x,y,z,w,h):
    box(I,(x,y,z),(w,.15,h))
    for i in range(6):
        box(J,(x+w*(.04*i-.36),y+.1,z),(w*(.013 if i%2 else .026),.09,h*.68))
    for i in [-1,0,1]:box(F,(x+.13*w,y+.1,z+i*h*.22),(w*(.41 if i else .5),.08,h*.085))
def ring(m,x,y,z,r,thick,n=24):
    rod(m,[(x+r*cos(2*pi*i/n),y,z+r*sin(2*pi*i/n)) for i in range(n+1)],thick,8)
def gauge(x,y,z,r):
    front(J,x,y,z,r,.8,40)
    front(N,x,y+.7,z,r*.91,.45,40)
    front(I,x,y+1.1,z,r*.79,.25,40)
    for i in range(21):
        a=(i-10)*.224
        tube(R if i>16 else J,(x+r*.69*sin(a),y+1.42,z+r*.69*cos(a)),(x+r*(.52 if i%5==0 else .59)*sin(a),y+1.42,z+r*(.52 if i%5==0 else .59)*cos(a)),.012*r,6)
    tube(R,(x+.12*r,y+1.55,z-.1*r),(x-.46*r,y+1.55,z+.41*r),.034*r,8)
    front(J,x,y+1.36,z,.095*r,.36)
def press():
    # Broad steel head, enclosed drive, stroke indicator, slide shoes and upright profiles.
    box(G,(0,-12,216),(107,108,66),3.2)
    box(G,(0,43,217),(105,4.8,64),1.6)
    box(F,(0,45.6,219),(39,1.2,38),1.5)
    box(G,(0,46.2,219),(38,1.3,37),1.25)
    gauge(0,46.9,219,15.8)
    for s in [-1,1]:
        box(G,(s*55,-21,204),(14,93,83),3.6)
        box(F,(s*62,-21,206),(1.65,83,73),.7)
        box(G,(s*63,-21,206),(1.8,81.6,71.6),.8)
        for j in range(9):
            box(J,(s*64,-38,192+3*j),(.5,32,1.35))
            box(G,(s*64.4,-38,192.9+3*j),(.88,32,1.03))
        for yy in [-58,16]:
            for zz in [175,205,235]:axle(N,64*s,yy,zz,1,1.15*s,6)
        for z in [192,239]:bolt(46*s,45.36,z,.95)
        box(G,(s*37,16,166),(19,55,38),2.2)
        box(S,(s*28,39,151),(5.3,12,52),.6)
        for z in range(131,177,11):bolt(28*s,45,z,.89)
        box(Y,(s*40,44.8,133),(5.4,7.3,71),.84)
        box(T,(s*40,48.6,133),(4.4,1.4,68),.35)
        box(S,(s*40,49.38,133),(.89,.35,64))
        for z in (103,162):bolt(s*40,49.5,z,.53)
        for z in [101,165]:box(J,(s*40,39,z),(6.5,13,4.3))
        rod(T,[(40*s,44,168),(40*s,44,174),(43*s,42,180),(46*s,32,183)],.69)
    # The bay plate on SM_Gallery is mounted flush with the lower lip.
    box(F,(0,46,191),(45,1.6,8),.42)
    label(0,46.94,191,37,6.1)
    label(-35,45.65,225,21,11)
    box(J,(32,45.85,220),(20,1,29),.5)
    for i in range(8):box(G,(32,46.6,209+3.1*i),(19,1.62,1.93),.38)
    box(Y,(0,36,122),(43,14,8),.9)
    for x in (-17,-11,11,17):bolt(x,43,122,.86)
    for z in [111,114,117]:box(S,(0,25,z),(34,31,2.7),.32)
    for x in [-15,15]:cyl(N,x,17,91,1.7,19)
    for x in (-24,0,24):
        box(J,(x,24,90.35),(1.42,46,.52))
        box(J,(x,48.24,87),(2.3,.6,5))
    box(F,(-66,31,112),(22,26,59),1.8)
    box(N,(-66,45,112),(21,3,57),1)
    box(J,(-66,47,127),(17,1.4,16),.56)
    box(B,(-66,47.8,127),(14,.55,12))
    for i in range(4):box(I,(-67,48.14,124+i*2.2),(8+i,.14,.57))
    for i in range(3):
        for j in range(3):
            x=-72+i*6;z=100+j*6
            front(J,x,46,z,2.25,1.9);front([I,G,R][i],x,47.9,z,1.61,1.13)
    front(Y,-66,46.3,90,4.3,1.35);front(R,-66,47.65,90,2.75,3.6)
    rod(J,[(-66,28,86),(-66,28,71),(-61,27,66),(-42,27,66)],1.38)
    for x in [-34,34]:
        box(S,(x,48,76),(7,17,8),.75)
        box(N,(x,57,73),(20,12,6),1.24)
        cyl(J,x,58,76,4,1)
        cyl(T,x,58,77,3.35,2.5)
    for x in [-116,-105]:bolt(x,49,144,.65)
    # Name strip, vented service door, footing joint.
    box(J,(0,51,39),(52,2,49),1.25)
    box(G,(0,52.4,39),(50,2,47),1.15)
    for i in range(6):box(F,(0,53.7,24+3*i),(30,.8,1.1))
    for s in [-1,1]:
        for z in [21,56]:bolt(s*21,53.65,z,.76)
    label(0,53.65,53,22,7)
def caster(x,y,z,r,width):
    axle(T,x-width/2,y,z,r,width,20)
    for s in (-1,1):
        axle(N,x+s*width*.5,y,z,.67*r,s*.61)
        box(S,(x+s*(width*.5+.8),y+1,z+r*.46),(1,5,r*1.7))
        axle(J,x+s*(width*.5+1.34),y,z,1.38,s*.88,6)
    cyl(S,x,y+1.5,2*r+.4,r*.8,1.45)
def jack():
    for s in [-1,1]:
        x=s*25
        box(O,(x,18,10),(17,116,4),1.6)
        for u in [-1,1]:box(O,(x+u*7.7,14,7),(1.5,106,6),.63)
        for y in [57,66]:
            axle(T,x-5.8,y,4,4,11.6)
            axle(N,x-8.6,y,4,1.57,17.2,12)
        box(O,(x,-36,21),(16,11,27),1.9)
        tube(O,(x,-29,11),(x,-36,31),6.45,8)
        rod(O,[(x,-35,32),(16*s,-40,39),(0,-40,39)],5.33,8)
        axle(T,s*3,-56,9.4,9.4,s*6.3,28)
        axle(S,s*9.3,-56,9.4,6.3,s*.9)
        axle(N,s*10.2,-56,9.4,2.33,s*1.27,6)
        tube(J,(0,-58,22),(23*s,-36,12),2.87)
    box(O,(0,-36,22),(51,9,22),1.84)
    label(0,-30.95,24,19,10)
    cyl(J,0,-56,13,8,16);cyl(N,0,-56,29,4.35,9)
    box(J,(0,-49,38),(13,19,5),1.45)
    for i in range(9):cyl(S,0,-62,23+i*1.33,3.5,.75)
    rod(T,[(0,-61,32),(0,-71,93)],3.2,16)
    rod(T,[(0,-71,93),(-12,-73,97),(-15,-74,101),(-15,-75,113),(-12,-75,117),(12,-75,117),(15,-75,113),(15,-74,101),(12,-73,97),(0,-71,93)],2,14)
    rod(S,[(1,-71,94),(1,-72,106),(7,-73,111)],1.15)
def extinguisher():
    box(R,(0,-11,65),(5.5,1.8,130),.65)
    box(R,(0,-10.9,120),(50,1.96,20),.67)
    fixed=set(d.bm.verts)
    cyl(R,0,5,0,10,3)
    cyl(R,0,5,3,7.95,31,36)
    for z,r in [(3,7.4),(4,8),(17,8.21),(33,8),(34,7.8),(35,7.5),(36,7),(37,6.15),(38,4.6),(39,2.7)]:
        cyl(R,0,5,z,r,1.2,36)
    cyl(I,0,5,18,8.04,11,40)
    for i in range(6):box(J,(0,13.07,20+1.35*i),(5.9,.1,.36))
    front(R,0,12.97,23.5,2.59,.29)
    cyl(N,0,5,40,2,4);gauge(0,6.82,42,1.9)
    rod(T,[(0,5,42),(-5,5,42),(-9,5,40),(-11,5,37),(-12,5,30),(-11,5,14)],1.16)
    cyl(I,-11,5,7.5,1.63,6.5)
    for h in (-1,1):rod(R,[(0,5,44),(6,5,44+2*h),(10,5,44+3*h)],1.08)
    ring(N,-2,6.15,43,1.65,.16,14)
    unit=[v for v in d.bm.verts if v not in fixed]
    bmesh.ops.translate(d.bm,vec=d.xyz(11,0,2),verts=unit)
    geo=set(unit)
    for v in unit:geo.update(v.link_faces);geo.update(v.link_edges)
    dup=bmesh.ops.duplicate(d.bm,geom=list(geo))['geom']
    bmesh.ops.translate(d.bm,vec=d.xyz(-22,0,0),verts=[v for v in dup if isinstance(v,bmesh.types.BMVert)])

def rack(group):
    for n,(lo,hi),_ in parts[group]:
        if 'die_steel' not in n:continue
        x=(lo[0]+hi[0])*.5;z=lo[2];h=hi[2]-z;zc=z+h*.54
        box(F,(x,0,zc),(32,35,h-7),.62)
        for dz in [z+2,z+h-2]:
            box(S,(x,0,dz),(36,40,4),.48)
        box(N,(x,18.1,zc),(31,1.9,h-8),.48)
        front(F,x,19,zc,h*.205,.45,24);front(S,x,19.5,zc,h*.163,.6,24)
        front(J,x,20.08,zc,h*.078,.15)
        for s in (-1,1):
            for t in (-1,1):
                cyl(N,x+14*s,t*15,z+3.8,1.58,h-7.6)
                cyl(J,x+14*s,t*15,z+h-.08,1.16,.11,8)
                front(J,x+11*s,19,zc+t*(h-11)*.37,1.04,.41,10)
        box(Y,(x-7,20.12,z+2),(10,.45,3.2))
        for i in range(4):box(J,(x-10+i*1.6,20.39,z+2),(.53,.18,1.88))
    for x in [-74,74]:
        box(B,(x,33,75),(7,2,150))
        for z in range(7,149,8):front(J,x,34,z,1,.26,8)
        for z in (10,60,110):bolt(x,34,z,1.57)
    for z in (9,59,109):
        box(B,(0,32,z),(145,2.85,5.5))
        label(-56,33.61,z,15,4)
        for x in (-34,34):box(Y,(x,34,z),(4,1.4,4))
def bench(precision=False):
    box(F,(0,-33.3,136.4),(178,2,88))
    for x in range(-84,87,5):
        for z in range(96,180,5):
            box(T,(x,-32.17,z),(1.25,.36,1.8))
    box(N,(0,-26,178),(180,20,3),.5)
    for s in (-1,1):
        x=s*62
        box(S,(x,-2,65),(44,56,41),1.2)
        for z in [52.5,65,77.5]:
            box(B,(x,26.3,z),(41,2,11.8),.5)
            box(N,(x,27.8,z+4),(40,3,2),.35)
            box(J,(x,28.4,z+2),(37,.9,1.8))
        for y in [-31,30]:box(J,(84*s,y,2),(10,10,4))
    for i in range(6):
        x=-75+i*16
        box([B,O,F][i%3],(x,-23,152),(15,19,11),.75)
        box(J,(x,-23,157.58),(12.8,16.4,.12))
        label(x,-13.36,152,9,4.2)
        if precision:continue
        cyl(N,x,-27,113,1.18,20)
        cyl([J,O,B][i%3],x,-27,134,2.45,8)
        box(N,(x,-30,131),(6,8,1.56))
    for i in range(0 if precision else 5):
        x=28+i*10
        cyl(N,x,-29,114+i*3,1.24,21)
        ring(N,x,-29,136+i*3,2.6,1.02,14)
        for s in [-1,1]:tube(N,(x,-29,114+i*3),(x+s*2.4,-29,110+i*3),1.3)
    # Cast vice and swivel handle at the front.
    cyl(B,55,26,91,12,5)
    box(B,(55,25,101),(14,24,11),1)
    for y in [14,36]:
        box(B,(55,y,107),(18,8,14),1.12)
        box(N,(55,y,113),(19,8.6,4),.55)
    front(S,55,36,101,4.5,10);front(N,55,46,101,3,5)
    tube(N,(50,49,86),(58,49,109),.92)
    for x,z in [(50,86),(58,109)]:front(S,x,47.5,z,1.45,3)
def container():
    box(B,(0,0,5.1),(79,59,3),.6)
    for s in [-1,1]:
        box(B,(0,s*29,27),(78,2,43))
        box(B,(s*39,0,27),(2,58,43))
        for x in [-39,39]:
            box(B,(x,s*29,25),(4.8,4.8,50))
            box(F,(x,s*29,50),(3,3,.35))
            ring(B,x,s*29,51.4,1.85,.77,12)
        for z in [8,16,25,34,42,48]:
            box(B,(0,s*30,z),(78,2.4,2.64))
            box(B,(s*40,0,z),(2.4,58,2.64))
        for x in [-29,29]:
            box(S,(x,s*31,36),(6,1.8,8))
            front(N,x,s*32,36,1,s)
    for x in [-12,12]:box(S,(x,30,50),(1.8,1.7,11))
    label(0,31.44,34,21,8)
def stock(group):
    z=max(hi[2] for n,(lo,hi),_ in parts[group] if 'steel_sheet' in n)
    for x in [-35,35]:
        box(T,(x,0,z+.13),(2.45,82,.3))
        box(S,(x,16,z+.48),(3,8,.64))
        for t in [-1,1]:
            box(T,(x,t*41,(z+12)*.5),(2.45,.34,z-12))
            box(O,(x,t*40.4,z-.46),(5.3,1.55,1.15))
    for h in range(13,int(z),2):
        for y in [-40.84,40.84]:box(F,(0,y,h),(101,.32,.41))
    label(-3,41.3,15,23,4.66)
    for x in (-11,11):box(S,(x,43.7,28),(1.6,1.6,34))
def hoist():
    # Hoist drum, end cap, brake, cable loops, trolley and lower block.
    for s in (-1,1):
        box(J,(150,71*s,480),(112,19,44),2)
        for x in [109,193]:
            front(S,x,81*s,488,13,4*s);front(J,x,85*s,488,8,4*s)
        axle(F,106,s*76,457,17,88,28)
        for i in range(14):axle(S,108+i*5.7,s*76,457,17.55,1)
        axle(J,195,s*76,457,15,31)
        axle(Y,226,s*76,457,14,4)
        for x in (132,168):tube(T,(x,53*s,449),(150,9*s,321),1.05)
        front(J,150,s*11,311,17,s*4)
        front(S,150,s*15,311,9,s*2)
        front(N,150,s*17,311,4.8,s*2,6)
        for x in (127,173):box(Y,(x,s*75,480),(4,26,54))
    for k in range(5):
        x=218+k*132
        rod(T,[(x+132*i/20,91,494-69*sin(i*pi/20)**.64) for i in range(21)],1.46,8)
        box(J,(x,86,498),(10,41,17))
    for x in range(-935,1020,157):
        for s in [-1,1]:box(Y,(x,s*62,480),(3,6,46))
    for y in (-62.4,62.4):
        for z in (460,501):box(Y,(0,y,z),(2088,4,3.6))
def extras(kind,group):
    if kind=='press':press()
    elif kind=='pallet_jack':jack()
    elif kind=='fire_ext':
        box(R,(0,0,1),(50,30,2),.81)
        extinguisher()
    elif kind=='die_rack':rack(group)
    elif kind=='workbench':bench()
    elif kind=='press_done':container()
    elif kind=='press_raw':stock(group)
    elif kind=='crane_bridge':hoist()
    elif kind=='tool_cabinet':
        for z in [16,28,40,52,64,76,86]:
            box(R,(0,23.7,z),(66,2,9.25),.56)
            box(J,(0,24.8,z+2),(61,.63,2.78))
            box(N,(0,25.7,z+3.1),(61,2.3,1.36),.38)
        for s in [-1,1]:
            box(R,(35*s,0,96),(2.1,48,4))
            for y in [-17,17]:caster(s*28,y,4,4,3.9)
        rod(J,[(35,-17,85),(43,-17,85),(43,17,85),(35,17,85)],1.69)
        front(N,0,24.7,90,1.88,2.4)
        for i in range(6):axle(N,-19,-14+4*i,97,1.45,10+2*i,8)
        box(F,(11,5,97),(22,14,2),.5)
        for i in range(5):cyl(N,4+i*3.44,5,98,1.42,3)
    elif kind=='hand_cart':
        for x in [-46,46]:
            for y in [-27,27]:caster(x,y,7,7,6.2)
        for s in [-1,1]:
            cyl(N,-58,30*s,22,2.18,80)
            box(J,(0,s*35,20),(120,1.6,4.8))
        front(N,-58,-30,101,2.16,60)
        box(N,(-58,0,72),(2.5,59,16))
        for x,y,z in [(29,33,39),(-15,14.7,71)]:label(x,y,z,14,9)
    elif kind=='pallet_rack':
        for s in [-1,1]:
            box(O,(135*s,58,20),(14,6,40))
            box(O,(135*s,53,2),(16,20,4))
            for z in [149,300]:
                for x in [-128,128]:bolt(x,58,z,1.55)
                label(96*s,58.32,z,29,7.6)
            for z in range(43,468,9):
                box(J,(135*s,59.1,z),(2.3,.38,4))
    elif kind=='hydrant':
        box(N,(0,19,155),(75,4,130),1.7)
        box(J,(0,21.2,145),(71,1,105))
        box(S,(0,22,145),(69,1.2,103))
        box(R,(0,23,194),(54,.87,22),.43)
        front(J,-22,21,208,7,1.2);front(R,-22,22,208,5,3.5)
        for i in range(12):
            a=i*pi/6
            front(J,24+6*cos(a),21,208+6*sin(a),.87,1,8)
        rod(N,[(-29,22,151),(-29,26,151),(-29,26,132),(-29,22,132)],1.23)
        label(0,22.85,126,28,25)
    elif kind=='trash_bins':
        for x in [-30,30]:
            box(S,(x,0,84),(53,53,4),1.32)
            box(T,(x,0,86.16),(43,34,.5),.21)
            for s in [-1,1]:box(N,(x+25*s,25,43),(2,2,85))
            box(N,(x,26,4),(51,2.3,4))
    elif kind=='bollard':
        for x in [-9,9]:
            for y in [-9,9]:cyl(N,x,y,2,1.45,1.8,6)
        for z,r in [(104,7),(105,6.7),(106,6.25),(107,5.4),(108,4.2),(109,2.72)]:cyl(Y,0,0,z,r,1.21,24)
        cyl(R,0,0,12,7.16,4,32)
    elif kind=='safety_board':
        for x in [-60,0,60]:
            for h in [116,184]:
                for s in [-1,1]:front(S,x+s*24,4.51,h,1.06,.64)
            for j in range(6):
                z=126+j*6
                for i in range(2):box(S,(x-4,4.61,z+i*1.56),(27+(j*13+i*7)%17,.1,.4))
                box([B,G,O][j%3],(x+18,4.59,z),(4,.17,3.24))
        for s in [-1,1]:
            box(N,(s*93,4.1,159),(4,3,125))
            box(N,(0,4.1,160+s*61),(190,3,3))
    elif kind=='wall_sign':
        for x in [-22,22]:
            for z in [153,207]:bolt(x,1.15,z,.58)
        for s in [-1,1]:box(B,(24*s,1,180),(1.6,.62,60))
    elif kind=='sign_stand':
        cyl(F,0,0,0,21,3,32)
        for x in [-29,29]:bolt(x,1.2,145,.85)
        for z in [129,161]:box(N,(0,0,z),(73,3,1.6))
    elif kind.startswith('exit_sign'):
        box(I,(0,3,11),(48,9,4),.83)
        for x in [-18,18]:bolt(x,7.5,11,.44)
        front(G,-10,7.5,11,.65,.4)
    elif kind=='shutter':
            for z in range(-472,-25,10):
                box(S,(0,-6,z),(498,2,9.72))
                box(F,(0,-4.89,z-4.8),(498,.67,.62))
            for x in [-248,248]:box(F,(x,-1,-251),(8,13,455))
            box(J,(0,-5,-479),(500,6,10))
            axle(F,-257,-1,-20,10,514,24)
    elif kind=='assy_raw':
        for s in [-1,1]:
            for z in [3,18,21]:box(B,(0,20.5*s,z),(62,2,1.8))
            for x in range(-28,30,7):box(B,(x,20.5*s,10),(1.66,2,16))
        for y in (-11,0,11):
            for x in range(-20,24,10):
                cyl(S,x,y,10,4.5,8);cyl(J,x,y,18,2,.15)
        box(S,(34,0,12),(1,2,24))
    elif kind=='assy_done':
        for n,(lo,hi),_ in parts[group]:
            if 'cardboard' in n:
                x=(lo[0]+hi[0])/2
                label(x-7,hi[1]+.22,hi[2]-12,16,10)
                box(I,(x,hi[1]+.11,hi[2]-4),(4,.21,8))
        box(S,(0,57,11.8),(2,2,24))
    elif kind=='crane_runway':
        for x in [-1098,1098]:
            for y in range(-1850,1900,220):
                box(F,(x,y,486),(27,10,4))
                for s in [-1,1]:cyl(N,x+s*10,y,487,1.78,3,6)

def calculate(objects):
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    points=[]
    for o in objects:
        e=o.evaluated_get(dg)
        for v in e.data.vertices:
            p=e.matrix_world@v.co
            points.append((p.x*100,-p.y*100,p.z*100))
    return [[round(f(seq),3) for seq in zip(*points)] for f in (min,max)]
if __name__=='__main__':
    d.bm=bmesh.new();d.slots=[]
    extras('shutter',None)
    d.emit('SM_LoadingShutter',[])
    seen=set()
    for row in scene['actors']:
        asset=row['asset']
        if asset in seen or not asset.startswith('SM_'):continue
        seen.add(asset)
        kind=asset.rsplit('_',1)[0][3:]
        group=row['key']+'_'+asset
        name='SM_Photo_'+asset[3:]
        d.bm=bmesh.new();d.slots=[]
        objects=d.press_base(group) if kind=='press' else d.clone_local(group)
        remove={'press':('flywheel__',),'press_done':('body__wire_mesh','body__steel_dark'),
                'die_rack':('slot_',),'fire_ext':('body__black','body__red'),
                'pallet_jack':('body__',),'hand_cart':('body__black','body__steel_dark'),
                'tool_cabinet':('body__drawer_line',)}
        objects=[o for o in objects if not o.name.startswith(remove.get(kind,()))]
        for obj in objects:
            if kind=='hydrant' and 'hydrant_text' in obj.name:obj.location.y-=.054
        extras(kind,group)
        if not d.slots:raise ValueError(kind)
        model=d.emit(name,objects)
        catalog[asset]={'name':name,'bounds':calculate(objects+[model]),'new_slots':d.slots}
    (d.out/'models.json').write_text(json.dumps(catalog,indent=2),'utf8')
    print('CATALOG BUILT',len(catalog))
