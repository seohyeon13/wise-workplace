"""A shaded rest area and cycle parking open onto an assembly forecourt."""
from campus_buildings import *
def bench(x,y,yaw=0.,w=195.,back=True):
    with local([x,y,0.],yaw):
        for i in range(5):
            B('wood' if i%2==0 else 'wood2',i*11.-22.,0.,46.,10.,w,6.,.91)
        for s in (-1,1):
            v=s*(w*.5-21.)
            B('rail',0.,v,6.,65.,9.,9.)
            B('rail',0.,v,40.,59.,9.,7.)
            for h in (-1.,1.):B('rail',h*21.,v,21.,8.,9.,41.)
            if back:
                tube('rail',(-24.,v,36.),(-39.,v,91.),3.,7)
                B('dark',2.,v,67.,52.,7.,6.)
                B('dark',23.,v,54.,5.,6.,28.)
        if back:
            with local([-30.,0.,74.],-13.,1):
                for h in range(3):B('wood',0.,0.,(h-1)*14.,5.,w,12.,1.)
def cycle():
    for x in (-57.,57.):
        ring('rubber',(x,0.,34.),30.,34.,4.,1,22)
        ring('alu',(x,0.,34.),28.,30.,3.,1,18)
        Y('zinc',x,0.,34.,11.,3.,8)
        for i in range(8):
            with local([x,0.,34.],i*22.5,1):B('zinc',0.,0.,0.,61.,.47,.47)
    hip=(-22.,0.,88.)
    q=(40.,0.,88.)
    hose('bay',[(57.,0.,34.),(43.,0.,84.),(46.,0.,98.)],2.1,7)
    hose('cargo',[(-57.,0.,34.),hip,q,(-10.,0.,33.),(-57.,0.,34.)],2.4,7)
    tube('cargo',(-10.,0.,33.),hip,2.5,7)
    Z('alu',-22.,0.,96.,26.,1.73,7)
    B('rubber',-20.,0.,109.,29.,14.,7.,2.1)
    hose('dark',[(38.,-36.,117.),(46.,-16.,101.),(46.,16.,101.),(38.,36.,117.)],1.72,7)
    Y('rail',-10.,0.,33.,14.,10.,12)
    for s in (-1.,1.):
        tube('rail',(-10.,s*9.,33.),(-3.,s*9.,33.+s*15.),2.,7)
        B('dark',-3.,s*14.,33.+s*15.,9.,17.,3.)
def canopy(width,len_,h,accent='mint',fade=False):
    for i in (-1.,1.):
        for j in (-1.,1.):
            x=i*(len_/2-38.);y=j*(width/2-47.)
            B('baydark',x,y,h*.5,15.,15.,h)
            B('cement',x,y,21.,32.,32.,42.)
            B('sea',x,y,h*.5,16.,16.,15.)
            tube('rail',(x,y,h-91.),(x,y-j*107.,h),6.,7)
        B(accent,i*(len_/2-38.),0.,h,24.,width,26.)
    B('ash',0.,0.,h+13.,len_,width,9.)
    n=round(width/69.)
    for i in range(n):
        y=(i+.5-n*.5)*width/n
        B('blueGlass' if fade else 'wood',0.,y,h+21.,len_-14.,width/n-5.,8.)
        B('wood' if not fade else 'alu',0.,y,h-4.,len_-14.,9.,26.)
    for i in (-1.,1.):
        B(accent,i*len_/2,0.,h+11.,9.,width+16.,34.)
        B(accent,0.,i*width/2,h+11.,len_+13.,9.,34.)
        B('day',0.,i*width*.283,h-1.,len_*.61,17.,7.)
def bike_stop():
    with local([2259.,4661.,0.],90.):
        canopy(1208.,344.,255.,'bay',True)
        for i in range(-7,8):
            u=i*67.
            Y('zinc',-132.,0.,38.,1079.,3.9,8) if i==0 else None
            for v in (-1.,1.):B('alu',-96.,u+v*9.,17.,79.,4.,34.)
        badge('Cycle',184.,0.,270.,336.,69.,0.,'bay',7.)
    with local([2829.,6773.,0.],-90.):
        canopy(1140.,312.,260.,'mint',True)
        for j in (-1.,0.,1.):
            with local([10.,j*249.,0.]):
                B('rail',0.,0.,68.,93.,199.,136.,3.)
                for t in (-1.,0.,1.):
                    B(('mint','bay','cargo')[int(t)],48.,t*64.,76.,9.,61.,111.,3.)
                    B('dark',52.,t*64.,105.,5.,47.,22.,2.)
                    badge('ReturnBin',54.,t*64.,64.,42.,21.,0.,'rail',2.)
        badge('Recycle',170.,0.,272.,288.,67.,0.,'dark',8.)
