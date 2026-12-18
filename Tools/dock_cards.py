"""Original dock plate layouts. 4 by 10 print atlas shared by vehicle and bay."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache

BLUE='#152f3e'
INK='#102d36'
DEEP='#0d5355'
TEAL='#087872'
GOLD='#ffbc26'
WHITE='#fcfbee'
WHITE2='#e6eeea'
RED='#b7321a'
BLACK='#181e22'
W,H=512,320
@lru_cache(None)
def font(name):
    return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',152)
def page(rev):
    image=Image.new('RGB',(W*4,H*10),BLUE)
    def card(n,background=BLUE):
        nonlocal cell,pen
        cell=Image.new('RGB',(W,H),background)
        pen=ImageDraw.Draw(cell)
    def fill(box,c):pen.rectangle(box,fill=c)
    def rect(box,c,weight=3):pen.rectangle(box,outline=c,width=weight)
    def text(word,box,c=WHITE,face=None):
        face=face or ('malgunbd' if max(map(ord,word))>512 else 'arialbd')
        f=font(face)
        x0,y0,x1,y1=f.getbbox(word)
        mask=Image.new('L',(x1-x0+6,y1-y0+6),0)
        ImageDraw.Draw(mask).text((3-x0,3-y0),word,fill=255,font=f)
        mask=mask.crop(mask.getbbox()).resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
        cell.paste(c,box,mask)
    def save(n):image.paste(cell,(n%4*W,n//4*H))
    def arrow(x,y,w,c=GOLD,ang=0):
        import math
        a=math.radians(ang)
        # Layout is stretched horizontally on wayfinding plates.
        shape=[(-.94,-.21),(.18,-.21),(.18,-.61),(.99,0),(.18,.61),(.18,.21),(-.94,.21)]
        pen.polygon([(x+w*(i*math.cos(a)-j*math.sin(a)),y+2.79*w*(i*math.sin(a)+j*math.cos(a))) for i,j in shape],fill=c)
    cell=pen=None
    for i,label,foot in [(0,'출하 물류동','SHIPPING   /   FL-01'),(1,'지게차 작업장','SHIPPING   /   FL-01'),(2,'출하 물류동','SHIPPING  &  LOGISTICS'),(4,'프레스 작업장','PRESS  HALL')]:
        card(i,DEEP if i in (0,4) else BLUE)
        fill((14,34,21,286),GOLD)
        text(label,(45,46,378,184))
        text(foot,(47,217,323,265),WHITE2)
        if i==2:
            fill((401,32,498,282),GOLD)
            text('D1',(413,66,488,241),INK)
        else:arrow(441,153,51,GOLD,-31 if i==1 else -90)
        save(i)
    for i,label in ((3,'지게차 운행 구역'),(19,'차량 통로 · 출입 금지'),(29,'작동 중 접근 금지')):
        card(i,GOLD)
        rect((11,15,500,304),BLACK,6)
        pen.polygon([(30,241),(74,48),(119,241)],fill=BLACK)
        text('!',(68,108,81,222),GOLD)
        text(label,(135,65,477,239),BLACK)
        save(i)
    card(5)
    text('E 18',(44,38,471,182),GOLD,'impact')
    fill((43,205,467,212),GOLD)
    text('ELECTRIC',(44,232,465,276))
    save(5)
    for i,label in ((6,'SAFE FACTORY'),(7,'FL-01'),(10,'FL-01'),(11,'SF    FL-01'),(18,'1 8 0 0   kg')):
        card(i,BLACK if i==7 else INK)
        if i==10:rect((14,18,497,301),'#669088',5)
        text(label,(40,58,472,260),GOLD if i in (7,18) else WHITE)
        save(i)
    card(8,'#06141c')
    text('FL-01',(33,22,169,57),'#badce6')
    text('E 18',(359,20,477,57),WHITE)
    text('READY',(41,102,263,159),'#52edbf')
    text('84%',(338,113,478,162),'#fcde7d')
    for j in range(12):
        fill((36+37*j,211,68+37*j,261),'#29c3a9' if j<10 else '#1d4b51')
    save(8)
    card(9,GOLD)
    pen.polygon([(36,128),(253,18),(474,128)],fill=INK)
    text('!',(221,53,294,113),GOLD)
    text('주의',(42,154,466,223),INK)
    for j in range(5):fill((32+95*j,253,91+95*j,286),INK)
    save(9)
    for i,name,lot in ((12,'BR-0412','A-07'),(13,'BR-0412','A-08'),(15,'SF / 0412','LOT')):
        card(i,WHITE)
        fill((9,9,501,84),INK if i!=13 else DEEP)
        text('SF   |   출하품',(25,23,253,65))
        text(lot,(342,22,473,63))
        text(name,(34,110,466,177),BLACK)
        x=32
        for k in range(74):
            w=2+(i*77+k**2*3117)%8
            if k%2==0:fill((x,208,x+w,262),BLACK)
            x+=w+1
            if x>473:break
        text('2026  12  15     04  120  010',(63,271,414,292),INK)
        save(i)
    card(14,'#d5af7f')
    for x in (123,371):
        pen.polygon([(x-79,111),(x,32),(x+79,111)],fill=INK)
        fill((x-24,106,x+24,214),INK)
    fill((41,246,468,274),INK)
    save(14)
    for i,label in ((16,'공 급'),(17,'출 하')):
        card(i,DEEP if i==16 else BLUE)
        text(label,(41,48,314,246))
        arrow(414,154,66)
        save(i)
    for i,name,caption in ((20,'팔레트 공급','PICK  UP'),(21,'출하 이송','DROP  OFF'),(22,'공급구','INFEED'),(23,'출하구','OUTFEED')):
        card(i,DEEP if i%2==0 else BLUE)
        fill((14,17,117,303),WHITE2 if i%2==0 else GOLD)
        text('AB'[i%2],(29,57,101,265),INK)
        text(name,(146,48,475,176))
        text(caption,(149,215,394,263),WHITE2)
        save(i)
    for i,name in ((24,'R1    /    BR-0412'),(25,'R2    /    ST-0118'),(26,'R3    /    PK-0104'),(27,'A 구역   01'),(28,'B 구역   02')):
        card(i,INK if i>=27 else WHITE2)
        text(name,(23,58,482,258),GOLD if i>=27 else INK)
        save(i)
    for k in range(6):
        card(30+k,INK)
        text(('A' if k<3 else 'B')+' 구역   0'+str(k%3+1),(29,57,481,255),GOLD)
        save(30+k)
    output=Path(__file__).resolve().parents[1]/'SourceArt'/'Press'/'Crew'
    tag='T_Dock'+rev
    image.save(output/(tag+'.png'))
    return tag
if __name__=='__main__':
    print(page('F01'))
