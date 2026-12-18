"""Low-rise works, coast apartments, breakwater caissons and approach beacons.
These meshes are outside the playable area. The ground plate matches the
relief surface at both district boundaries.
"""
from field_kit import *

def waterfront_tower(x,y,yaw,stories,tone,style=0,z=-20.):
    # Height, floor spacing and circulation shafts follow the neighbouring
    # city and remain independent of the building's footprint in plan.
    with local((x,y,z),yaw):
        h=stories*294.+109.
        B('ash',0.,0.,45.,1920.,1287.,107.)
        B('plaster',0.,0.,h*.5,1860.,1230.,h)
        B('ice',0.,0.,h+32.,1921.,1274.,76.)
        B('slat',0.,0.,h+69.,1840.,1198.,19.)
        for q in [-1,1]:
            B('plaster',q*357.,39.,h+157.,473.,671.,204.)
            B('ice',q*357.,39.,h+269.,518.,741.,38.)
            B(tone,q*924.,291.,h*.5,33.,335.,h)
            B('slat',q*926.,-107.,h*.57,33.,296.,h*.73)
            B('cladding',q*718.,-641.,h*.5,277.,148.,h)
            B('darkSteel',q*713.,-717.,h*.5,124.,9.,h-227.)
        for k in range(stories):
            a=294*k+217.
            B('blueGlass' if (k+style)%5 else 'coolGlass',0.,605.,a,1680.,63.,175.)
            B('light',0.,641.,a-104.,1798.,63.,43.)
            B('nightGlass',0.,-612.,a,1638.,22.,111.)
            B('coolGlass',0.,-624.,a,368.,9.,111.)
        for a in range(-3,4):
            B('pvcWhite',a*279.,632.,h*.5,39. if a%2 else 91.,41.,h-69.)
            B('light',a*279.,-622.,h*.5,71.,22.,h-69.)
        for u in (-1.,1.):
            B('pvcWhite',851.*u,644.,h*.5,61.,133.,h+19.)
            B(tone,876.*u,649.,h*.5,24.,139.,h-129.)
        B(tone,0.,649.,h-86.,1825.,57.,146.)

def process_hall(x,y,z,yaw,w,d,h,cover,style=0):
    with local((x,y,z),yaw):
        B('ash',0.,0.,h*.5,w,d,h)
        B('slat',0.,0.,h+17.,w+63.,d+49.,67.)
        B('iron',0.,0.,h-24.,w+91.,d+68.,36.)
        for q in [-1,1]:
            B('coolGlass',0.,q*d*.5,h-263.,w-69.,18.,177.)
            B('darkSteel',q*w*.5,0.,h-242.,18.,d-25.,215.)
            B(cover,0.,q*d*.5,168.,w+36.,26.,326.)
            B(cover,q*w*.5,0.,153.,26.,d+61.,318.)
            for i in range(-2,3):B('rail',q*w*.5,i*d*.181,h*.5,41.,25.,h-25.)
            B('slate',q*w*.261,d*.5,301.,627.,47.,609.)
            B('nightGlass',q*w*.261,d*.5+24.,301.,577.,22.,571.)
            for j in range(1,4):B('rail',q*w*.261,d*.5+36.,145.*j,566.,16.,12.)
            ang=math.degrees(math.atan2(143.,w*.5))
            with local((q*w*.25,0.,h+116.),ang*q,1):
                B(cover,0.,0.,0.,w*.505+48.,d+124.,31.)
                for k in range(-2,3):B('ice',0.,k*d*.205,12.,w*.454,41.,17.)
        for i in (-1.,1.):
            B('darkSteel',0.,d*.221*i,h+213,285.,d*.337,117.)
            B('light',0.,d*.221*i,h+272,352.,d*.342,26.)
        if style%3==1:
            for i in range(2):
                u=w*(.26+.079*i)
                Z('rail',u,-227.,h+348,637.,74.,11)
                Z('wire',u,-227.,h+656,62.,79.,11)
                Z('iron',u,-227.,h+697,21.,121.,11)
        if style%3==2:
            B('slat',-w*.281,0.,h+227.,443.,675.,187.)
            for s in [-1,1]:Z('iron',-w*.281,129.*s,h+319.,24.,131.,14)