def pergola():
    with local([4625.,5435.,0.],0.):
        B('wood2',0.,0.,4.,923.,881.,8.)
        for i in range(-16,17):
            B(tint('wood',.84+.08*sin(i*27.)),i*27.,0.,8.,25.,873.,3.)
        with local([0.,0.,10.]):
            canopy(898.,901.,327.,'baydark',False)
            for x in (-196.,197.):
                for s in (-1.,1.):bench(x+s*85.,0.,180. if s==1 else 0.,357.,False)
                for i in range(8):B('wood',x+(i-3.5)*12.,0.,78.,11.,361.,8.,1.)
                for s in (-1,1):
                    B('rail',x,s*116.,38.,64.,11.,74.)
                    B('dark',x,s*116.,8.,92.,17.,13.)
            badge('Rest',0.,-458.,324.,316.,81.,-90.,'dark',8.)
            badge('R1',0.,458.,331.,341.,99.,90.,'dark',8.)
            # Book box and a set of insulated bottles.
            for x in (-208.,204.):
                for v in range(2):
                    Z('bay' if v else 'alu',x,v*195.-134.,96.,29.,5.,9)
                    Z('dark',x,v*195.-134.,112.,7.,5.4,9)
                B('paper',x,-7.,83.,31.,23.,3.)
def garden():
    with layer('R1Shelter','solid',True,'R1',dist=8540.):
        pergola()
        bench(3815.,6700.,-90.,274.)
        bench(4789.,6700.,-90.,284.)
        bench(6866.,6696.,-90.,301.)
        bench(5619.,4677.,90.,214.)
        bench(2083.,5782.,0.,235.)
        bike_stop()
        stand('R1',3510.,4411.,201.,258.,83.,-90.)
        stand('Meet',7074.,4592.,218.,284.,92.,-90.)
        stand('Meet',7650.,5434.,211.,241.,83.,180.)
        for s in (-1.,1.):
            postrail((5961.,5402.+s*923.),(7691.,5402.+s*923.),86.,'mint',214.)
        for s in (0,1):
            x=1370.+s*211.
            stand('Bus',x,4081.,199.,147.,47.,-90.,'dark',1) if s==0 else None
    with layer('Bike','solid',True,'R1',at=[0.,0.,0.],dist=4550.):cycle()
    for j,i in enumerate([-6,-5,-4,-1,0,1,3,5,6]):
        xyz=[2259.-67.*i,4683.+7.*cos(i),0.]
        if j:instance('Bike%02d'%j,'Bike',xyz,90.+sin(j*3.)*3.,.918+.084*sin(i*4.))
        else:at('Bike',xyz,90.)
    with layer('R1Walk','none',False,'R1',False,dist=9300.):
        green((3228.,4155.),(3228.,6243.),146.,z=.79)
        green((3627.,6240.),(5759.,6240.),139.,z=.89)
        green((5733.,6242.),(5733.,5414.),146.,z=.94)
        green((5732.,5415.),(6540.,5415.),145.,z=.77)
        for u,v in ((3228.,4702.),(3228.,5874.),(5741.,5865.)):arrow(u,v,90.,.61,'chalk',1.28)
        flat('greenLane',6016.,4605.,7542.,6218.,.76)
        for x in [6100.,7460.]:line('chalk',(x,4660.),(x,6160.),8.,1.)
        for y in [4660.,6160.]:line('chalk',(6101.,y),(7460.,y),8.,1.)
        for angle in [45.,135.,225.,315.]:
            arrow(6790.-418.*cos(radians(angle)),5412.-418.*sin(radians(angle)),angle,2.39,'chalk',1.3)
        pavement_text('Meet',6786.,5412.,1.52,475.,159.,0)
        for a,b in (((1477.,5229.),(3007.,5229.)),((3224.,5415.),(4135.,5415.)),((4442.,6241.),(4442.,5890.)),((5102.,5417.),(5666.,5417.))):
            line('sand',a,b,197.,.53)
        green((-2844.,5032.),(-2256.,5032.),147.,z=.67)
        green((-2256.,5032.),(-2256.,5070.),142.,z=.74)
        green((-2256.,5070.),(-1458.,5070.),146.,z=.71)
    db['paths']+=paths_extra()
