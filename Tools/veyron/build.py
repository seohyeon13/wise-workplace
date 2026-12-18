"""Rebuild indexed UE geometry, inspection archive and static reflection probes."""
import json, struct, argparse
from .geometry import *
from .shell import front,sidewalls
from .canopy import canopy,buttress
from .fascia import wing,rear,radiator
from .running_gear import running_gear
from .interior import cabin


def generate():
    parts.clear()
    for k in SIDE:
        sidewalls(k)
        front(k)
        canopy(k)
        buttress(k)
        rear(k)
    wing()
    radiator()
    cabin()
    running_gear()
    # A single projected contact patch moves with the wheelbase. Its material
    # feathers the complete undertray and the four individual contact points.
    with part('Contact falloff','Shadow'):
        s,y=grid(line(1,-53.,LENGTH+53.),line(1,-147.,147.))
        skin('Occlusion',V(s,y,.54),Z,uv=xy(s-LENGTH*.5,y))


def inscriptions():
    from PIL import Image,ImageDraw,ImageFont
    sheet=Image.new('RGB',(1024,256),'black')
    draw=ImageDraw.Draw(sheet)
    def engrave(label,y,size,spacing):
        font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
        width=sum(font.getlength(c) for c in label)+spacing*(len(label)-1)
        x=(1024-width)*.5
        for c in label:
            draw.text((x,y),c,'white',font=font,anchor='lm')
            x+=font.getlength(c)+spacing
    engrave('BUGATTI',90,131,11)
    engrave('MICHELIN    PILOT SPORT    PAX',211,47,9)
    sheet.save(ART/'T_CoupeLettering.png')


def visibility(p,n,tri,mat,rays):
    if rays<=0:return np.ones(len(p),'f')
    from embreex import rtcore_scene,mesh_construction
    world=rtcore_scene.EmbreeScene()
    opaque=(mat[tri[:,0]]!=5)&(mat[tri[:,0]]!=6)&(mat[tri[:,0]]!=18)
    mesh_construction.TriangleMesh(world,p,tri[opaque])
    blocked=np.zeros(len(p),'f')
    total=np.zeros(len(p),'f')
    q=p+n*.134
    for i in range(rays):
        z=(i+.5)*2/rays-1.
        a=i*2.399963
        d=np.array([cos(a)*sqrt(1-z*z),sin(a)*sqrt(1-z*z),z],'f')
        weight=clip(n@d,0.,1.)*(.78+.59*max(z,0))
        use=np.where(weight>0)[0]
        if not len(use):continue
        r=world.run(q[use],np.broadcast_to(d,(len(use),3)).copy(),output=1)
        hit=np.where(r['primID']>=0,r['tfar'],10000.)
        if z<0:hit=np.minimum(hit,-q[use,2]/z+2.1)
        blocked[use]+=weight[use]*np.exp(-hit.clip(0.,360.)/29.)
        total[use]+=weight[use]
    ao=(1.-blocked/np.maximum(.01,total)).clip(.055,1.)
    return np.where((mat==5)|(mat==6),.965,np.where((mat==18),1.,ao))


