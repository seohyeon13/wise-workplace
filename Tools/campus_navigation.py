"""Plan-view game data in centimetres. The HUD samples this north-up tile in its own heading frame."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
root=Path(__file__).resolve().parents[1]
art=root/'SourceArt/Press/Campus'
d=json.loads((art/'site.json').read_text('utf8'))
world=json.loads((root/'Review/verification.json').read_text('utf8'))
size=2048
unit=10.
assert size*unit==20480
def px(x,y):return round(size/2+x/unit),round(size/2+y/unit)
image=Image.new('RGB',(size,size),'#0e1a24')
draw=ImageDraw.Draw(image)
def rect(a,b,c,e,ink,edge=None,w=30,r=0):
    draw.rounded_rectangle((*px(a,b),*px(c,e)),round(r/unit),fill=ink,outline=edge,width=round(w/unit))
def path(points,ink,w):
    draw.line([px(*pair) for pair in points],ink,width=max(1,round(w/unit)),joint='curve')
def dot(x,y,r,ink):
    draw.ellipse((*px(x-r,y-r),*px(x+r,y+r)),fill=ink)
def dash(a,b,col,w=26,length=188.,step=319.):
    x,y=a;u,v=b
    n=math.dist(a,b)
    for i in range(math.ceil(n/step)):
        k=i*step/n;j=min(1.,k+length/n)
        path([(x+(u-x)*r,y+(v-y)*r) for r in (k,j)],col,w)
base='#243644';kerb='#aec2cb';street='#718795';building='#3f5567'
wall='#a8bec9';equipment='#152532';ink='#233140'
lawn='#24483e';trail='#5ad4ba';trailEdge='#112e33';cross='#ebf0ec'
rect(*d['plot'],base,'#718896',55,105)
for loc in [(-8930,-7980,-7820,3220),(-8980,-8120,8960,-7650),(8110,-7920,8920,7140),
            (-8848,3890,-2334,6990),(1823,3950,8792,7050),(-7500,-4640,-3570,-3121)]:
    rect(*loc,lawn,r=150)
for label,r in d['objects'].items():
    if not label.startswith(('Tree','Planted','Pine','Birch')) or 'Trunk' in label:continue
    x,y,z=r['at']
    dot(x,y,158,'#386352')
for a,b in [((-8300,3460),(8220,3460)),((0,3460),(0,7480)),((-2430,-4730),(2430,-4730)),
            ((-2430,-4730),(-2430,3460)),((2430,-4730),(2430,3460))]:
    path([a,b],kerb,838.)
for a,b in [((-8300,3460),(8220,3460)),((0,3460),(0,7480)),((-2430,-4730),(2430,-4730)),
            ((-2430,-4730),(-2430,3460)),((2430,-4730),(2430,3460))]:
    path([a,b],street,736.)
    dash(a,b,'#a2b4bd',24)
for side in (-1,1):
    for i in range(-3,4):
        for y in (1100,-2160):
            x=side*2430+i*108
            path([(x,y-110),(x,y+110)],cross,49)
        for x,y in [(side*736,3460),(side*3230,3460),(side*1703,-4730)]:
            path([(x-108,y+i*108),(x+108,y+i*108)],cross,49)
rect(*d['buildings']['P1'],'#344b59','#6c8290',40,126)
path([(-8000,5673),(-2850,5673)],street,618)
for i in range(18):
    x=-3220-264*i
    for y in [4468,6042]:path([(x,y),(x,y+544)],'#566d76',24)
for k,r in d['objects'].items():
    if r['mesh'].startswith('SM_Park_Car'):
        x,y,z=r['at']
        rect(x-92,y-213,x+92,y+213,'#1f303f','#8096a1',20,45)
rect(5400,4790,7460,6190,'#3d6252',r=290)
rect(6330,4860,7450,6130,'#263e40','#779a8c',44,108)
rect(1676,4437,2645,4860,'#1d2a35','#759294',30,50)
for k,box in d['buildings'].items():
    if k in ('G1','P1','R1'):continue
    x0,y0,x1,y1=box
    block=k in ('E1','B2')
    rect(x0-21,y0-21,x1+37,y1+48,'#0d1e29',r=90)
    rect(*box,'#283840' if block else building,'#617380' if block else wall,51,70)
    if block:
        for y in range(y0+170,y1-110,216):
            path([(x0+70,y),(x1-70,y)],'#32454f',48)
# The security building is a separate walkable room next to the vehicle canopy.
rect(560,5262,1100,6077,building,wall,41,54)
for x in (-1025,-465,458,1173):
    for y in (5314,6182):rect(x-52,y-52,x+52,y+52,'#b2c3c8',r=20)
for i in range(3):dot(1500.+i*529.,-6570.,226.,'#748995');dot(1500.+i*529.,-6570.,135.,'#344957')
for k,r in d['objects'].items():
    if k.startswith(('TruckWing','TruckLine')):
        x,y,_=r['at']
        rect(x-147.,y-455.,x+147.,y+531.,equipment,'#7d909e',42,56)
# True equipment footprints leave the main cross aisle, assembly and machine aisles free.
for group in ('objects','process'):
    for k,r in world[group].items():
        if group=='objects':
            if not any(s in k for s in ('_press_','_die_rack_','_workbench_','_pallet_rack_','_tool_cabinet_')):continue
            if 'raw' in k or 'done' in k:continue
        elif k not in ('Reel','Strip','Leveler','Crown','Fixture','GaugeCart','Metrology','AssemblySupply','Blanks','Coils','Packing','Packed','ShippingDesk'):continue
        (x0,y0,z0),(x1,y1,z1)=r['bounds']
        rect(x0-10,y0-10,x1+10,y1+10,equipment,'#61798a',19,26)
rect(-1005,-3350,970,-2450,equipment,'#2f424f',46,70)
for x in [-913,-525,-154,207,574,902]:rect(x-59,-3374,x+59,-3125,'#52687a')
path([(-507,-2000),(509,-2000)],building,210)
rect(-6605,-1815,-4408,761,equipment,'#879eaa',36,45)
for x in (-6070,-4940):
    for s in (-1,1):
        rect(x+s*283-85,-1610,x+s*283+85,545,'#385467',r=44)
        dot(x,-522+s*638,148,'#856f52')
for y in (-2670,2110):rect(-7150,y-80,-4445,y+80,equipment,r=28)
rect(4850,-6670,7680,-2877,'#223542',r=56)
for x in (5082,5763,6422,7100):
    rect(x,-6519,x+249,-3210,'#344959',r=45)
rect(4940,405,7045,2515,'#243643',r=34)
rect(4664,735,4869,1337,equipment,r=41)
for a,b,w in d['paths']:path([a,b],trailEdge,w+46)
for a,b,w in d['paths']:path([a,b],trail,w*.86)
internal=[
 ((-1200,1100),(1200,1100)),((-342,1100),(-342,-1200)),((385,1100),(385,-1835)),
 ((-240,-2183),(1205,-2183)),((253,-1771),(253,-2190)),
 ((-3730,1100),(-6855,1100)),((-4134,1100),(-4134,-2160)),((-3730,-2160),(-6855,-2160)),((-6855,-2160),(-6855,1100)),
 ((3730,1100),(4450,1100)),((4450,1100),(4450,2580)),((3985,-2170),(3985,-4204)),((1110,5558),(1392,5558))]
for a,b in internal:path([a,b],'#77acaf',93)
for x in (-1200.,1200.):
    path([(x,1100),(x+math.copysign(152,x),1100)],trail,142)
for k,r in d['access'].items():
    x,y,_=r['at'];a=math.radians(r['yaw'])
    v=(math.cos(a)*137.,math.sin(a)*137.)
    path([(x-v[0],y-v[1]),(x+v[0],y+v[1])],trail,163)
image.save(art/'T_SiteRadarY01.png',compress_level=6)
# The second texture is a fixed series of upright masks. Sampling by code
# keeps the type sharp and level when turning, without spinning the labels.
codes=sorted(d['buildings'])
assert len(codes)<=16
sprite=Image.new('RGB',(1024,64),'black')
draw=ImageDraw.Draw(sprite)
typeface=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',39)
for j,tag in enumerate(codes):
    a,b,c,e=draw.textbbox((0,0),tag,font=typeface)
    assert c-a<=56 and e-b<=48
    draw.text((64*j+32-(a+c)//2,32-(b+e)//2),tag,font=typeface,fill='white')
sprite.save(art/'T_SiteCodesY01.png',compress_level=6)
print(len(d['paths']),'routes',len(d['access']),'doors',image.size)
