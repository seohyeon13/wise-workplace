"""Make the short public road and the continuous view of Haejin's visitor gate.

The second gate and distant equipment are reduced copies of the shipyard's
own quads, including the same sign atlas. Only the Y1 entry boom can swing.
Dimensions use UE centimetres in the main campus coordinate frame.
"""
import json,struct
import numpy as np
from .geometry import DATA,unit,xy

IN_X,IN_Y=-6800.,12240.
OUT_X=IN_X+3191.
PORT_PIVOT=np.array([2514.,13137.,0.])
STREET=np.array([IN_X,IN_Y,-4.62])
PACKED=np.dtype([('p','<3f'),('n','4i1'),('uv','<2f'),('a','<6f2')])
assert PACKED.itemsize==36


def sections(name,key):
    doc=json.loads((DATA/(name+'.json')).read_text('utf8'))
    item=next(s for s in doc['meshes'] if s['key']==key)
    with (DATA/(name+'.sfmesh')).open('rb') as f:
        f.seek(item['offset'])
        count,=struct.unpack('<i',f.read(4))
        for i in range(count):
            slot,n=struct.unpack('<ii',f.read(8))
            start=f.tell()
            v=np.fromfile(f,dtype=PACKED,count=n).reshape(-1,4)
            yield slot,v,v['p']+np.array(item['at'],'f'),start
        assert f.tell()==item['offset']+item['bytes']


def row(tag,slot,vertices):
    q=np.asarray(vertices,dtype='<f').reshape(-1,4,15)
    tri=(np.arange(len(q))[:,None]*4+[0,2,1,0,3,2]).flatten().astype('<u4')
    return tag,slot,q.reshape(-1,15),tri


def shifted(v,points,turn):
    # Carry colour, roughness, occlusion and UVs exactly as authored. Terrain
    # slots are never forwarded: they sample a district-specific ground map.
    normal=v['n'][:,:,:3].astype('f')/127.
    return np.concatenate((points,normal@turn.T,v['uv'],v['a'],np.ones((*v.shape,1),'f')),axis=2)


def yard():
    rotate=np.diag([-1.,-1.,1.])
    for slot,v,p,_ in sections('Port','Y1 · covered gate'):
        # Arrival marker, reserved bay and shuttle sign live in the destination
        # car park. They aren't repeated in front of the entry checkpoint.
        c=p.mean(1)
        in_view=(c[:,1]<13725)&(c[:,0]>-3361.)&(c[:,0]<8941.)
        boom=(abs(p[:,:,1]-13137)<8.1).all(1)&(abs(p[:,:,2]-96)<9.1).all(1)&(c[:,0]>2100.)
        out=shifted(v,STREET+(p-PORT_PIVOT)@rotate.T,rotate)
        assert slot in [0,1,2,11]
        if np.any(boom):
            assert slot==0 and boom.sum()==54
            mobile=out[boom].copy()
            mobile[:,:,:3]-=STREET+[358.,0.,96.]
            yield row('ShipArm',0,mobile)
        yield row('Y1',211 if slot==11 else slot,out[in_view & ~boom])

    # Distant shipyard silhouettes. Drop handrails, bolts and small fittings.
    # At road level the resulting meshes project to only a few hundred pixels.
    skyline=[]
    def copy(key,origin,base,scale,angle,cut,span):
        c,s=np.cos(np.radians(angle)),np.sin(np.radians(angle))
        rot=np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
        for slot,v,p,_ in sections('Port',key):
            if slot not in (0,1,13,17):continue
            pts=base+((p-origin)*scale)@rot.T
            area=np.linalg.norm(np.cross(pts[:,2]-pts[:,0],pts[:,3]-pts[:,1]),axis=1)*.5
            size=np.ptp(pts,axis=1).max(1)
            keep=(area>cut)&(size>span)&(pts[:,:,2].max(1)>58)
            if slot==17:
                # The distant copy does not need the ship's animated waterline.
                # Retain the contiguous shell and give it navy antifouling paint.
                keep=(area>1.)&(pts[:,:,2].max(1)>-10.)
            if not np.any(keep):continue
            draw=shifted(v[keep],pts[keep],rot)
            if slot==17:
                draw[:,:,8:11]=[.022,.055,.082]
                draw[draw[:,:,2]<34.,8:11]=[.387,.057,.022]
            if slot==13:draw[:,:,8:11]=[.112,.129,.131]
            skyline.append(draw)
    for part in ('gantry','traversing trolley','travelling gear'):
        copy('Dock · '+part,[-12900.,1750.,0.],[-7690.,16150.,-10.],.47,7.,1160,66)
    for part in ('fixed QC 03','QC 03'):
        copy('Pier · '+part,[16836.,-8079.,0.],[-8230.,16920.,-25.],.51,113.,1250,80)
    for part in ('hull','superstructure','hatch no. 1','hatch no. 3','hatch no. 5','cargo gear 1','cargo gear 4'):
        copy('Horizon · '+part,[8202.,-10850.,0.],[-9120.,18730.,-43.],.485,180.,614,73)
    yield row('Harbor',0,np.concatenate(skyline))

