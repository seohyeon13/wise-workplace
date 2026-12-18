"""A single site survey drives the posted directories and the in-game map."""
import campus_mesh as cm
from campus_atlas import *
import json
W,H=2560,2048
LEFT,TOP,S=86,312,.1012
def xy(x,y):return (LEFT+(x+9070.)*S,TOP+(y+8240.)*S)
def uv(x,y):
    u,v=xy(x,y)
    return (u/W,v/H)
survey={
    'A1':(-1200,-2000,1200,2000),'D1':(-1200,-3500,1200,-2000),
    'B1':(-7370,-2850,-3730,2350),'B2':(-7700,-7040,-3750,-4860),
    'C1':(3730,360,7110,2580),'D2':(3630,-6920,7860,-2820),
    'E1':(-2220,-7482,1078,-5840),'G1':(-1169,5310,1217,6241),
    'P1':(-8000,4380,-2850,6950),'R1':(2500,4550,7980,6880)
}
def directory(db,dest):
    im=Image.new('RGB',(W,H),'#f5f4eb')
    d=ImageDraw.Draw(im)
    def text(t,x,y,w,h,c=NAVY,fit=False):
        put(im,t,(x,y,x+w,y+h),c,pad=fit)
    def rect(col,x0,y0,x1,y1,r=0,stroke=None,w=1):
        d.rounded_rectangle((*xy(x0,y0),*xy(x1,y1)),r,fill=col,outline=stroke,width=w)
    def drawpath(v,c,w):
        d.line([xy(*q) for q in v],c,round(w*S),joint='curve')
    d.rectangle((0,0,W,222),fill=DEEP)
    logo(d,(77,41,153,137),DEEP,GOLD)
    text('세이프팩토리',272,53,506,86,WHITE)
    text('MOBILITY   /   COMPONENTS',279,162,377,21,GRAY)
    d.rectangle((844,41,849,181),fill='#507688')
    text('단지 안내도',920,51,478,101,WHITE)
    text('SITE DIRECTORY',1474,90,377,42,GOLD)
    arrow(d,2397,119,89,-90,WHITE)
    text('N',2276,79,50,63,WHITE)
    # Perimeter, hardscape, loop roads and front garden.
    road='#8395a2'; lawn='#b8d4b0'; path='#007749'
    rect('#e1e4df',-9070,-8240,9070,7240,29,'#819496',7)
    for x0,y0,x1,y1 in ((-8800,3970,-880,7060),(520,3960,8770,7080),(-8847,-7975,-8100,3111),(8160,-7970,8859,3048),(-8480,-8042,8857,-7660)):
        rect(lawn,x0,y0,x1,y1,17)
    rect('#f2ead7',-1652,3900,-430,7190)
    rect('#f2ead7',430,3900,1670,7190)
    for side in (-1.,1.):
        drawpath([(side*2430.,3448.),(side*2430.,-4730.),(0.,-4730.)],road,780.)
    drawpath([(-2430.,-4730.),(-2265.,-4730.)],road,780.)
    rect(road,-2820.,-5120.,2820.,-4340.)
    drawpath([(-8300.,3460.),(8240.,3460.)],road,748.)
    drawpath([(0.,3460.),(0.,7233.)],road,860.)
    for a,b in [((-8180.,3460.),(8100.,3460.)),((0.,3460.),(0.,7233.)),((-2430.,-4730.),(2430.,-4730.)),*(([(i,-4730.),(i,3420.)]) for i in (-2430.,2430.))]:
        drawpath([a,b],'#dfcf92',21.)
    for s in (-1.,1.):
        for x,y,rot_ in [(s*2430.,1100.,0),(s*2430.,-2160.,0),(s*736.,3460.,1),(s*3230.,3460.,1),(s*1703.,-4730.,1)]:
            for i in range(-5,6):
                a=i*63.-19.;b=i*63.+19.
                if rot_:rect(WHITE,x-135.,y+a,x+135.,y+b)
                else:rect(WHITE,x+a,y-135.,x+b,y+135.)
    for a,b,w in db.get('paths',[]):drawpath([a,b],path,max(85.,w*.76))
    # Yard details except on the door side of each bay.
    for j in range(3):
        u,v=xy(1529.+j*511.,-6527.)
        d.ellipse((u-18,v-18,u+18,v+18),fill='#869aa1',outline=DEEP,width=3)
    for k,(x,y,x1,y1) in survey.items():
        m=buildings[k][2]
        rect('#7e8f99',x+46,y+62,x1+46,y1+62,9)
        rect(m,x,y,x1,y1,9,WHITE,3)
        u,v=xy((x+x1)*.5,(y+y1)*.5)
        if k in ('G1',):
            text(k,u-81,v-24,61,49,GOLD)
            text(buildings[k][0],u-3,v-23,85,47,WHITE)
        else:
            if k in ('A1','B1','C1','D2','P1','R1'):
                text(k,u-66,v-68,132,74,GOLD,True)
                w=min(240,len(buildings[k][0])*48)
                text(buildings[k][0],u-w*.5,v+24,w,43,WHITE,True)
            else:
                text(k,u-56,v-55,112,53,GOLD,True)
                w=min(176,len(buildings[k][0])*41)
                text(buildings[k][0],u-w*.5,v+13,w,37,WHITE,True)
        if k=='D2':
            for t in range(4):
                px=5040.+t*794.
                rect('#eef3ee',px-152.,-3100.,px+152.,-2730.,2)
    for key,(x,y,r) in db.get('doors',{}).items():
        if key=='Gatehouse':continue
        a,b=xy(x,y)
        d.ellipse((a-10,b-10,a+10,b+10),fill=WHITE,outline=GREEN,width=4)
    d.rectangle((1989,280,1993,1897),fill='#b7c4bf')
    text('동별 안내',2053,322,231,54)
    text('BUILDING INDEX',2058,399,253,23,MINT)
    for j,k in enumerate(('A1','B1','B2','C1','D1','D2','E1','G1','P1','R1')):
        name,sub,c=buildings[k]
        y=487+j*133
        d.rounded_rectangle((2050,y,2157,y+88),11,fill=c)
        text(k,2064,y+19,78,48,WHITE,True)
        text(name,2183,y+1,min(297,len(name)*53),48)
        text(sub,2185,y+65,min(283,len(sub)*16),20,MINT)
    d.rectangle((0,1932,W,2048),fill=DEEP)
    for j,(word,c) in enumerate([('현위치','#f6391b'),('보행로','#4dc788'),('차량 도로','#99aab3'),('통행 출입구',WHITE)]):
        x=120+j*597.
        if j in (0,3):
            d.ellipse((x,1960,x+55,2015),c,outline=WHITE,width=6)
        else:d.rounded_rectangle((x-26,1972,x+63,2000),9,c)
        text(word,x+112,1964,len(word)*55,47,WHITE)
    im.save(dest)
    print('Directory',dest.name,im.size)
if __name__=='__main__':
    src=cm.ART/'site.json'
    if src.is_file():db=json.loads(src.read_text('utf8'))
    else:
        from campus_ground import road_network
        db=cm.begin('Y01')
        road_network()
    directory(db,cm.ART/('T_YardPlan'+db['revision']+'.png'))
