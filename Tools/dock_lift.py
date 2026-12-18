"""FL-01 mast, fork carriage and two closed-loop return stations."""
from dock_parts import *
import dock_motion as M

SLOT_Y=26.5
WIDTH=10.4
THICK=3.4
THROAT=12.2
TIP=118.
TILT_LENGTH=2.35
DOOR=875.
SPACE=13.7


def lift(rig,v):
    with rig.body('tilt',v.hinge,v.mast,M.FORK_PIVOT):
        # The outer channels are pinned over the front axle. The polished
        # guide faces on the inside of each upright carry the carriage.
        for s in (-1,1):
            y=s*41.6
            B('stripe',0.,y,80.,8.7,9.3,206.,.81)
            for x in (-4.6,4.6):B('gun',x,y,80.,1.67,12.76,206.,.43)
            B('rubber',0.,s*46.4,80.,6.9,.38,201.)
            B('steel',.1,s*36.72,80.,7.7,.92,201.,.22)
            B('stripe',-4.,s*39.6,-.06,12.,12.,17.,2.45)
            Y('tool',-3.1,s*45.,0.,9.83,5.18,26)
            Y('hub',-3.1,s*50.,0.,1.77,3.89,10)
            Y('stripe',-3.1,s*50.9,0.,.78,2.24,6)
            B('gun',-.13,s*32.21,82.,7.87,5.97,185.,.46)
            B('steel',3.16,s*31.6,83.,2.19,5.24,181.,.33)
            Z('stripe',-3.3,s*26.26,15.,61.,4.4,18)
            Z('tool',-3.3,s*26.26,45.1,4.,4.64,20)
            Z('stripe',-3.3,s*26.26,48.1,2.7,4.18,16)
            Z('gun',-3.3,s*26.26,52.1,8.13,3.63,16)
            Z('gun',-3.3,s*26.26,-15.,7.4,4.42,18)
            # The back course of the chain disappears into the lower guard.
            Z('rubber',-5.3,s*32.1,91.,147.,1.31,7)
            for z in np.arange(15.,163.,4.1):
                B('link',-5.36,s*32.1,z,2.31,3.27,3.83)
                Y('steel',-5.36,s*33.84,z+.54,.64,.83,6)
            Y('gun',-.56,s*31.9,165.,5.71,5.91,24)
            Y('tool',-.56,s*31.9,165.,9.96,2.49,16)
            arc('rubber',[-.56,s*31.9,165.],5.42,1.38,1,17,6,-90.,90.)
            hose('rubber',[(-6.,s*26.6,-15.),(-15.,s*25.,-18.7),(-20.,s*24.,-10.1),
                             (-20.1,s*24.,17.),(-14.,s*24.,22.),(-7.,s*26.,22.)],1.24)
            B('capGold',-1.,s*46.89,142.,7.55,.75,14.6,.28)
            sign(9,-1.,s*47.36,142.,6.95,13.8,s*90)
        B('stripe',-.25,0.,179.,10.,94.,10.,1.24)
        B('gun',-.25,0.,-16.,9.24,83.,13.,1.06)
        for y in (-42.,-30.,30.,42.):
            X('zinc',5.,y,179.,1.72,2.11,6)
        B('stripe',-3.,0.,63.,3.,62.,6.,.82)
        B('sun',.21,0.,179.,10.1,52.,6.1,.71)
        sign(11,5.43,0.,179.,50.,5.72,0.)
    for s in (-1,1):
        # The tilt cylinder stays pinned to the body. Rod and barrel share
        # the angle determined by the current location of the upper pin.
        a=np.array([-12.,s*40.3,69.])
        b=M.FORK_PIVOT+mult(mat3(0.,v.tilt),[-2.,s*40.3,53.])
        d=b-a
        angle=np.degrees(np.arctan2(d[:,0],d[:,2]))
        m=v.rot@mat3(0.,angle)
        name='L' if s<0 else 'R'
        with rig.body('barrel'+name,v.pos+mult(v.rot,a),m,a):
            Z('stripe',0.,0.,15.,31.,4.21,14)
            Z('gun',0.,0.,30.,3.2,4.4,14)
            Y('tool',0.,0.,.28,10.,4.71,18)
        with rig.body('piston'+name,v.pos+mult(v.rot,b),m,b[0]):
            Z('chrome',0.,0.,-12.6,27.,2.76,16)
            Y('gun',0.,0.,0.,13.,4.66,20)
            Y('hub',0.,s*7.,0.,1.41,2.88,9)
    rest=np.array([31.,0.,M.DECK+M.TOP-M.GAP])
    with rig.body('slide',v.carriage,v.mast,rest):
        B('gun',7.37,0.,16.,4.69,98.,9.,.46)
        B('stripe',7.37,0.,52.,5.31,99.1,10.,.64)
        B('gun',7.,0.,57.37,5.87,94.6,2.9,.58)
        B('stripe',7.24,0.,99.,4.73,102.,5.21,.63)
        for a in range(-4,5):
            B('gun',7.,a*9.77,78.,3.47,2.14,39.1,.33)
        for s in (-1,1):
            y=s*48.89
            B('stripe',7.44,y,57.8,5.1,4.82,86.,.73)
            for j in range(3):
                B('capGold',10.11,y,73.+j*9.2,.44,4.11,4.92)
            B('gun',5.33,s*40.,34.,5.38,10.16,39.,.72)
            for z in (17.,51.):
                Y('tool',3.11,s*39.,z,11.1,5.67,16)
                X('zinc',10.3,s*40.,z,1.24,2.76,6)
            # Chrome ram translating in the mast, with a clevis meeting the
            # load guard crossbar, not floating independently of the carriage.
            Z('chrome',-3.3,s*26.26,66.,30.,2.77,16)
            B('gun',1.,s*26.26,80.,15.,7.1,7.21,1.2)
            B('gun',6.7,s*26.26,66.,4.5,6.,28.,.68)
            Y('hub',-3.3,s*26.26,80.,9.61,2.11,6)
            y=s*SLOT_Y
            B('tool',10.,y,29.89,4.34,WIDTH,66.4,.83)
            B('gun',9.5,y,59.,6.44,WIDTH+.8,6.78,.76)
            Z('steel',9.58,y,64.,4.,1.94,10)
            B('stripe',9.3,y,65.83,3.03,9.77,1.61,.64)
            B('tool',55.,y,-THICK*.5,93.8,WIDTH,THICK,.48)
            B('steel',54.85,y,-.03,91.9,WIDTH-.89,.052)
            # Slim tapered bullnose with a level top. Pallet runners are
            # never pierced as the tips slide into the empty pockets.
            p=[]
            for x,w,h in ((100.82,WIDTH/2,THICK),(113.44,WIDTH/2,2.16),
                          (116.08,WIDTH*.46,1.94),(TIP,WIDTH*.33,1.69)):
                p.append([[x,y-w,-h],[x,y+w,-h],[x,y+w,0.],[x,y-w,0.],[x,y-w,-h]])
            skin('steel',np.array(p)[:,::-1])
            face('steel',p[-1][:4])
        for y in (-11.,0.,11.):B('gun',7.5,y,35.,3.33,2.94,35.,.32)
        placard(18,8.74,0.,52.,26.,7.71,0.,'stripe',3.32)

