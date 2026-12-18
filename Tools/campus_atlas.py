"""Typography for SF equipment, buildings, entrance and campus directories."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
import math
import numpy as np

NAVY='#13324a'
DEEP='#0c263e'
MINT='#006f71'
OCHRE='#bd511f'
GOLD='#ffb927'
WHITE='#f9f9f2'
BLUE='#145780'
BLACK='#161f26'
GRAY='#d7e3e5'
RED='#ba3121'
GREEN='#147357'
W=512
H=256
buildings={
 'A1':('프레스동','PRESS SHOP',BLUE),
 'B1':('조립동','ASSEMBLY',OCHRE),
 'B2':('금형동','TOOLING',OCHRE),
 'C1':('기술사무동','ENGINEERING',NAVY),
 'D1':('출하 물류동','SHIPPING',MINT),
 'D2':('물류센터','DISTRIBUTION',MINT),
 'E1':('동력동','UTILITIES','#455d67'),
 'G1':('정문','MAIN GATE',NAVY),
 'P1':('주차장','PARKING',BLUE),
 'R1':('휴게공원','STAFF GARDEN',GREEN)
}
captions={
 'Lobby':('안내 데스크','RECEPTION',NAVY),'Welcome':('방문객 안내','VISITOR CENTER',NAVY),
 'Club':('임직원 라운지','STAFF LOUNGE',MINT),'Rest':('쉼터','REST AREA',GREEN),
 'Visit':('방문 등록','VISITOR CHECK-IN',NAVY),'Guard':('경비실','SECURITY',NAVY),
 'Line1':('롤러 조립','ROLLER ASSEMBLY',OCHRE),'Line2':('외관 검사','FINAL INSPECTION',OCHRE),
 'Line3':('자동 이송','PART TRANSFER',MINT),'Cell':('자동화 라인','ROBOT CELL  /  B-01',OCHRE),
 'Rack':('완제품 보관','FINISHED GOODS',MINT),'Pickup':('화물 상차','LOADING ZONE',MINT),
 'Main':('정문 방면','MAIN GATE',NAVY),'Park':('단지 안내','SITE DIRECTORY',NAVY),
 'Gate':('세이프팩토리','COMPONENTS   /   INDUSTRIAL PARK',DEEP),
 'Way':('옥외 통로','PEDESTRIAN EXIT',GREEN),'Return':('작업장 입구','EMPLOYEE ENTRY',NAVY),
 'Exit':('나가는 곳','EXIT',GREEN),'Cross':('보행자 우선','SLOW   /   CROSSWALK',BLUE),
 'Meet':('비상 집결지','ASSEMBLY POINT',GREEN),'Bus':('통근버스','SHUTTLE BUS',MINT),
 'Cycle':('자전거 보관소','BICYCLE PARKING',NAVY),'Recycle':('분리수거장','RECYCLING',GREEN),
 'Load':('하역장','FREIGHT ONLY',DEEP),'Team':('생산기술팀','PRODUCTION ENGINEERING',NAVY),
 'Panel':('수배전반','ELECTRICAL',DEEP),'Air':('압축공기','AIR SUPPLY',MINT),
 'Control':('출입 제한','STAFF ONLY',RED),'Check':('제품 검사','INSPECTION   /   R-04',MINT),
 'Driver':('운송관리실','TRANSPORT OFFICE',NAVY),'Parcel':('부품 입고','INBOUND',BLUE),
 'Stock':('자재 창고','STOCKROOM',BLUE),'Dispatch':('출하 대기','OUTBOUND',MINT),
 'DoorIn':('들어오는 곳','ENTRANCE',BLUE),'DoorOut':('나가는 곳','EXIT',MINT),
 'Pumps':('냉각수','CIRCULATION  /  E-14',BLUE),'Entry':('중앙 출입구','MAIN ENTRANCE',NAVY),
 'West':('서쪽 출입구','WEST ENTRANCE',OCHRE),'East':('동쪽 출입구','EAST ENTRANCE',BLUE),
 'Service':('정비실','SERVICE BAY',NAVY),'Quality':('품질기술센터','QUALITY ENGINEERING',BLUE),
 'Delivery':('납품 차량','DELIVERY',MINT),'Storage':('포장 자재','PACKING MATERIALS',MINT),
}
symbols=['Logo','Mark','Truck','Home','TruckTeal','Crate','Barcode','Plate1','Plate2','Plate3','On','Off',
         'Limit','Yield','Stop','Three','Left','Right','Front','Incident','Watch','Warning','Parking','Arrow','Fire',
         'Visitor','Slow','Waiting','Tech','Plant','Solar','Notice','Grid','Safety','Freight','Status','Dry','ReturnBin','Phone',
         'D11','D12','D13','D14','R14','R15','C17','C18','T21','T22','T23','T24','T25','T26','End','Out','Button']
keys=list(buildings)+[k+'chip' for k in buildings]+list(captions)+symbols
assert len(keys)==len(set(keys))<=128,len(keys)
index={k:i for i,k in enumerate(keys)}
def atlas_rect(k):
    i=index[k]
    return ((i%8*W+6)/4096,(i//8*H+6)/4096,((i%8+1)*W-6)/4096,((i//8+1)*H-6)/4096)
@lru_cache(None)
def font(face):
    return ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',176)
def put(im,word,box,c=WHITE,face=None,pad=False):
    if not word:return
    f=font(face or ('malgunbd' if max(map(ord,word))>256 else 'arialbd'))
    a,b,x,y=f.getbbox(word)
    shape=Image.new('L',(x-a+6,y-b+6),0)
    ImageDraw.Draw(shape).text((3-a,3-b),word,fill=255,font=f)
    shape=shape.crop(shape.getbbox())
    x0,y0,x1,y1=map(round,box)
    if pad:
        ratio=min((x1-x0)/shape.width,(y1-y0)/shape.height)
        w,h=max(1,int(shape.width*ratio)),max(1,int(shape.height*ratio))
        x0+=(x1-x0-w)//2;y0+=(y1-y0-h)//2
        x1=x0+w;y1=y0+h
    im.paste(c,(x0,y0,x1,y1),shape.resize((x1-x0,y1-y0),Image.Resampling.LANCZOS))

def logo(d,box,ink=WHITE,fill=GOLD):
    x,y,w,h=box
    def seq(pts):
        return [(round(x+w*a),round(y+h*b)) for a,b in pts]
    d.polygon(seq([(0,1),(0,.38),(.308,.159),(.308,.456),(.61,.233),(.61,.51),(.719,.438),(.759,0),(.938,0),(1,1)]),fill)
    for a in [.113,.399,.687]:
        d.polygon(seq([(a,.637),(a+.177,.637),(a+.177,.813),(a,.813)]),ink)
def arrow(d,x,y,r,angle,col=WHITE):
    a=math.radians(angle)
    d.polygon([(x+r*(u*math.cos(a)-v*math.sin(a)),y+r*(u*math.sin(a)+v*math.cos(a))) for u,v in
               [(-.86,-.19),(.11,-.19),(.11,-.61),(.92,0),(.11,.61),(.11,.19),(-.86,.19)]],col)
def make_card(k):
    im=Image.new('RGB',(W,H),NAVY)
    d=ImageDraw.Draw(im)
    def color(c):d.rectangle((0,0,W,H),fill=c)
    def draw(w,b,c=WHITE,face=None,fit=False):put(im,w,b,c,face,fit)
    if k in buildings:
        title,sub,c=buildings[k]
        color(c);d.rectangle((17,18,139,238),fill=GOLD)
        draw(k,(27,61,129,176),DEEP)
        draw(title,(158,45,min(484,163+98*len(title)),147))
        draw(sub,(160,181,min(485,160+24*len(sub)),209),GRAY)
    elif k.endswith('chip'):
        code=k[:-4]
        color(buildings[code][2]);draw(code,(67,31,447,199))
        d.rectangle((65,212,448,227),fill=GOLD)
    elif k in captions:
        t,s,c=captions[k];color(c)
        d.rectangle((22,34,32,220),fill=GOLD)
        draw(t,(60,37,min(484,60+105*len(t)),147))
        draw(s,(61,182,min(481,62+25*len(s)),213),GRAY)
    elif k in ('Logo','Home','Truck','TruckTeal','Plant'):
        paper=k in ('Truck','Home')
        bg=WHITE if paper else MINT if k=='TruckTeal' else DEEP
        ink=DEEP if paper else WHITE
        color(bg);logo(d,(26,56,92,137),bg,OCHRE if paper else GOLD)
        draw('SAFE FACTORY' if k not in ('Truck','TruckTeal') else 'SF LOGISTICS',(143,58,486,142),ink)
        draw('MOBILITY    /    COMPONENTS' if k not in ('Truck','TruckTeal') else 'INDUSTRIAL  TRANSPORT',(147,168,446,194),MINT if paper else GRAY)
    elif k=='Mark':
        color(DEEP);logo(d,(40,50,177,158),DEEP,GOLD);draw('SF',(247,54,473,196))
    elif k in ('Three','Limit'):
        color(WHITE);d.ellipse((14,9,497,246),outline=RED,width=19)
        draw('20' if k=='Limit' else '10',(88,62,423,186),BLACK)
    elif k in ('Stop','Yield','Slow'):
        color(RED if k!='Slow' else GOLD)
        d.rounded_rectangle((16,13,495,242),radius=21,outline=WHITE if k!='Slow' else BLACK,width=5)
        draw(dict(Stop='정 지',Yield='양 보',Slow='서 행')[k],(85,42,427,148),WHITE if k!='Slow' else BLACK)
        draw(dict(Stop='STOP',Yield='YIELD',Slow='SLOW')[k],(128,174,382,209),WHITE if k!='Slow' else BLACK)
    elif k in ('On','Off','Button'):
        color(BLACK)
        col='#75e699' if k!='Off' else '#f25330'
        d.rectangle((16,20,494,231),outline='#586e79',width=7)
        draw(dict(On='진 입',Off='대 기',Button='운전 중')[k],(74,49,439,168),col)
        for y in range(25,230,7):d.line((20,y,490,y),fill='#203134')
        draw('SF   CONTROL    /    01',(89,187,410,216),col)
    elif k in ('Left','Right','Front','Out','End','Arrow'):
        color(GREEN if k in ('End','Out') else NAVY)
        arrow(d,254,125,111,dict(Left=180,Right=0,Front=-90,Arrow=-90,Out=90,End=0)[k],WHITE)
    elif k in ('Crate','Barcode','Dry','ReturnBin','Phone'):
        color('#e2e0d1')
        d.rectangle((22,22,490,230),outline=NAVY,width=4)
        d.rectangle((22,22,490,73),fill=NAVY)
        draw('SF  |  PARTS   /  042',(38,32,312,61))
        draw(dict(Crate='BR-0412',Barcode='A-08  024',Dry='B-03  069',ReturnBin='RT-1501',Phone='C-01  712')[k],(51,91,407,151),BLACK)
        rng=np.random.default_rng(412)
        x=51
        while x<459:
            w=rng.integers(2,9);d.rectangle((x,172,x+w,212),fill=BLACK);x+=w+rng.integers(2,9)
    elif k.startswith('Plate'):
        color('#f3bd27' if k=='Plate1' else '#eeeee2')
        d.rounded_rectangle((13,14,499,242),11,outline=BLACK,width=6)
        draw(dict(Plate1='87바 4128',Plate2='145가 8301',Plate3='92나 2079')[k],(38,56,468,202),BLACK)
    elif k in ('Watch','Warning','Incident','Safety','Freight'):
        color(GOLD)
        d.polygon([(29,177),(108,39),(193,177)],fill=BLACK)
        d.polygon([(50,164),(108,69),(171,164)],fill=GOLD)
        draw('!',(99,94,118,151),BLACK)
        draw(dict(Watch='차량 주의',Warning='고압 주의',Incident='진입 금지',Safety='안전 제일',Freight='상차 중')[k],(210,66,476,152),BLACK)
        draw('SAFE  FACTORY     /     EHS',(211,183,462,207),BLACK)
    elif k in ('Waiting','Visitor','Parking','Fire'):
        color(BLUE if k!='Fire' else RED)
        draw('P' if k!='Fire' else '소화전',(31,57,201,186))
        d.rectangle((223,30,229,225),fill=WHITE)
        draw(dict(Parking='주차',Visitor='방문객',Waiting='대기',Fire='119')[k],(256,62,481,187))
    elif k in ('Tech','Grid','Solar','Notice','Status'):
        color('#e2e9e9')
        d.rectangle((9,10,505,55),fill=MINT)
        draw(dict(Tech='생산 현황',Grid='배차 계획',Solar='발전 현황',Notice='공지 사항',Status='설비 점검표')[k],(24,18,240,45))
        for j in range(5):
            y=65+j*36
            d.rectangle((21,y,490,y+30),fill='#f8f9f7' if j%2 else '#cddddd')
            draw(['A - 1','A - 2','B - 1','B - 2','C - 1'][j],(30,y+6,102,y+23),NAVY)
            draw(str(1247*(j+1)),(222,y+6,301,y+25),BLACK)
            d.rectangle((407,y+2,487,y+29),fill=MINT if j!=3 else OCHRE)
            draw('OK' if j!=3 else 'WAIT',(418,y+8,471,y+24))
    else:
        color(NAVY if not k.startswith('D') else MINT)
        draw(k[:1]+' - '+k[1:],(61,50,443,194))
        d.rectangle((59,211,451,220),fill=GOLD)
    return im
def export(path):
    atlas=Image.new('RGB',(4096,4096),DEEP)
    for i,k in enumerate(keys):atlas.paste(make_card(k),((i%8)*W,(i//8)*H))
    atlas.save(path)
    print('Print plates',len(keys),path)
if __name__=='__main__':
    export(Path(__file__).resolve().parents[1]/'SourceArt/Press/Campus/T_YardGuideY01.png')
