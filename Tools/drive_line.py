"""Working mechanisms tied to the same sampling clock as the operators.
Units are centimetres and seconds. A loop represents a short production snapshot.
"""
from crew_ik import *
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import flow_geo as g
import math
drive=art/'Drive'
spec=read(drive/'units.json')
members={n:unit for unit,row in spec['units'].items() for n in row['groups']}
palette.update(ochre=(.689,.38,.038,.105,.453),hatch=(.026,.034,.039,.12,.532),
     zincLight=(.599,.62,.604,.736,.247),band=(.012,.182,.17,.06,.284),rubber2=(.039,.052,.051,.01,.72))
def path(x,y,z):
    return np.column_stack(np.broadcast_arrays(zeros(0)+x,y,z))
def rotate_x(angle):return mat3(0.,0.,angle)
def spin(t,period,a,b):
    return np.floor(t/period)+ramp(t%period,a,b)
def vscale(x=1.,y=1.,z=1.):return path(x,y,z)
def pose_rows(origin,delta):
    return np.array(origin)[None,:]+series(delta)
def comp(t0,t1,step):
    return np.clip((ts-t0)/(t1-t0),0.,1.)*step
class Batch:
    def __init__(self,role,title):
        self.role=role;self.title=title
        self.bind={'root':[0.,0.,0.]}
        self.motion={}
        self.links=[]
        self.baked=set()
    @contextmanager
    def body(self,k,origin,xyz=None,angles=None,scale=None,live=None):
        assert k not in self.bind
        org=np.array(origin,dtype='f')
        self.bind[k]=org
        pos=series(origin if xyz is None else xyz)
        rr=np.broadcast_to(np.eye(3) if angles is None else angles,(len(ts),3,3)).copy()
        sz=vscale() if scale is None else np.asarray(scale)
        if live is not None:
            # Scale in place inside an opaque hood. Do not send live items through
            # intervening visible stations when a concealed carrier returns.
            sz=sz.copy();sz[~live]=.001
        self.motion[k]=pos,rr,sz
        assert not g.parts
        yield
        assert len(g.parts),k
        self.links.append((k,g.parts[:]))
        g.parts.clear()
    def fixed(self):
        if g.parts:
            self.links.append(('root',g.parts[:]))
            g.parts.clear()
    def source(self,key):
        assert key in members and key not in self.baked
        self.baked.add(key)
        z=dict(np.load(cache/('Working_'+key+'.npz')))
        p=z['p'].copy()
        if key=='strapHead':p[:,0]=823.+(p[:,0]-823.)*.861
        if key=='holdDown':
            # Keep the centre shaft behind the retaining arm, with no wide flange in its path.
            p[:,0]=-39.+(z['p'][:,0]+40.)*.747
        # A shallow, baked ambient response stays attached to machined details.
        # Don't carry the heavy shadows of adjacent static objects up a moving ram.
        colors=z['a'].copy()
        if key=='slide05':
            # Match the orange slide on P-06 without affecting the steel
            # die, fasteners, warning stripe or the UVs of the caution plate.
            enamel=np.max(abs(colors-g.palette['ram']),axis=1)<.0001
            assert enamel.any()
            colors[enamel]=g.palette['orange']
        colors[:,:3]*=(.68+.32*np.clip(z['ao'],0.,1.))[:,None]
        for smooth in [False,True]:
            mask=(z['ids']==0)&(z['sm']==smooth)
            if not np.any(mask):continue
            q=z['q'][mask]
            ix,inv=np.unique(q,return_inverse=True)
            g.parts.append((p[ix],inv.reshape(q.shape).astype('i'),colors[ix],False,smooth))
        if key=='slide05':label_patch(26,[-97.342,-444.,175],48.65,14.92,-1)
        if key=='slide06':label_patch(26,[-62.81,531.,202.],54.06,13.73,-1)
    def finish(self,ver):
        self.fixed()
        begin_rig(self.bind)
        for k,parts in self.links:
            for part in parts:
                with link(k,int(part[3])):g.parts.append(part)
        data=collect(False)
        data=fmt(data,self.motion,np.zeros(3))
        asset='SK_Shift'+self.role+ver
        assert np.isfinite(data['scale']).all() and data['scale'].min()>0.
        for k,(x,r,s) in self.motion.items():
            assert np.max(abs(x[-1]-x[0]))<.015,(k,x[-1],x[0])
            assert np.max(abs(r[-1]-r[0]))<.001,(k,r[-1],r[0])
            assert np.max(abs(s[-1]-s[0]))<.001,k
        np.savez(cache/(asset+'.npz'),**data)
        print(asset,len(data['p']),'vertices',len(data['q']),'faces',len(self.bind),'joints')
        return dict(mesh=asset,origin=[0,0,0],title=self.title,slots=data['slots'].tolist())