def pallet(variant=0,detail=True):
    # Local X is the insertion axis. Deck boards begin exactly at z=TOP.
    for i,y in enumerate((-49.,0.,49.)):
        B('wood2',0.,y,1.,110.,11.9,2.,.19)
        B('stock2',0.,y,(M.TOP+2.)/2.,109.86,8.9,M.TOP-2.,.36)
        for side in (-1,1):
            B('wood',side*54.94,y,6.79,.15,8.44,8.78)
            if detail:
                for yy in (-2.3,2.3): X('gun',side*55.,y+yy,8.,.21,.4,6)
    for i,x in enumerate(np.linspace(-48.14,48.14,7)):
        B('stock' if i%3 else 'stock2',x,0.,M.TOP+1.4,13.61,110.,2.8,.23)
        if detail:
            for y in (-49.,49.):Z('tool',x,y,M.TOP+2.78,.13,.32,6)
    # Two courses of taped component cases. Both lots are individually marked.
    low=M.TOP+2.8
    size=[51.77,51.77,32.8]
    for i in range(2):
        for s in (-1,1):
            for u in (-1,1):
                x,y,z=26.08*s,26.08*u,low+16.4+i*32.8
                B('cartonA' if (i+variant+int(u==s))%3==1 else 'cartonB',x,y,z,*size,.43)
                B('kraft',x,y,z+16.48,6.17,51.58,.18)
                B('tape',x,y+25.95*u,z+10.44,6.17,.17,11.44)
                B('fold',x,y,z+16.58,.22,51.4,.051)
                for a in (0. if s>0 else 180.,90.*u):
                    with local([x,y,z],a):
                        if detail:
                            sign(12+variant,26.09,-9.27,.24,17.,11.9,0.)
                            sign(14,26.08,13.4,-6.83,8.56,6.32,0.)
                        else:sign(12+variant,26.09,0.,.2,21.,11.6,0.)
    top=low+65.6
    B('kraft',0.,0.,top+.41,105.16,105.16,.86,.29)
    for s in (-1,1):
        for u in (-1,1):
            B('stock',s*52.35,u*49.1,low+33.,1.,7.,66.,.24)
            B('stock',s*49.1,u*52.35,low+33.,7.,1.,66.,.24)
    for a in (0.,90.):
        with local([0.,0.,0.],a):
            for s in (-1,1):
                B('foil',s*26.47,0.,top+1.+a/390.,2.41,106.08,.39)
                for u in (-1,1):
                    B('foil',s*26.47,u*52.81,low+31.67,2.41,.56,69.92)
                    B('foil',s*26.47,u*51.5,low-2.84,2.41,3.06,.34)
                    B('zinc',s*26.47,u*53.16,low+27.,2.61,.38,4.11)
    if detail:label_patch(15,[2.,0.,top+.97],29.,18.,axis=2)


