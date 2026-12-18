"""Check each HP-60 plate in the cyclic clip or in unmodified live playback.
The stage checks below measure actual positions, not just command times.
"""
import numpy as np


def check(t,positions,scales,rotation,rev):
    def require(mask,what):
        assert np.any(mask),('Missing observation',what)
        return mask
    def error(a,b):
        return float(np.max(abs(a-b)))
    def near(a,b,tag,limit=.13):
        e=error(a,b)
        assert e<limit,(tag,e)
        return e
    pos=positions
    p=t%8.
    drum=(np.degrees(np.arctan2(rotation[:,0,2],rotation[:,0,0]))+360.)%360.
    trayErrors=[]
    forkErrors=[]
    through=[]
    counts=[]
    lifts=[]
    die=pos('slide06')
    for i in range(3):
        u=(t-40*i)%120.
        tray=pos('tray06_%d'%(i+1))
        def stage(a,b):return require((u>=a)&(u<=b),(i,a,b))
        for a,b,y in ((4.93,41.385,531.),(44.96,81.32,611.),(84.8,85.62,691.)):
            near(tray[stage(a,b)],np.array([-124.5,y,70.]),('tray',i,y))
        # The bed has three visible advances per lap and the loaded carrier
        # never travels backwards in the open. It is entirely inside when
        # it starts to descend behind the shutter.
        for a,b in ((1.46,4.84),(41.43,44.9),(81.46,84.81)):
            advance=stage(a,b)
            order=np.argsort(u[advance])
            ys=tray[advance,1][order]
            assert np.ptp(ys)>78.1 and np.min(np.diff(ys))>-.12,(i,a,ys[:4],ys[-4:])
        inbound=pos('door06_In')[:,2]
        outbound=pos('door06_Out')[:,2]
        for door,target in ((inbound,474.8),(outbound,667.2)):
            crossing=stage(1.56,84.64)&(np.abs(tray[:,1]-target)<17.1)
            assert np.max(door[require(crossing,target)])<55.,target
        assert np.min(outbound[stage(85.7,88.8)])>73.
        assert np.min(inbound[stage(111.,115.)])>73.
        for j in range(5):
            number=i*5+j+1
            name='part06_%02d'%number
            plate=pos(name)
            core=pos('core06_%02d'%number)
            near(scales(name),1.,('scale',name),.003)
            before=stage(j*8.+2.12,j*8.+3.29)
            near(plate[before],np.array([-18.,531.,133.291]),('forming',number))
            near(core[before],plate[before],('uncut',number))
            under=stage(j*8.+3.51,j*8.+4.04)
            assert die[under,2].max()<171.02
            after=stage(8*j+4.24,8*j+5.65)
            assert core[after,2].max()<90.
            near(plate[after],plate[before][0],('clear',number))
            extending=stage(8*j+5.89,8*j+6.84)
            stocked=stage(8*j+6.87,8*j+7.46)
            assert np.ptp(plate[extending,0])>93.,(name,np.ptp(plate[extending,0]))
            assert np.ptp(plate[stocked,2])>35.,(name,np.ptp(plate[stocked,2]))
            for side in 'LR':
                fork=pos('fork06_'+side)
                forkErrors.append(near(plate[stocked][:,[0,2]],fork[stocked][:,[0,2]],('lift',name,side)))
            # Include the first contact, the full advance, the 40 second
            # wait and the entire entry into the closed collection station.
            carried=stage(8.*j+7.81,85.65)
            trayErrors.append(near(plate[carried]-tray[carried],np.array([0.,0.,j*1.415]),('stack',number)))
            land=stage(8*j+7.79,8*j+8.49)
            lifts.append(float(np.mean(plate[land,2])))
            # Read the actual rotating six-face dial by angle when steady.
            ready=stage(8*j+7.97,8*j+8.59)
            near((drum[ready]-(j+1)*60.+180.)%360.-180.,0.,('count',number),1.)
            counts.append(j+1)
            through.append(number)
        near((drum[stage(4.8,7.55)]+180.)%360.-180.,0.,('empty',i),1.)
    assert len(set(through))==15
    for side in ('L','R'):
        fork=pos('fork06_'+side)
        open_=require((p>=7.77)|(p<=.72),side)
        assert min(abs(fork[open_,1]-531.))>16.4
    return {'revision':rev,'checked_plates':through,'trays':3,'plates_per_tray':5,
            'waiting_slot_y_cm':611.,'recovery_y_cm':691.,'register':counts,
            'all_plates_full_scale':True,'shutters_clear':True,
            'landing_z_cm':[round(z,3) for z in lifts],
            'max_stack_error_mm':round(10.*max(trayErrors),4),
            'max_fork_error_mm':round(10.*max(forkErrors),4)}