def street_signs():
    """Generate a single small plate atlas. The same signs work with the HUD off."""
    from PIL import Image,ImageDraw,ImageFont
    from pathlib import Path
    import os
    normal=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/'malgunbd.ttf'
    image=Image.new('RGB',(1024,1280),'#173c4e')
    pen=ImageDraw.Draw(image)
    panels=[]
    def paint(top,bottom,txt,under,direction,bg,fg='#ffffff',large=88):
        h=bottom-top
        pen.rectangle([0,top,1023,bottom-1],bg)
        pen.rounded_rectangle([11,top+10,1012,bottom-11],14,outline=fg,width=6)
        cx=410 if direction else 512
        mid=top+h*.5
        for label,size,y in ((txt,large,mid-h*.10),(under,39,mid+h*.238)):
            font=ImageFont.truetype(str(normal),size)
            pen.text((cx,y),label,fg,font=font,anchor='mm')
        if direction:
            a=np.array([[-83,23],[11,23],[11,62],[90,0],[11,-62],[11,-23],[-83,-23]])*.92
            a=a@np.array([[0.,-1.],[1.,0.]]) if direction==2 else a*[direction,1.]
            pen.polygon([tuple(v) for v in a+[882,mid]],fill=fg)
        panels.append([(top+2.)/1280.,(bottom-2.)/1280.])
    paint(0,256,'해진조선   Y1','HAEJIN   SHIPBUILDING',1,'#075342')
    paint(256,512,'해진조선   정문','Y1      VISITOR   ENTRANCE',-1,'#075342')
    paint(512,768,'방문 차량   입차','VISITOR   CHECK-IN',2,'#0e4679')
    paint(768,1024,'도로 공사 중','ROAD   CLOSED',0,'#ffd348','#262a2e')
    paint(1024,1280,'Y1   방문 주차장','VISITOR   PARKING',0,'#0e466a')
    image.save(DATA/'DepartureInk.png',compress_level=8)
    def place(index,x,y,z,width,angle):
        # World normal points from the sign towards the approaching driver.
        t=np.radians(angle)
        r=np.array([np.sin(t),-np.cos(t),0.])
        n=np.array([np.cos(t),np.sin(t),0.])
        d=np.array([0.,0.,-1.])
        uv=np.array([[.002,panels[index][0]],[.998,panels[index][0]],
                     [.998,panels[index][1]],[.002,panels[index][1]]])
        p=[np.array([x,y,z])+r*s*width*.5+d*b*width*.125 for s,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        return np.column_stack([p,np.tile(n,(4,1)),uv,np.tile([1.,1.,1.,1.,0.,.7,1.],(4,1))])
    return place

def junction(box,band,face):
    paint=street_signs()
    signs=[]
    yellow=(.797,.463,.038,.96,.02,.56)
    white=(.803,.829,.801,.95,.013,.609)
    steel=(.21,.268,.307,.87,.38,.41)
    dark=(.044,.065,.084,.79,.18,.45)
    orange=(.86,.128,.014,.97,.023,.54)
    concrete=(.303,.308,.304,.89,.013,.785)
    light=(.034,.48,.309,.99,.11,.59)
    def pole(index,x,y,z,w,angle,offset=0):
        vertical=angle in [-90,90]
        c,s=round(float(np.cos(np.radians(angle)))),round(float(np.sin(np.radians(angle))))
        # Support and box back have real thickness for someone driving back.
        box(steel,x,y,z-w/8.-4,w+6 if vertical else 10,10 if vertical else w+6,w/4.+8)
        a,b=x+5.6*c,y+5.6*s
        signs.append(paint(index,a,b,z,w,angle))
        xx=x+offset*s
        yy=y-offset*c
        box(concrete,xx,yy,-5.,50.,50.,48.)
        box(steel,xx,yy,25.,15.,15.,z-24.)
        box(dark,xx,yy,87.,16.,16.,63.)
        for zz in (91.,123.):box(yellow,xx,yy,zz,17.,17.,14.)
        if offset:box(steel,(x+xx)*.5,(y+yy)*.5,z-w*.125-18.,abs(x-xx)+19.,abs(y-yy)+19.,17.)
    # Each unused branch terminates at a visible works site at the far
    # end of its pavement. No coordinate limit is used in the controller.
    def works(cx,cy,angle,count):
        a=np.radians(angle)
        c,s=round(float(np.cos(a))),round(float(np.sin(a)))
        for i in range(count):
            delta=(i-(count-1)*.5)*209.
            x,y=cx+delta*s,cy-delta*c
            def block(color,offset,z,w,d,h):
                box(color,x+c*offset,y+s*offset,z,w if s else d,d if s else w,h)
            block(dark,0.,-5.,204.,69.,18.)
            block(orange,0.,11.,196.,49.,76.)
            block(white,24.,26.,176.,4.,39.)
            for dx in (-66.,-23.,20.,63.):
                pts=[(x+29*c+s*(dx+u),y+29*s-c*(dx+u),z)
                     for u,z in ((-16.,65.),(4.,65.),(16.,26.),(-4.,26.))]
                face(orange,pts)
            block(steel,0.,85.,28.,18.,16.)
            block(yellow,0.,99.,19.,17.,26.)
        pole(3,cx,cy,210.,434.,angle)
        for r in range(3):
            for sign in (-1.,1.):
                distance=230.+r*156.
                lateral=sign*(131.+r*81.)
                x,y=cx+c*distance+s*lateral,cy+s*distance-c*lateral
                box(dark,x,y,-5.,48.,48.,7.)
                for k in range(6):
                    box(white if k in (1,4) else orange,x,y,1.+10.*k,32.-4.*k,32.-4.*k,10.2)
    works(-18730.,9115.,0,7)
    works(18730.,9115.,180,7)
    works(0.,16640.,-90,5)
    # Real continuation of the cross-street tarmac. The strip leading to
    # Y1 has a separate inbound and outbound lane like the port itself.
    asphalt=(.074,.083,.086,.86,.005,.917)
    shoulder=(.19,.207,.222,.82,.013,.79)
    xs=np.r_[-13000.,np.arange(-7978.,-2231.,78.),-514.]
    ys=np.r_[9805.,np.arange(11112.,13387.,72.),17351.]
    for x0,x1 in zip(xs,xs[1:]):
        for y0,y1 in zip(ys,ys[1:]):
            band(asphalt,x0,x1,y0,y1,-4.77)
    band(shoulder,-5960.,-4420.,10298.,12503.,-4.58)
    for a,b in ((-18570.,IN_X-752.),(IN_X+752.,OUT_X-752.),(OUT_X+752.,-814.),(826.,18570.)):
        for y in (9098.,9124.):
            band(yellow,a,b,y,y+11.,-4.02)
    # Narrow warning lines and transverse zebra stripes on each apron.
    for lane in (IN_X,OUT_X):
        for j in (-1.,1.):
            x=lane+j*400.
            band(white,x-6.,x+6.,9850.,12684.,-4.02)
            band(yellow,x+j*40.-4.,x+j*40.+4.,9954.,12430.,-4.08)
        for i in range(-5,6):
            x=lane+i*68.
            band(white,x-18.,x+18.,10037.,10182.,-3.95)
        band(white,lane-362.,lane+362.,11422.,11450.,-3.98)
        for side in (-1.,1.):
            x=lane+side*502.
            for j in range(9):
                y=10340.+j*152.
                box(concrete,x,y,-4.85,41.,151.,20.)
                box(white if j%2 else yellow,x,y,14.8,41.,150.,3.)
            for y in (10362.,11260.,11705.):
                box(dark,x,y,13.,21.,21.,78.)
                for h in (29.,64.):box(yellow,x,y,h,22.,22.,16.)
        # Two islands at the entrance stop the driver from cutting round
        # the gatehouse through the pedestrian check-in.
    for x,high in ((-5930.,524.),(-4450.,461.)):
        box(concrete,x,10776.,-4.75,70.,79.,80.)
        box(steel,x,10776.,50.,19.,19.,high-50.)
        box(steel,x,10776.,high,22.,152.,16.)
        box(dark,x,10710.,high-13.,52.,104.,19.)
        box(white,x,10710.,high-16.,47.,95.,4.)
    for x in (-5670.,-5430.,-5190.,-4950.,-4710.):
        box(dark,x,10742.,-4.,19.,19.,89.)
        for z in (24.,61.):box(yellow,x,10742.,z,20.,20.,13.)
    # Lane arrows are flat road paint. Their heads match D at the first
    # junction, then A at the turn into the shipyard.
    def arrow(x,y,yaw,s=1.,bent=False):
        t=np.radians(yaw)
        def stroke(ix):
            points=[(x+s*(u*np.cos(t)-v*np.sin(t)),y+s*(u*np.sin(t)+v*np.cos(t)),-3.44) for u,v in ix]
            if np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]))[2]<0:
                points=points[::-1]
            face(white,points)
        if bent:
            stroke([(-149.,-12.),(15.,-12.),(15.,12.),(-149.,12.)])
            stroke([(-10.,9.),(15.,9.),(15.,74.),(-10.,74.)])
            stroke([(-44.,66.),(49.,66.),(2.,146.),(2.,146.)])
        else:
            stroke([(-144.,-14.),(41.,-14.),(41.,14.),(-144.,14.)])
            stroke([(36.,-57.),(137.,0.),(36.,57.),(36.,57.)])
    arrow(-175.,7778.,90.,1.,True)
    arrow(-1920.,8865.,180.,.93)
    arrow(-4170.,8865.,180.,.93)
    arrow(IN_X,10693.,90.,1.33)
    arrow(OUT_X,10693.,-90.,1.12)
    for x in (-5620.,-6030.):
        face(white,[(x+144.,8888.,-3.43),(x,8888.,-3.43),(x,8861.,-3.43),(x+144.,8861.,-3.43)])
        band(white,x-26.,x,8861.,8968.,-3.44)
        face(white,[(x+40.,8960.,-3.43),(x-13.,9030.,-3.43),(x-66.,8960.,-3.43),(x-66.,8960.,-3.43)])
    pole(0,-226.,8046.,452.,597.,-90,519.)
    pole(1,-3212.,8537.,361.,571.,0,212.)
    pole(1,-5664.,8538.,468.,528.,0,233.)
    pole(2,IN_X-657.,10633.,277.,492.,-90)
    # Through the open checkpoint, continue the markings of the visitor
    # crossing, the freight lanes and the transverse green pedestrian path.
    for x in (IN_X,OUT_X):
        for j in (-1.,1.):
            k=x+j*343.
            band(white,k-6.,k+6.,12645.,12976.,-3.76)
            band(white,k-6.,k+6.,13692.,15776.,-3.76)
        for j in range(8):
            v=13740.+239.*j
            band(yellow,x-4.,x+4.,v,v+135.,-3.74)
        for j in range(-4,5):
            cx=x+68.*j
            band(white,cx-18.,cx+18.,13508.,13654.,-3.4)
    mint=(.031,.209,.149,.85,.01,.75)
    for y in (13500.,13668.):
        band(white,-8390.,-5650.,y,y+9.,-3.84)
    band(mint,-8390.,-5650.,13512.,13665.,-3.89)
    for x in (-6133.,-7458.,-8170.):
        for y in (13244.,13928.):
            box(dark,x,y,-4.7,24.,24.,95.)
            box(yellow,x,y,64.,25.,25.,18.)
    for i in range(13):
        band(yellow,-8610.+238.*i,-8455.+238.*i,13148.,13159.,-3.84)
    for x in (-8350.,-5785.):
        box(concrete,x,13844.,-5.,71.,71.,103.)
        box(steel,x,13844.,60.,18.,18.,491.)
        box(steel,x,13780.,548.,20.,173.,20.)
        box(dark,x,13690.,532.,54.,101.,19.)
        box(white,x,13690.,526.,48.,94.,6.)
    for x,tone in ((-8099.,(.044,.19,.28,.94,.23,.61)),(-5820.,(.29,.095,.033,.86,.22,.62))):
        box(tone,x,15155.,-4.6,255.,1170.,260.)
        for n in (-1.,1.):
            box(steel,x+120.*n,14566.,0.,16.,13.,249.)
            box(dark,x+57.*n,14560.,27.,107.,14.,199.)
            box(tone,x+57.*n,14550.,30.,98.,12.,193.)
            for k in (38.,88.):box(steel,x+k*n,14540.,18.,4.,6.,219.)
    for sx in (-1.,1.):
        for v in (8381.,9836.):
            box(steel,609.*sx,v,0.,12.,14.,89.)
            box(steel,753.*sx,v,36.,332.,14.,29.)
            box(yellow,609.*sx,v,64.,14.,16.,16.)
    # Green entry lights are visible from the public road.
    for x in (IN_X-257.,IN_X+257.):
        box(dark,x,11670.,426.,99.,22.,52.)
        box(light,x,11657.,435.,74.,6.,33.)
    return row('Directions',210,np.asarray(signs))