def stamp05():
    # A short pierced double-flange part for BR-0412, separate from the UB lot.
    for s in [-1,1]:
        x=4.*s
        plane('zinc',x-4.,x+4.,-4.75,4.75,(x,0.,1.12),0.,.371,3)
        B('zinc',s*8.02,0,2.551,.421,9.5,4.945,.087)
        B('sheet',s*9.75,0.,4.943,3.84,9.5,.416,.142)
        for i in [-1,1]:
            B('steel',s*9.66,i*4.69,4.939,3.7,.101,.266)
        with local([s*7.75,0.,.53],s*42.,1):
            B('nickel',0,0,0,.707,9.46,.394,.078)
def polish(x,y,z,r,half,n=1):
    # Polished witness marks running around the end of the exposed roll.
    for k in range(n):
        with local([x,y,z],k*360/n,0):
            B('steel',0,0.,r+.013,half*1.81,.595,.071)
            B('ochre',-half-.091,0.,r*.62,.18,.79,.547*r)
            B('nickel',-half-.096,-.54,r*.32,.17,.516,.236*r)
def press05(b):
    phase=ts%4.
    step=spin(ts,4.,.189,1.498)
    # Pay out continuously at the coil and leveller. The loop between
    # them and the indexed feed stores the difference during each stroke.
    unwind=ts/4.
    f=gate(phase,1.619,2.194,2.461,3.258)
    assert not np.any((f>.001)&(abs(np.gradient(step))>.00001))
    with b.body('mandrel',[-39,-984,99],angles=rotate_x(-36.*unwind)):
        b.source('mandrel')
        for k in [21.,123.,207.,304.]:
            with local([-39,-984,99],k,0):
                for j in [-2,0,2]:
                    B('nickel',-18.39,j,42.,.24,.38,14.84)
        for k in range(8):
            with local([-39,-984,99],k*45.,0):B('tool',-18.375,0.,51.2,.26,.85,4.61)
    with b.body('holdDown',[-39,-986,160],angles=rotate_x(312.*unwind)):
        b.source('holdDown')
        polish(-38,-986,160,6.4,15.23)
    for j in range(7):
        for z,sign in [(110,-1),(123,1)]:
            k='nip%d_%d'%(j,z)
            y=-753+(j-3)*12
            with b.body(k,[-39,y,z],angles=rotate_x(sign*324.*unwind)):
                b.source(k)
                B('ochre',-86.14,y,z+1.22,.31,.598,1.85)
                B('tool',-86.16,y-.2,z-.22,.37,1.13,.934)
                B('steel',-39.,y,z+6.137,78.,.533,.041)
    # Extend the existing ribbon through the correcting rolls.
    B('sheet',-39,-752,116.505,35.81,92.43,.489)
    B('tool',-39,-753,116.249,35.64,92.38,.09)
    b.fixed()
    for z,sign,k in [(109,-1,'feedLower'),(125,1,'feedUpper')]:
        with b.body(k,[-40,-573,z],angles=rotate_x(sign*276.*step)):
            b.source(k);polish(-40,-573,z,7.,39.5,2)
    # The cut edges, mill stripes and loop all travel on the steel surface
    # itself (M_MillBand). No detached marks that can float above a bend.
    with b.body('slide05',[-49,-444,170],path(-49,-444,182.73-14.772*f)):
        b.source('slide05')
        for j in [-1,1]:
            B('slate',-101.62,-444+j*47,149.,3.4,24.61,9.4,.517)
            for s in [-1,1]:bolt(-103.4,-444+j*47+8.73*s,149.,1.12)
    # Hardened lower wear plate supports the stock. It stays on the bed.
    B('steel',-42.,-444.,115.68,64.,100.53,1.36,.245)
    B('nickel',-42.,-444.,116.43,59.86,98.454,.184)
    for s in [-1,1]:
        B('tool',-39+s*20.16,-443.,117.431,2.959,94.915,2.011,.319)
    # Curved discharge guide between die and upper roller. The short lid hides the
    # return path inside the same envelope as the machine.
    B('slate',-51.,-386.,116.869,42.15,21.,.62)
    B('ocean',-52.,-377.94,126.619,43.6,24.39,2.76,.521)
    for side in [-1,1]:
        B('steel',-52.+side*20.16,-378.,121.52,2.49,26.9,9.46,.341)
        B('tool',-52.+side*19.27,-368.,119.07,3.38,22.18,6.11,.355)
    with local([-53.,-363.18,116.515],-7.36,0):B('zinc',0,0,0,43.,19.651,1.146,.21)
    b.fixed()
    # Analogue load indicator moves with the slide.
    with b.body('load05',[-114.94,-444,277],angles=rotate_x(57.-124.*f)):
        B('cherry',-114.94,-444,283.,.148,1.,16.67)
        X('wire',-114.94,-444,277,.51,1.928,18)