def panorama(tag,sz=2048):
    # Linear reflection input sampled entirely from the project's own cooked map.
    import cv2
    from PIL import Image
    source=ROOT/'Saved/FieldReview/Tests/DriveSurvey'
    height=sz//2
    width=sz
    pixels=np.zeros((height,width,3),np.uint8)
    directions=[X,-X,Y,-Y,Z,-Z]
    theta=2*pi*((np.arange(width)+.5)/width-.5)
    phi=pi*(.5-(np.arange(height)+.5)/height)
    vector=V(cos(theta)*cos(phi[:,None]),sin(theta)*cos(phi[:,None]),sin(phi[:,None]))
    ids=(abs(vector).argmax(2))*2+(np.take_along_axis(vector,abs(vector).argmax(2)[...,None],axis=-1)<0).squeeze()
    for i,direction in enumerate(directions):
        right=Y if i>=4 else np.cross(Z,direction)
        up=np.cross(direction,right)
        src=cv2.imread(str(source/(tag+str(i)+'.png')))
        assert src is not None,tag
        n=src.shape[0]
        pts=vector[ids==i]
        u=(.5+.5*(pts@right)/(pts@direction))*n-.5
        v=(.5-.5*(pts@up)/(pts@direction))*n-.5
        maps=xy(u,v).astype('f')
        # Sample in stripes to keep OpenCV's short raster dimensions in range.
        stripes=[cv2.remap(src,q[None],None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
                 for q in np.array_split(maps,len(maps)//22000+1)]
        pixels[ids==i]=np.vstack(stripes)[:,::-1]
    Image.fromarray(pixels).save(ART/('T_Coupe'+tag+'.png'))


def assemble(rays):
    p,n,uv,gain,ids,tri=pack()
    # Deduplicate orientation-singular cap points before passing them to the GPU.
    n[np.linalg.norm(n,axis=-1)<.3]=Z
    styles=list(FINISH)
    attr=np.array([(*[int(v[0][i:i+2],16)/255 for i in (0,2,4)],*v[1:]) for v in FINISH.values()],'f')
    meta=attr[ids]
    shade=visibility(p,n,tri,meta[:,5],rays)*gain
    qa=dict(p=p,n=n,uv=uv,ao=shade,style=ids,tri=tri,style_names=styles,settings=attr,
          label=[s.label for s in parts],group=[s.group for s in parts],
          start=np.cumsum([0]+[len(s.p) for s in parts]),first=np.cumsum([0]+[len(s.tri) for s in parts]))
    np.savez(QA/'Coach.npz',**qa)
    # The car paint shader amplifies small dielectric reflections in the black lacquer.
    # Pre-expose the machined metals separately so they retain their sky/ground
    # contrast, especially the twelve curved spokes and the horseshoe surround.
    # Keep the original physical swatches in the DCC cache, which uses scene lighting.
    for finish,exposure in (('Mirror',.716),('Polished',.552),('Machined',.51),('Brushed alloy',.59)):
        take=ids==styles.index(finish)
        meta[take,:3]*=exposure
    all_groups=list(dict.fromkeys(e.group for e in parts))
    gidx=np.repeat([all_groups.index(e.group) for e in parts],np.diff(qa['start']))
    # One opaque draw per independently moving part. Glazing is kept in a separate pass.
    archive=[]
    family=np.where(meta[:,5]==5,1,np.where(meta[:,5]==6,2,np.where(meta[:,5]==18,3,0)))
    # UE local space has +X in the driving direction and +Y at the right-hand door.
    xyz=p.copy();xyz[:,0]=LENGTH*.5-p[:,0]
    normals=n.copy();normals[:,0]*=-1.
    for i,key in enumerate(all_groups):
        for mat in range(4):
            visible=(gidx==i)&(family==mat)
            select=tri[visible[tri[:,0]]]
            if not len(select):continue
            keep,indices=np.unique(select.reshape(-1),return_inverse=True)
            props=meta[keep]
            # RG and B/metalness, surface roughness and family id, plus visibility in vertex red.
            comp=np.column_stack((xyz[keep],normals[keep],uv[keep],props,shade[keep])).astype('<f')
            # Swapping handedness in X already flips the winding required by UE.
            archive.append((key,mat,comp,indices.astype('<u4')))
    file=DATA/'Veyron.sfcar'
    with file.open('wb') as out:
        out.write(struct.pack('<4sI',b'SFC2',len(archive)))
        for name,mat,vertices,indices in archive:
            assert vertices.shape[1]==15 and np.isfinite(vertices).all()
            out.write(struct.pack('<16sIII',name.encode('ascii'),mat,len(vertices),len(indices)))
            out.write(vertices.tobytes())
            out.write(indices.tobytes())
    print(len(tri),'triangles',len(archive),'sections',file.stat().st_size,'bytes',flush=True)
    print('bounds (cm)',p.min(0),p.max(0),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rays',default=48,type=int)
    parser.add_argument('--probes',action='store_true')
    opts=parser.parse_args()
    for d in (QA,ART):d.mkdir(parents=True,exist_ok=True)
    if opts.probes:
        for name in ('Main','Awning','Port'):panorama(name)
    inscriptions()
    generate()
    assemble(opts.rays)

if __name__=='__main__':main()