def parking():
    """Two marked visitor spaces inside the fence, between the truck lane
    and the green walkway. The reserved Y1 car is at (62,10450), yaw -90."""
    signs=street_signs()
    chalk=(.81,.83,.78,.96,.01,.62)
    paint=(.027,.144,.347,.97,.01,.63)
    black=(.017,.028,.03,.81,.04,.71)
    rubber=(.009,.017,.019,.67,.01,.77)
    yellow=(.811,.447,.028,.97,.03,.56)
    nickel=(.24,.252,.267,.84,.47,.43)
    quads=[]
    def quad(colour,p):
        v=np.asarray(p,'f')
        n=unit(np.cross(v[1]-v[0],v[3]-v[0]))
        uv=xy((v[:,0]+v[:,1])*.0081,(v[:,1]+v[:,2])*.0081)
        quads.append(np.column_stack((v,np.tile(n,(4,1)),uv,np.tile([*colour,1.],(4,1)))))
    def strip(colour,x,y,z,w,d):
        quad(colour,[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)])
    def box(colour,x,y,z,w,d,h):
        xy=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]
        strip(colour,x,y,z+h,w,d)
        for a,b in zip(xy,xy[1:]+xy[:1]):
            quad(colour,[(*a,z),(*b,z),(*b,z+h),(*a,z+h)])
    for x in (-134.,258.,650.):
        strip(chalk,x,10450.,1.1,8.,666.)
        strip(yellow,x+10.,10714.,1.11,6.,116.)
    strip(chalk,258.,10121.,1.06,789.,9.)
    for x in (62.,454.):
        strip(chalk,x,10783.,1.,379.,8.)
        strip(paint,x,10421.,.89,159.,158.)
        for a,b,w,h in ((36.,0.,17.,112.),(0.,47.,85.,17.),(0.,-7.,85.,16.),(-35.,16.,16.,59.)):
            strip(chalk,x+a,10421.+b,1.33,w,h)
        for d in (-82.,82.):
            xx=x+d
            strip(rubber,xx,10263.,.56,104.,23.)
            box(black,xx,10263.,.2,92.,19.,11.)
            for j in (-25.,25.):
                box(yellow,xx+j,10263.,.4,21.,20.,11.2)
    yield row('Spaces',0,quads)
    quads.clear()
    for x in (352.,583.):
        box(black,x,10089.,0.,41.,41.,7.)
        box(nickel,x,10089.,4.,9.,9.,166.)
        box(yellow,x,10089.,94.,10.,10.,31.)
        box(black,x,10089.,103.,11.,11.,12.)
    box(nickel,467.5,10089.,146.,407.,11.,108.)
    yield row('ParkSign',0,quads)
    yield row('ParkSign',210,[signs(4,467.5,10095.5,200.,402.,90.)])

def shadow_apron(stream):
    """Feather overhead shade and contact at the base of each gate island.
    Use vertex colour on the road itself, with no alpha layers or shadow maps."""
    take=np.abs(stream[:,2]+4.77)<.001
    x,y=stream[take,:2].T
    def gradient(dist,start,width):
        t=np.clip((dist-start)/width,0.,1.)
        return 1.-t*t*(3.-2.*t)
    dim=1.-.53*gradient(abs(x+5230.),2080.,550.)*gradient(abs(y-IN_Y),342.,481.)
    for post in (-7359.,-6272.,-5783.,-4748.,-4197.,-3075.):
        dim*=1.-.59*gradient(abs(x-post),11.,166.)*gradient(abs(y-IN_Y),441.,169.)
    stream[take,8:11]*=dim[:,None]
