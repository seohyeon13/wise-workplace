"""Partition the existing campus meshes into fixed and opening sections.
This preserves the normal walking level, collision, baked occlusion and signage.
Only the driver's view opens the gate and lowers the curb across the driveway.
"""
from .geometry import *
import json,struct
from .district import row,junction,yard,parking,shadow_apron,IN_X,OUT_X

def approach():
    """Continue the campus markings to the existing public road and cross street."""
    vertices=[]
    colours=[]
    yellow=(.797,.463,.038,.96,.02,.56)
    white=(.803,.829,.801,.95,.013,.609)
    steel=(.21,.268,.307,.87,.38,.41)
    dark=(.044,.065,.084,.79,.18,.45)
    concrete=(.303,.308,.304,.89,.013,.785)
    def face(colour,pts):
        vertices.append(pts)
        colours.append(colour)
    def band(colour,x0,x1,y0,y1,z=-3.88):
        face(colour,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)])
    def box(colour,x,y,z,w,d,h):
        x0,x1=x-w/2,x+w/2
        y0,y1=y-d/2,y+d/2
        ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        band(colour,x0,x1,y0,y1,z+h)
        for u,v in zip(ring,ring[1:]+ring[:1]):
            face(colour,[(*u,z),(*v,z),(*v,z+h),(*u,z+h)])
        face(colour,[(x0,y1,z),(x1,y1,z),(x1,y0,z),(x0,y0,z)])
    # The 4.3 m gate lane meets an existing two-way cross street at 84.2 m.
    for sign in (-1,1):
        for start,end in [(7335.,8340.),(9860.,18180.)]:
            band(yellow,sign*7.-4.7,sign*7.+4.7,start,end)
            band(white,sign*390.-4.5,sign*390.+4.5,start-131. if start<8000 else start,end)
            n=int(np.ceil((end-start)/235.))
            pitch=(end-start)/n
            for j in range(n):
                y=start+(j+.5)*pitch
                box(concrete,sign*557.,y,-6.,27.,pitch-.9,19.)
                box(steel,sign*523.,y,0.,11.,11.,86.)
                box(steel,sign*509.,y,47.,13.,pitch,26.)
                box(dark,sign*508.,y,54.,15.,pitch,6.)
                box(white if j%3 else yellow,sign*517.,y,78.,17.,14.,11.)
        for y in (8120.,10480.,13480.,16480.):
            x=sign*631.
            box(concrete,x,y,-5.,58.,60.,82.)
            box(steel,x,y,58.,21.,20.,472.)
            box(yellow,x,y,137.,22.,21.,11.)
            box(dark,x,y,152.,22.,21.,24.)
            box(steel,sign*530.,y,521.,221.,15.,14.)
            box(dark,sign*435.,y,506.,102.,47.,22.)
            box(white,sign*435.,y,504.,94.,40.,4.)
        for j in range(56):
            x=1066.+j*320.
            for y in (8500.,9742.):
                if y>9300 and (abs(sign*x-IN_X)<1190 or abs(sign*x-OUT_X)<1020):continue
                band(white,sign*x-160.,sign*x+160.,y,y+11.)
                box(steel,sign*x,y+(-48 if y<9000 else 56),-5.,13.,13.,96.)
                box(steel,sign*x,y+(-48 if y<9000 else 56),38.,320.,13.,32.)
                box(yellow,sign*x,y+(-48 if y<9000 else 56),81.,14.,14.,11.)
    band(white,-377.,-26.,8168.,8191.)
    band(white,26.,377.,10015.,10038.)
    for i in range(-6,7):
        band(white,i*56.-16.,i*56.+16.,8275.,8420.)
        band(white,i*56.-16.,i*56.+16.,9836.,9941.)
    directions=junction(box,band,face)
    v=np.asarray(vertices,dtype=np.float32)
    normals=unit(np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0]))
    p=v.reshape(-1,3)
    uv=xy((p[:,0]+p[:,1])*.0081,(p[:,1]+p[:,2])*.0081)
    stream=np.column_stack((p,np.repeat(normals,4,axis=0),uv,
              np.repeat(colours,4,axis=0),np.ones(len(p)))).astype('<f')
    shadow_apron(stream)
    # The baked markings replace the old raised paint. Keep the road mesh
    # and the sections at the far ends of the road outside the street map.
    quads=stream.reshape(-1,4,15)
    p=quads[:,:,:3]
    x,y,z=p.mean(1).T
    paint=(np.ptp(p[:,:,2],axis=1)<.002)&(z>-4.7)&(z<-3.4)
    inside=(x>-11921.)&(x<3401.)&(y>7255.)&(y<16572.)
    return [row('Road',0,quads[~(paint&inside)]),directions]