def conveyor(b):
    R=9.751
    L=2.*184+2.*math.pi*R
    velocity=L/30.
    for j,y in enumerate([-280.,-96.]):
        k='beltEnd%d'%j
        with b.body(k,[-53,y,87],angles=rotate_x(-360.*ts*28/120.)):
            b.source(k);polish(-53,y,87,8.,34.5,2)
    for j in range(10):
        y=-290.-7.*j;z=97.+1.82*j;k='slope%d'%j
        with b.body(k,[-53,y,z],angles=rotate_x(-360.*ts*86/120.)):
            b.source(k);polish(-53,y,z,3.29,26.5)
    # Each transverse lug travels over both pulleys and under the bed.
    for j in range(30):
        d=(velocity*(ts-3.091)+j*L/30.)%L
        a=np.clip((d-184.)/R,0.,np.pi)
        a2=np.clip((d-368.-np.pi*R)/R,0.,np.pi)
        y=-280+np.minimum(184,d)+R*np.sin(a)-np.clip(d-184.-np.pi*R,0.,184.)-R*np.sin(a2)
        z=87.+R*(np.cos(a)-np.cos(a2)+1)
        with b.body('lug%02d'%j,[-53,-280,87],path(-53,y,z),rotate_x(-np.degrees(a+a2))):
            B('rubber2',-53.,-280.,87.,53.73,.868,.886,.147)
            B('tool',-53.,-280.,87.481,53.641,.585,.114)
    # Drop from the belt to the top tote. The stack beneath is a small buffer.
    with local([-53.,-77.09,80.27],-46.9,0):
        B('steel',0.,0.,0.,53.,42.,1.184,.196)
        for s in (-1,1):
            B('slate',s*25.33,0,5.166,2.,41.29,11.476,.361)
    B('ocean',-53.,-56.,73.486,55.07,29.33,2.616,.384)
    for s in (-1,1):
        B('tool',-53.+s*26.,-54.,66.16,2.11,26.9,13.52,.157)
        B('amber',-53.+s*26.39,-51.,72.56,1.61,19.25,2.94,.291)
    for t in range(5):
        B('hatch',-53.,-69.33+4.394*t,69.-3.66*t,46.1,.64,8.86,.173)
    b.fixed()
    for j in range(6):
        age=(ts-3.091-4.*j)%24.
        y=-280.+velocity*(age-7.5)
        z=np.interp(y,[-400.,-372.,-353.,-290.,-280.,-96.,-88.,-65.,-54.],
                       [117.171,117.171,116.801,100.449,96.62,96.62,93.14,68.12,58.944])
        tilt=np.interp(y,[-400.,-370.,-351.,-289.,-278.,-100.,-91.,-64.,-52.],
                          [0.,0.,-14.59,-14.59,0.,0.,-42.,-46.9,-40.])
        x=-53.+(j%3-1)*4.36
        v=(y>-386.95)&(y<-57.33)
        with b.body('bp%02d'%j,[0,0,0],path(x,y,z),rotate_x(tilt),live=v):stamp05()