def design(d,rev):
    names=d['bones'].tolist()
    t=np.arange(len(d['xyz']))/d['fps']
    frames=lambda key:lambda name:d[key][:,names.index(name)]
    xyz=frames('xyz')
    for key in ('xyz','scale','mat'):
        assert np.max(abs(d[key][0]-d[key][-1]))<.001,key
    v=check(t,xyz,frames('scale'),frames('mat')('filled06'),rev)
    keys=['part06_%02d'%i for i in range(1,16)]
    plates=np.asarray([xyz(k) for k in keys])
    # No instantaneous jump, no collapse and no duplicate plate occupying
    # the same space as another at any frame, even on the enclosed return.
    step=np.linalg.norm(np.diff(plates,axis=1),axis=-1)
    assert step.max()<7.,step.max()
    dims=np.array([22.,24.,1.415])
    minimum=1.e3
    for i in range(1,len(plates)):
        gap=np.abs(plates[i:i+1]-plates[:i])-dims
        minimum=min(minimum,float(gap.max(axis=2).min()))
    assert minimum>-.003,minimum
    v.update(max_step_cm=round(float(step.max()),4),min_separation_mm=round(minimum*10.,3),
             trajectory_samples=plates.shape[0]*plates.shape[1],continuous_wrap=True)
    return v


def live(frames,rev):
    from scipy.spatial.transform import Rotation
    t=np.array([f['times']['Hydro'] for f in frames])
    def get(k):
        return np.array([f['pose']['Hydro'][k] for f in frames])
    q=get('filled06')[:,3:7]
    return check(t,lambda name:get(name)[:,:3],lambda name:get(name)[:,7:10],
                 Rotation.from_quat(q).as_matrix(),rev)


def packaged(folder):
    """Confirm that the fixed 1280x720 game shots actually show each handoff.

    Counting unique PNG files alone misses a shot taken before a tray moves.
    Sample the silver plate tops on the two loading positions and midway
    between them, then the teal tray in the opening of the return cabinet.
    """
    from PIL import Image

    def rgb(key):
        with Image.open(folder/(key+'.png')) as image:
            assert image.size==(1280,720)
            return np.asarray(image.convert('RGB'),dtype=np.int16)

    def plate(image):
        return (image.min(axis=2)>175)&(np.ptp(image,axis=2)<28)

    descent=[int(plate(rgb(k))[423:493,655:860].sum()) for k in ('forkOut','forkDown','fiveUp')]
    assert descent[1]>2700 and max(descent[0],descent[2])<1600,('lift out of time',descent)
    expected={'trayReady':[1,0,1,0],'trayMoving':[0,1,0,1],'trayQueued':[0,0,1,0]}
    tops={}
    for key,active in expected.items():
        steel=plate(rgb(key))
        tops[key]=[int(steel[405:448,x:x+100].sum()) for x in (443,578,729,858)]
        assert [int(n>950) for n in tops[key]]==active,(key,tops[key],active)
    opening=[]
    for key in ('trayInside','trayClosed'):
        r,g,b=rgb(key)[350:541,614:806].transpose(2,0,1)
        opening.append(int(((g-r>36)&(b-r>36)&(abs(g-b)<25)&(g>75)).sum()))
    assert opening[0]>2800 and opening[1]<1200,('cabinet out of time',opening)
    return {'liftSteelPixels':descent,'platePixels':tops,'trayPixelsAtDoor':opening}