def generate():
    site=json.loads((ROOT/'SourceArt/Press/Campus/site.json').read_text('utf8'))
    cache=ROOT/'Saved/FlowData/Campus'
    rows=[]
    for key in ('G1Entrance','FrontGates','Curbs','RoadPaint'):
        entry=site['objects'][key]
        a=dict(np.load(cache/(entry['mesh']+'.npz')))
        points=a['p']+np.array(entry['at'],'f')
        p=points[a['q']]
        x,y,z=np.moveaxis(p,-1,0)
        if key=='G1Entrance':
            # Only the six reflective bands, the arm itself and its lower rubber strip.
            moving=(abs(y-5739.)<3.44).all(1)&(abs(z-109.+.12278*(x+366.))<9.4).all(1)
            moving&=(x.mean(1)>-400)&(x.mean(1)<1.)&(abs(a['a'][a['q'][:,0],0]-.292)>.01)
            assert moving.sum()==48,moving.sum()
            fixed,part='Security','Barrier'
            pivot=[-366.,5739.,109.]
        elif key=='FrontGates':
            moving=(x.mean(1)>-387.)&(x.mean(1)<-17.)
            # Move one grille between the two gateposts. Keep the posts on their footings.
            moving|=(x.min(1)<-350.)&(x.max(1)>-40.)&(x.min(1)>-415.)&(x.max(1)<12.)
            fixed,part='Fence','Gate'
            pivot=[-203.,7240.,0.]
            assert moving.sum()>105
        else:
            fixed,part=key,None
            moving=np.zeros(len(x),dtype=bool)
            if key=='RoadPaint':
                # Repaint the centre lines with legal breaks at both turns.
                keep=~((y.mean(1)>9090.)&(y.mean(1)<9146.)&(np.ptp(x,axis=1)>20000.))
                keep&=~((y.mean(1)>8500.)&(y.mean(1)<9600.)&((abs(x.mean(1))<799.)|
                         (abs(x.mean(1)-IN_X)<901.)|(abs(x.mean(1)-OUT_X)<768.)))
                keep&=~((x.mean(1)>-11921.)&(x.mean(1)<3401.)&(y.mean(1)>7255.)&(y.mean(1)<16572.))
                # Align all four printed arrows to the actual lane direction.
                flip=(abs(abs(x.mean(1))-179.)<12)&(abs(z.mean(1)+4.23)<.02)&(y.mean(1)>4400.)
                assert flip.sum()==12,flip.sum()
                pivot_y=np.where(y.mean(1)<5300.,4640.,6382.5)-99.*np.sign(x.mean(1))
                pivot_x=179.*np.sign(x.mean(1))
                p[flip,:,:2]=2*np.stack((pivot_x[flip],pivot_y[flip]),1)[:,None,:]-p[flip,:,:2]
                points[a['q'][flip].ravel()]=p[flip].reshape(-1,3)
            else:
                # Lower the complete curb blocks between the bay and the road.
                ramp=(x.mean(1)>-1728)&(x.mean(1)<-943)&(abs(y.mean(1)-3858.)<11.)
                p[ramp,:,2]-=9.
                points[a['q'][ramp].ravel()]=p[ramp].reshape(-1,3)
        normals=unit(np.cross(p[:,1]-p[:,0],p[:,3]-p[:,0]))
        high=normals[p.mean(1)[:,2]>715,2]
        if len(high) and np.median(high)<-.9:
            raise ValueError('Unexpected face convention')
        for mobile in (False,True):
            for slot in np.unique(a['keys']):
                take=(a['keys']==slot)&(moving==mobile)
                if key=='RoadPaint':take&=keep
                if not np.any(take):continue
                indices=a['q'][take].reshape(-1)
                attr=a['a'][indices]
                uv=a['uv'][indices]
                if slot!=4:
                    pp=points[indices]
                    uv=xy((pp[:,0]+pp[:,1])*.0081,(pp[:,1]+pp[:,2])*.0081)
                stream=np.column_stack((points[indices]-(pivot if mobile else [0,0,0]),
                       np.repeat(normals[take],4,axis=0),uv,attr,np.ones(len(indices)))).astype('<f')
                tri=(np.arange(take.sum())[:,None]*4+[0,2,1,0,3,2]).flatten().astype('<u4')
                rows.append((part if mobile else fixed,slot,stream,tri))
    rows.extend(approach())
    rows.extend(yard())
    from .street import generate as streets
    rows.extend(streets())
    assert 8+sum(28+v.nbytes+i.nbytes for _,_,v,i in rows)<32000000
    assert len(rows)<=48
    write('Departure.sfgate',rows)
    write('Arrival.sfgate',list(parking()))

def write(filename,rows):
    with (DATA/filename).open('wb') as f:
        f.write(struct.pack('<4sI',b'SFC2',len(rows)))
        for name,slot,vertices,indices in rows:
            assert vertices.shape[1]==15
            print(name,slot,len(indices)//3)
            f.write(struct.pack('<16sIII',name.encode('ascii'),slot,len(vertices),len(indices)))
            f.write(vertices.tobytes())
            f.write(indices.tobytes())

if __name__=='__main__':generate()