def transfer(rig,v):
    for i in (0,1):
        p=M.freight(v,i)
        rest=[M.PICK if not i else M.DROP,M.BED,M.DECK]
        with rig.body('cargo'+str(i+1),p.pos,p.rot,rest):
            pallet(i)
        # Soft contact on the slab moves with the load, not on its forks.
        with rig.body('shadeCargo'+str(i+1),vec(p.pos[:,0],p.pos[:,1],
                 np.where(p.pos[:,2]<0.,-13.,.58)),mat3(np.degrees(np.arctan2(p.rot[:,1,0],p.rot[:,0,0]))),[rest[0],M.BED,.58]):
            shadow(0.,0.,0.,96.,91.)
            shadow(0.,0.,.021,73.,74.)
    for side,(station,hidden,signX,length,phase,opening) in enumerate(M.belts()):
        tag='A' if side==0 else 'B'
        gate=[-signX*DOOR,M.BED,M.DECK+66.]
        with rig.body('gate'+tag,vec(gate[0],gate[1],gate[2]+opening*125.),None,gate):
            B('pillar',0.,0.,0.,3.6,131.,130.)
            for j in range(11):
                B('cold',signX*1.86,0.,-55.+11.*j,1.74,130.8,10.2,.46)
            B('stripe',0.,0.,-61.,5.72,131.,8.)
            for j in range(9):
                B('marker',signX*2.9,-58.+14.*j,-61.,.4,7.,7.88)
            placard(16+side,signX*3.,0.,-7.,76.,28.,0. if signX>0 else 180.,'stripe',2.24)
        rotations=16 if not side else 12
        radius=length/(np.pi*2.*rotations)
        # Direction is always positive X in both roller lanes. Centrelines are
        # fixed, so only the rollers with painted tracking bands need bones.
        for j,d in enumerate(np.arange(-4,32)):
            x=station-signX*d*SPACE
            if abs(x)>DOOR+3.1:break
            if j%2!=0:continue
            pivot=[x,M.BED,M.DECK-radius]
            with rig.body('roll%s%02d'%(tag,j),series(pivot),mat3(0.,360.*rotations*phase),pivot):
                Y('steel',0.,0.,0.,118.,radius,16)
                for u in (-1,1):
                    Y('gun',0.,56.4*u,0.,3.17,radius+.03,16)
                    Y('hub',0.,60.41*u,0.,4.74,1.84,8)
                    Y('darkRim',0.,63.07*u,0.,1.17,2.16,6)
                B('capGold',0.,0.,radius-.053,1.46,113.72,.18)
                B('capGold',.98,63.81,0.,1.41,.46,1.03)


def main(rig,v):
    lift(rig,v)
    transfer(rig,v)
