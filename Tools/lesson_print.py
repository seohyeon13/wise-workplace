"""Original Korean plate artwork and enamel markings for the CP-02 game model."""
from flow_layout import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
ref=art/'Lesson'
ref.mkdir(exist_ok=True)
# Isolated texture regions with gutters. The atlas is authored at double size.
areas={'dial':(5,5,476,476),'paper':(488,6,298,534),'lock':(795,7,222,282),
       'identity':(5,491,468,114),'light':(796,300,220,74),
       'power':(796,385,220,79),'asset':(5,618,450,130),'control':(6,765,449,249),
       'danger':(810,482,194,176),'rule':(466,692,550,157),'cut':(466,862,550,152),
       'seal':(486,551,309,119)}
areas.update({'id2':areas['identity'],'id1':areas['rule'],'id3':areas['cut'],'id4':areas['seal']})
for i in range(9):
    areas['button'+str(i)]=(6+i%3*150,767+i//3*61,142,53)
areas['count']=(7,951,441,68)
@lru_cache(None)
def face(n,bold):
    return ImageFont.truetype('C:/Windows/Fonts/malgun'+('bd' if bold else '')+'.ttf',int(n*2))
def paint(ver):
    atlas=Image.new('RGB',(2048,2048),'#b6b6aa')
    g=ImageDraw.Draw(atlas)
    black='#1b2224';pale='#efece0';white='#faf8f2';red='#ac2018';yellow='#f5c833'
    ox=oy=w=h=0
    def r(a,b,c,d,t):
        g.rectangle((round(2*(ox+a)),round(2*(oy+b)),round(2*(ox+c)),round(2*(oy+d))),fill=t)
    def region(key,t):
        nonlocal ox,oy,w,h
        ox,oy,w,h=areas[key]
        r(-3,-3,w+3,h+3,t)
    def txt(x,y,value,size,c=black,b=True):
        f=face(size,b)
        l,t,a,d=g.textbbox((0,0),value,font=f)
        assert a-l<2*w-2,(value,a-l,w)
        g.text((round(2*(ox+x)-(a+l)*.5),round(2*(oy+y)-(t+d)*.5)),value,font=f,fill=c)
    region('dial',yellow)
    txt(238,34,'I   ON',33)
    txt(31,232,'O',33)
    txt(31,264,'OFF',16)
    txt(66,441,'QS 1',23)
    txt(390,441,'MAIN',23)
    for a in range(0,91,15):
        b=math.radians(a)
        rad=5 if a in (0,90) else 1.65
        x=238-177*math.cos(b);y=238-177*math.sin(b)
        g.ellipse(((ox+x-rad)*2,(oy+y-rad)*2,(ox+x+rad)*2,(oy+y+rad)*2),fill=black)
    region('paper',pale)
    r(6,6,292,530,black);r(9,9,289,527,pale)
    r(13,46,285,144,red)
    txt(149,95,'위   험',58,white)
    txt(149,198,'정비 중',57)
    txt(149,273,'조작 금지',50,red)
    r(24,328,274,332,black)
    txt(149,366,'프레스    CP-02',29)
    txt(149,418,'시설보전팀',32)
    r(18,460,280,519,red)
    txt(149,488,'DO NOT OPERATE',25,white)
    region('lock',pale)
    r(6,6,216,100,black)
    g.ellipse(((ox+11)*2,(oy+14)*2,(ox+211)*2,(oy+92)*2),fill=red,outline=white,width=3)
    txt(111,53,'DANGER',31,white)
    txt(111,139,'LOCKED',35)
    txt(111,183,'OUT',36)
    txt(111,246,'조작 금지',32,red)
    region('light',black);txt(110,38,'전 원',38,white)
    region('power',yellow);txt(110,39,'비상 정지',33,black)
    region('asset','#b2b4ad')
    txt(224,27,'SF    CONTROL    /    PRESS',21)
    r(7,47,443,49,black)
    txt(225,86,'주전원 개폐기     QS 1',26)
    for i,k in enumerate(['금 형','이 송','윤 활','단 동','연 속','복 귀','준 비','기 동','정 지']):
        region('button'+str(i),'#212628')
        txt(71,27,k,33,pale)
    region('count','#172021');txt(220,34,'STROKE   COUNTER',34,'#dadbd1')
    region('danger',black)
    for pad,col in [(10,yellow)]:
        g.polygon([(2*(ox+x),2*(oy+y)) for x,y in [(97,15),(178,164),(16,164)]],fill=col)
    g.polygon([(2*(ox+x),2*(oy+y)) for x,y in [(100,52),(82,111),(101,108),(91,152),(121,90),(100,93),(118,52)]],fill=black)
    for i in range(1,5):
        region('id'+str(i),['','#213537','#1a3036','#24323c','#273732'][i])
        txt(w*.279,h*.496,'CP–0'+str(i),int(w*.128),pale)
        r(w*.544,h*.13,w*.549,h*.85,'#95aaa7')
        txt(w*.779,h*.5,'주 전 원',int(w*.083),pale)
    atlas.save(ref/('T_Cabinet'+ver+'.png'))
if __name__=='__main__':paint('A')