def fan_rotors(b):
    for k,x,y,yaw,turns in [('PressFanRotor',-678.,339.,164.,179),('SideFanRotor',607.,-105.,-18.,214)]:
        basis=rot(yaw)
        with b.body(k,[x,y,112.],angles=basis@rotate_x(ts*360.*turns/120.)@basis.T):b.source(k)
def hydraulic(b):
    # A horizontal magazine slide feeds a shallow piercing operation from the rear.
    phase=ts%8.
    close=gate(phase,2.084,3.49,4.082,5.687)
    depth=29.234*close
    with b.body('slide06',[-14.,531.,200.],path(-14.,531.,200.-depth)):
        b.source('slide06')
        for s in (-1,1):
            Z('tool',-39.,531+s*23.,177.,7.653,2.96,9)
    with b.body('rod06',[-14,531,247],scale=vscale(z=1.+depth/44.)):b.source('rod06')
    with b.body('load06',[-81.055,629,197],angles=rotate_x(68.-138.*close)):
        B('signal',-81.055,629,199.64,.182,.621,8.927)
        X('wire',-81.052,629,197.,.462,1.059,13)
    # Continuous die supports that house the ejector. The guide pins stay fixed.
    for s in [-1,1]:
        y=531.+s*15.7
        B('frame',-24.,y,132.624,129.,3.58,3.63,.472)
        B('zinc',-24.,y,134.395,129.13,2.831,.478,.128)
        for x in [-79.,-55.,4.,27.]:Z('nickel',x,y,134.646,.367,.78,7)
        B('tool',29.,y,140.567,2.734,1.61,17.161,.183)
        B('ocean',-83.,y,117.,3.31,3.33,30.17,.711)
        tube('steel',[-83.,y,103.],[-69.,y,98.33],1.94)
    B('steel',-25.,531.,133.131,127.,27.856,.22,.078)
    # A low reflection on the guard and a pair of vertical uprights.
    for s in [-1,1]:
        B('frame',-80.93,531.+s*42.3,150.6,3.417,3.746,95,.493)
        B('amber',-82.73,531.+s*42.3,150.61,.56,2.955,89.3,.163)
        B('tool',-70.113,531.+s*42.3,195.353,24.,3.365,3.91,.334)
    B('frame',-80.943,531.,198.2,3.317,88.,3.737,.469)
    b.fixed()
    from hydro_delivery import moving
    moving(b)