def industrial_neighbours(port):
    rng=np.random.default_rng(1906 if port else 1442)
    with surface('City · engineering district',casts=False,ao=False):
        tones=['foundry','bay','roof','ocean','brick','teal','slate','slat']
        if port:
            for i in range(11):
                x=-18400.+i*3590.
                process_hall(x,18945.,-26.,180.,rng.uniform(2881.,3292.),2968.,rng.uniform(658.,1073.),tones[i%8],i)
            for s in (-1,1):
                for j in range(8):
                    if s<0 and j in (0,1,3):continue
                    if s>0 and j==0:continue
                    process_hall(22201.*s,-5723.+j*2930.,-22.,s*90.,2519.,3389.,rng.uniform(832.,1421.),tones[(j+2)%8],j+1)
        else:
            for s in [-1.,1.]:
                for i in range(9):
                    x=s*23961.
                    y=-18275.+i*3966.
                    process_hall(x,y,-53.,s*90.,rng.uniform(3106.,3596.),4417.,rng.uniform(979.,1686.),tones[i%8],i)
            for i in range(10):
                y=-19186.
                process_hall(-18691.+i*4107.,y,-48.,0.,rng.uniform(3109.,3883.),4373.,rng.uniform(772.,1174.),tones[(i+2)%8],i+1)
                if i not in (4,5):
                    # Keep the Y1 apron, entry lane and the view from the public road clear.
                    x,y={2:(-10289.,14790.),3:(-3700.,15130.)}.get(i,(-18375.+i*4043.,13275.))
                    process_hall(x,y,-42.,180.,3312.,3952.,rng.uniform(841.,1416.),tones[(i+4)%8],i)
    with surface('City · workers district',casts=False,ao=False):
        colors=['ash','cladding','slat','skyblue','rail','pvcWhite']
        if port:
            for i in range(13):
                px=i*2765.-16611.
                waterfront_tower(px,22526.+(i%3)*578.,174+11*(i%2),rng.integers(7,15),colors[i%6],i)
                if i not in (3,4,5,10):
                    waterfront_tower(px+1134.,25291.,183,rng.integers(12,22),colors[(i+2)%6],i+1)
            for i in range(4):
                waterfront_tower(22284.-i*216,18131.+i*2397.,157,rng.integers(6,12),colors[i],i)
        else:
            for s in [-1.,1.]:
                for i in range(7):
                    if i in (2,3) and s<0:continue
                    waterfront_tower(30345.*s+(i%3)*374.,i*3462.-10874.,s*82.,rng.integers(6,19),colors[i%6],i)
            for i in range(11):
                if i in (3,6,7):continue
                x,y=(-1730.,22125.) if i==4 else (-19194.+i*3091.,18258.+(i%3)*367.)
                waterfront_tower(x,y,177.-(i%2)*5,rng.integers(8,17),colors[i%6],i)

def shore_blocks(x,y,base,scale,phase,randomizer):
    col=tint('ash',randomizer.uniform(.77,1.32))
    with local((x,y,base),phase):
        with local((0.,0.,0.),randomizer.randrange(-66,73),1):
            r=scale
            a=np.array([0.,0.,1.])
            sides=[a]+[np.array([.9428*cos(t),.9428*sin(t),-.3333]) for t in (0,2.0944,4.18879)]
            for direction in sides:
                tube(col,-.093*direction*r,direction*r,r*.451,6,r2=r*.26,cap=True)

def breakwater(rand):
    for sign in [-1,1]:
        x=sign*11400+3616
        B('slate',x,-22676,7,15982,693,697)
        B('cement',x,-22676,329,16023,706,61)
        B('slat',x,-22959,401,16023,121,137)
        B('rail',x,-22322,-131,15985,32,141)
        for k in range(43):
            xx=x-7829+369*k
            B(tint('slat',rand.uniform(.76,.98)),xx,-22326,98.,365.,25.,375.)
            B('iron',xx-180,-22305,148.,6.,18.,329.)
            shore_blocks(xx+rand.randrange(-125,98),-22253+rand.randrange(-74,144),rand.randrange(7,174),236.,rand.randrange(180),rand)
            shore_blocks(xx+rand.randrange(-126,111),-22048+rand.randrange(-71,135),rand.randrange(-193,-68),243.,rand.randrange(180),rand)
            if k%2==1:shore_blocks(xx,-23164,rand.randrange(63,248),287.,rand.randrange(181),rand)
        xc=x-sign*7659
        color='signal' if sign<0 else 'teal'
        Z('ash',xc,-22695.,390.,101.,341.,24)
        Z('pvcWhite',xc,-22695.,454.,48.,279.,22)
        for k in range(4):
            Z('light' if k%2 else color,xc,-22695,586+216*k,216,244-k*23,28,r2=244-(k+1)*23)
        B('darkSteel',xc,-22482.,577.,104.,18.,229.)
        B('iron',xc,-22470.,572.,91.,14.,216.)
        for h in [812.,1056.]:
            for dx in [-85.,75.]:
                Y('rail',xc+dx,-22535.,h,77,31,15)
                Y('blueGlass',xc+dx,-22498.,h,9.,24.,15)
        Z('darkSteel',xc,-22695,1359,49,257,26)
        Z('slat',xc,-22695.,1391.,26.,252.,24)
        arc('light',(xc,-22695.,1489.),237.,4.1,2,29,5)
        arc('light',(xc,-22695.,1440.),237.,3.2,2,29,5)
        for a in range(0,360,24):
            with local((xc,-22695.,0.),a):Z('light',237.,0.,1446.,99.,4.72,6)
        Z('marineGlass',xc,-22695.,1484.,185.,124.,22)
        Z('tail' if sign<0 else 'greenGlow',xc,-22695.,1502.,43.,128.,22)
        Z('darkSteel',xc,-22695.,1574.,29.,151.,21)
        Z(color,xc,-22695.,1644.,119.,157.,24,r2=46.)
        Z('ice',xc,-22695.,1763.,162.,7.,7)
