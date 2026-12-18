"""A layered mountain skyline and the industrial neighbourhood across the boundary."""
from campus_mesh import *
def landform():
    rng=np.random.default_rng(5118)
    for i,(rad,mean,shade) in enumerate(((24700.,2130.,(.089,.164,.122)),(42480.,4144.,(.168,.251,.265)),(74101.,7891.,(.246,.346,.405)),(122000.,15080.,(.345,.48,.615)))):
        u=np.linspace(0.,2*pi,321)
        fall=(.79+.29*sin(i+1)+.28*np.cos(u*3.+i*2.7)+.21*np.cos(u*8.-.9*i)+.123*np.sin(13*u+1.17*i)
              +.077*np.cos(29*u-i)+.033*np.sin(71*u+i)+.022*np.sin(122*u))
        top=mean*np.clip(fall,.41,1.51)
        grid=[]
        for j in range(7):
            t=j/6.
            v=rad*(.71+.29*t)+np.sin(u*9.-t*1.36)*rad*.018+np.cos(u*17.+1.5*t)*rad*.013
            z=(t**1.2)*top-(1.-t)*.08*rad
            grid.append(np.column_stack([np.cos(u)*v,np.sin(u)*v,z]))
        skin((*shade,.1,7.73),np.array(grid)[:,::-1],True)
        c=g.parts[-1][2]
        gain=(.66+.37*np.linspace(0.,1.,7)[:,None]+.044*np.cos(45.*u)[None,:]+rng.normal(0.,.063,(7,len(u)))).ravel()
        c[:,:3]*=gain[:,None]
def surroundings():
    rng=np.random.default_rng(3028)
    # Low roof sheds, warehouse vents, a few older apartment blocks.
    for side in range(4):
        with local([0.,0.,-19.],side*90.):
            for j in range(6):
                x=rng.uniform(12320.,15500.)
                y=(j-2.5)*4794.+rng.uniform(-400.,400.)
                if side==1 and abs(y)<2051.:continue
                h=float(rng.uniform(689.,1400.))
                w=float(rng.uniform(2601.,4177.))
                a=['bay','mint','rust','ash','baydark'][(side+j)%5]
                with local([x,y,0.],180.):
                    B('cladding',0.,0.,h*.5,3480.,w,h)
                    B('ash',0.,0.,h+11.,3532.,w+51.,41.)
                    B(a,0.,0.,h-83.,3497.,w+27.,143.)
                    for t in (-1.,1.):
                        B('blueGlass',1747.*t,0.,h-299.,16.,w-259.,127.)
                        B('rail',1523.*t,0.,h+104.,147.,w*.69,173.)
                        B('coolGlass',0.,t*(w*.5+7.),h-299.,3295.,19.,123.)
                    for n in range(9):
                        B('slat',1756.,(n-4)*w*.102,h-299.,16.,8.,131.)
                    if j%2:Z('rail',767.,-456.,h+336.,702.,62.,11)
                    else:
                        for i in range(-2,3):B('slat',164.,i*479.,h+114.,1583.,212.,196.)
            for k in range(6):
                x=float(rng.uniform(19673.,25376.))
                y=(k-2.5)*4057.+rng.uniform(-900.,730.)
                stories=int(rng.integers(8,20))
                h=stories*282.+144.
                if side in (0,3) and k in (1,2,3,4):continue
                with local([x,y,0.],180.):
                    B('plaster',0.,0.,h*.5,1294.,2541.,h)
                    B('ash',0.,0.,h+12.,1327.,2566.,41.)
                    B('slat',0.,0.,h+100.,871.,744.,227.)
                    B('rail',653.,0.,h*.5,18.,287.,h)
                    for s in (-1.,1.):
                        B('ash',0.,1269.*s,h*.5,334.,22.,h)
                        for n in range(stories):
                            B('coolGlass',652.,677.*s,n*282.+216.,19.,926.,135.)
                    for i in (-952.,-621.,-354.,352.,621.,952.):B('cladding',667.,i,h*.5,33.,40.,h)
    for z in (-10213.,11359.):
        for x in (-11177.,-7338.,-3246.,4421.,7988.,11412.):
            Z('ash',x,z,594.,1218.,17.,10,r2=9.)
            X('rail',x,z,1158.,292.,8.,7)
            for i in (-1.,0.,1.):
                Z('dark',x+i*107.,z,1188.,54.,7.,7)
    for y0 in (-10213.,11359.):
        for a,b in zip((-11177.,-7338.,-3246.,4421.,7988.),(-7338.,-3246.,4421.,7988.,11412.)):
            for k in (-1.,0.,1.):
                hose('shadow',[(a+(b-a)*j/12.+k*107.,y0,1218.-143.*sin(pi*j/12)) for j in range(13)],2.5,4)
def surround():
    with layer('Atmosphere','none',False,'Horizon',False,at=[0.,0.,0.]):
        # Inward-facing cube. World view ray, no translation-dependent UVs.
        r=173000.
        g.add('sky_',g.unit_cube*r,g.cube_q[:,::-1])
    with layer('Foothills','none',False,'Horizon',False,at=[0.,0.,0.]):
        landform()
        flat((.132,.183,.081,.14,7.6),-153000.,-153000.,153000.,153000.,-92.)
        flat('lawn',-26400.,-26400.,26400.,26400.,-24.)
    with layer('OuterDistrict','none',False,'Horizon',False,at=[0.,0.,0.]):
        surroundings()