def packer(b):
    p=ts%20.
    ready=gate(p,4.914,5.783,6.624,7.116)
    twice=gate(p,8.274,8.781,9.657,10.131)
    head=ready+twice
    # Corresponding portions of the powered roller bed run only during the transfer.
    main=spin(ts,20.,1.257,4.766)
    jog=spin(ts,20.,7.16,8.204)
    outfeed=spin(ts,20.,10.266,11.998)
    queue=spin(ts,20.,7.288,9.063)
    for j,y in enumerate(range(-1090,-784,9)):
        k='bandRoll%d'%j
        distance=(144.*main+28.*jog+137.*outfeed if y<-973 else 144.*main if y<-876 else 144.*main+41.*queue)
        revs=round(float(distance[-1])/(math.pi*8.08))
        roll=distance*(360.*revs/distance[-1])
        with b.body(k,[823.,y,84.],angles=rotate_x(roll)):
            b.source(k)
            polish(823.,y,84.,4.04,46.)
    with b.body('strapHead',[823.,-1013.,170.],path(823.,-1013.,170.-43.317*head)):
        b.source('strapHead')
        B('tool',823.,-1013.,172.84,57.231,13.467,3.89,.324)
        for s in (-1,1):
            Z('steel',823.+s*26.,-1013.,196.74,48.,2.017,14)
            B('zinc',823.+s*19.,-1013.,172.49,12.46,15.039,3.166,.421)
    spin1=spin(ts,20.,5.866,6.482)
    spin2=spin(ts,20.,8.883,9.593)
    with b.body('strapReel',[878.,-1074.,133.],angles=rotate_x(-390.*(spin1+spin2))):
        b.source('strapReel')
        for j in range(3):
            with local([878.,-1074.,133.],j*120.+21.,0):
                B('steel',-11.39,0.,16.07,.362,3.704,18.52,.125)
                X('wire',-11.62,0.,20.,.423,1.237,9)
    # Upstream and downstream roller doors. Bulk cartons enter and leave fully enclosed.
    for y,width in [(-813.,61.4),(-1164.8,74.8)]:
        for s in [-1,1]:
            x=823.+s*43.86
            B('frame',x,y,119.178,6.639,width,61.361,.938)
            B('ice',x+s*3.139,y,118.88,2.487,width-.822,58.588,.822)
            B('tool',x,y,47.,5.983,width-3.8,82.634,.934)
            B('teal',x+s*2.553,y,71.,3.183,width-2.874,17.712,.548)
            for t in [-1,1]:foot(x,y+t*(width*.5-4.318),r=4.3)
            for j in range(4):
                B('frame',x+s*4.464,y,106.+j*4.72,.236,23.,1.928,.083)
                B('ice',x+s*4.82,y,106.619+j*4.72,.966,23.68,.623,.112)
        B('ivory',823.,y,150.2,96.237,width,6.424,.717)
        ydoor=y+(width*.5)*(1 if y<-1000 else -1)
        B('ochre',823.,ydoor,143.,82.392,3.537,9.75,.257)
        for j in range(11):
            with local([786.+j*7.426,ydoor,143.],-31.,1):B('hatch',0.,0.,0.,3.231,3.988,9.224,.127)
        B('slate',823.,ydoor,135.9,82.19,1.644,5.616,.18)
        B('hatch',823.,2*y-ydoor,118.48,82.711,3.62,59.66)
        B('void',823.,y,85.,79.77,width,5.47)
    for x in [780.,865.]:
        B('ocean',x,-1113.,81.,5.4,64.,12.6)
    for i in range(6):X('steel',823.,-1099.-9.*i,84.,86.,4.05,12)
    # Ram guides end at the arch. The thinner moving rods telescope inside them.
    for x in [797.,849.]:
        Z('slate',x,-1013.,206.9,51.3,4.13,16)
        for h in [185.92,193.,226.,232.]:
            Z('tool',x,-1013.,h,2.63,5.073,16)
        Z('zinc',x,-1013.,234.,3.67,2.201,12)
    b.fixed()
    occupants=zeros(0)
    volumes=[]
    for j in range(2):
        t=(ts+12.82-j*20.)%40.-12.82
        y=-814.-43.*ramp(t,-12.712,-10.937)-142.*ramp(t,1.257,4.766)-28.*ramp(t,7.16,8.204)-137.*ramp(t,10.266,11.998)
        active=(t>=-12.75)&(t<13.615)
        center=path(823.,y,88.106)
        with b.body('parcel%d'%j,[0.,0.,0.],center,live=active):
            B('stock2' if j else 'stock',0.,0.,19.,65.,50.,38.,.552)
            B('tape',0,0,38.031,64.83,5.67,.159,.061)
            for s in [-1,1]:
                B('tape',s*32.554,0.,34.991,.148,5.667,5.884)
                B('fold',0.,s*24.949,37.688,64.672,.198,.366,.076)
                B('fold',0.,s*24.949,1.224,64.672,.198,.34,.084)
                label_patch(32+j,[s*32.694,.094,22.641],24.,12.497,s)
            label_patch(32+j,[.927,7.397,38.211],9.202,19.62,axis=2)
        for i,(when,end) in enumerate([(5.866,6.482),(8.883,9.593)]):
            cinch=ramp(t,when,end)
            v=(t>=when-.135)&(t<13.641)
            with b.body('strap%d_%d'%(j,i),[0.,0.,0.],center+arr(0.,(-14. if i==0 else 14.),0.),
                        scale=vscale(x=1.+.352*(1.-cinch),z=1.+1.06*(1.-cinch)),live=v):
                B('band',0,0.,38.37,65.846,2.378,.311,.103)
                B('band',0,0.,.083,65.51,2.378,.212,.057)
                for s in [-1,1]:B('band',s*32.788,0.,19.24,.418,2.374,38.399,.114)
                B('teal',0.,0.,38.56,5.493,2.367,.195,.069)
        # No bander contact unless the line is stopped and the package is under the head.
        engaged=active&(np.abs(y+1013.)<29)&(head>.05)
        occupants+=engaged
        volumes.append((active,y))
        assert np.max(np.minimum(abs(y[engaged]+999.),abs(y[engaged]+1027.)))<.002
        assert np.max(abs(np.gradient(y)[engaged]))<.002
    assert np.array_equal(occupants>0,head>.05) and occupants.max()==1.
    (a,ya),(c,yc)=volumes
    assert np.min(abs(ya-yc)[a&c])>51.
    for i,sign in enumerate([1,-1]):
        # The small carton is held by side rollers until the strapped bulk lot has cleared.
        with b.body('crossRoll%d'%i,[793.+5.7*i,-1102.,88.],angles=mat3(0.,-360.*spin(ts,120.,112.383,114.312)*5.,0.)):
            Y('steel',793.+5.7*i,-1102.,88.,33.,1.34,12)
def feed_only(rev,db):
    title='강판 공급 · P–05 · 배출 이송대'
    b=Batch('Feed',title)
    press05(b)
    conveyor(b)
    from press_finish import SUFFIX
    meta=b.finish(rev+SUFFIX)
    previous=read(drive/'motions.json')
    assert set(previous['rigs']['Feed']['groups'])==b.baked
    previous['rigs']['Feed']=dict(meta,groups=sorted(b.baked),joints=list(b.bind))
    previous['feedRevision']=rev
    write(drive/'motions.json',previous)
    db['roles']['Feed']=meta
    return meta['mesh']

def build(ver,publish=True):
    db=read(folder/'shift.json')
    done=set();summary={}
    for role,title,jobs in [('Feed','강판 공급 · P–05 · 배출 이송대',[press05,conveyor]),
                             ('Hydro','P–06 · 2차 성형 · 배출',[hydraulic]),
                             ('Drive','양쪽 환기팬 · 포장기',[fan_rotors,packer])]:
        b=Batch(role,title)
        for job in jobs:job(b)
        meta=b.finish(ver)
        assert not (done&b.baked)
        done.update(b.baked)
        summary[role]=dict(meta,groups=sorted(b.baked),joints=list(b.bind))
        db['roles'][role]=meta
    assert set(members)==done,(set(members)-done,done-set(members))
    result=dict(version=ver,frame_rate=FPS,seconds=SECONDS,source_groups=len(done),rigs=summary)
    write(drive/'motions.json',result)
    if publish:
        assert db['version']==ver
        write(folder/'shift.json',db)
    print('PASS',len(done),'source groups, 30 automatic, 15 secondary and 6 packing cycles')
if __name__=='__main__':
    import sys
    build(sys.argv[1], '--dry' not in sys.argv)

