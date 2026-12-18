"""Original, local Korean shop graphics, packed into one texture."""
from flow_geo import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import random
def make():
    rng=random.Random(745)
    sheet=Image.new('RGB',(2048,2048),'#d7d2c4')
    g=ImageDraw.Draw(sheet)
    navy='#193440';yellow='#ebb42f';paper='#e7e5d9';black='#191d1f';green='#235245';red='#922d22'
    @lru_cache(None)
    def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
    for i,key in enumerate(cards):
        ox=(i%4)*512;oy=round((i//4)*2048/12)
        def rect(x,y,w,h,c):g.rectangle((ox+x,oy+y,ox+x+w-1,oy+y+h-1),fill=c)
        def text(x,y,msg,size,col=black,anchor='mm'):g.text((ox+x,oy+y),msg,fill=col,anchor=anchor,font=font(size))
        def disc(x,y,r,c):g.ellipse((ox+x-r,oy+y-r,ox+x+r,oy+y+r),fill=c)
        def stripe(col):
            rect(0,0,512,170,col)
            for s in [-1,1]:
                for j in [23,142]:
                    disc(256+s*236,j,5,'#b3b0a3')
                    disc(256+s*236,j,3,'#604d41')
        names={'Spool':('SF–R   210',navy,paper),'Stamp05':('SF   HCP-110',red,paper),
        'Stamp06':('SF   HP-60',paper,navy),'Part':('BR–0412',paper,navy),
        'Quality':('초  품  검  사',navy,paper),'Tooling':('금 형 관 리',paper,green),
        'QC':('품 질 검 사',paper,navy),'Assembly':('부 품 조 립',paper,green),
        'Stock':('부품 보관',paper,navy),'Pallet':('포장 자재',navy,paper),'Dies':('금 형 보 관',paper,navy),
        'Return':('철 스크랩',paper,green),'Packing':('검사 · 포장',paper,green),
        'ZoneA':('단발 프레스',paper,navy),'ZoneB':('자동 프레스',paper,navy),
        'ZoneC':('2차 성형',paper,navy),'ZoneD':('조 립 라 인',paper,green),
        'Dispatch':('출 하 대 기',paper,'#356050'),'Receive':('강 판 입 고',paper,navy),
        'Stack':('SF   E-12',black,yellow),'Lift':('SF 12',yellow,black),'Way':('출 입 문',paper,green),
        'Exit':('비 상 구',paper,green),'Socket':('FAN',paper,navy),'Manual':('작업대',navy,paper),
        'Oil':('급유 점검',paper,green),'Room':('제어반',paper,navy),
        'Red':('윤활유 보관',paper,navy),'Tag':('SF',paper,navy),
        'Kit':('개인 보호구 보관대',paper,green),'Hold':('보호구',navy,paper)}
        if key in names:
            s,fg,bg=names[key]
            stripe(bg);size=92
            while font(size).getlength(s)>434:size-=2
            text(256,78,s,size,fg)
            continue
        if key in ('Status','Scale','Table'):
            stripe('#162323')
            if key=='Table':
                rect(17,11,478,34,'#235272')
                text(27,25,'BR-0412     /     치수 검사',22,paper,'lm')
                for row,(desc,number) in enumerate([('A', '69.472'),('B','23.817'),('C','12.903')]):
                    y=64+row*34
                    rect(19,y-14,114,29,'#365055')
                    text(76,y,desc,26,paper);text(255,y,number,29,'#d7e6e5')
                    rect(403,y-14,85,29,'#286f5a')
                    text(445,y,'OK',22,paper)
            else:
                text(47,40,'DIGITAL  SCALE' if key=='Scale' else 'HEIGHT  GAUGE',26,'#a7c5bc','lm')
                rect(28,63,449,82,'#283d30')
                text(228,99,'46.75' if key=='Scale' else '23.817',76,'#c5f8ac')
                text(417,113,'kg' if key=='Scale' else 'mm',32,'#b8efbb')
        elif key in ('Program','Coil','Gauge','Wrap','Tooling'):
            desc,a,b,c={'Program':('AUTO PRESS 05','00482','23.8','#24627b'),
                        'Coil':('REEL','012','20.4','#26746c'),
                        'Gauge':('FEED','080','13.2','#685a31'),
                        'Wrap':('STRAP','095','18.0','#315c76'),
                        'Tooling':('HYDRAULIC 06','00137','16.1','#465c68')}[key]
            stripe('#15222a')
            rect(19,13,473,25,c);text(26,24,'SF    /    '+desc,17,paper,'lm')
            rect(23,43,172,87,'#294550')
            for j in range(4):rect(201,46+j*21,86,15,['#426354','#6f6631'][j%2])
            text(110,81,a,51,'#a2d9c7')
            text(391,84,b,54,'#d8ecba')
            for j in range(7):rect(24+68*j,138,60,18,('#325b5f' if j%3!=1 else '#476687'))
        elif key=='Electrical':
            stripe(yellow)
            def poly(q,c):g.polygon([(ox+x,oy+y) for x,y in q],fill=c)
            poly([(256,12),(457,149),(55,149)],black)
            poly([(256,27),(414,140),(98,140)],yellow)
            poly([(278,41),(195,93),(247,93),(211,132),(327,73),(266,73)],black)
        elif key=='Caution':
            stripe(paper);rect(15,13,482,51,red)
            text(256,34,'주   의',38,paper);text(257,105,'끼임 위험',54,red)
        elif key=='Orange':
            stripe('#eee9d6');rect(6,9,500,42,navy);text(256,28,'윤 활 유',30,paper)
            text(256,81,'SF   /   LUBRICANT',38,navy)
            rect(6,108,500,7,red)
            text(256,130,'상품 관리 번호     L-243 03',20,navy)
        elif key=='Dial':
            stripe('#e6e0c9')
            for j in range(61):
                a=j*pi/40.+pi*.75
                for k in range(7 if j%5 else 12):
                    disc(256+2.06*(70-k)*cos(a),85+(70-k)*sin(a),1.2 if j%5 else 2,black)
            for j in range(7):
                a=j*pi/4+pi*.75;text(256+101*cos(a),85+51*sin(a),str(5*j),15)
            text(256,113,'SF',15);text(258,131,'kN',12)
            g.line((ox+256,oy+85,ox+333,oy+41),red,5)
        elif key=='Board':
            stripe('#e4e1d8');rect(17,15,481,23,navy);text(257,24,'공정  점검  기록표',19,paper)
            rect(23,45,465,15,'#afc4cc')
            for j in range(8):rect(23,45+14*j,465,1,'#4c5253')
            for j in range(11):rect(24+46*j,45,1,99,'#4c5253')
            for j in range(10):
                text(46+j*46,51,['설비','1','2','3','4','5','6','7','8','확인'][j],10)
                for k in range(5):
                    text(46+j*46,66+14*k,'SF-0'+str(k+1) if j==0 else ('✓' if j<7 else ''),10,red if k%3==0 else navy)
            disc(448,118,10,red);disc(448,118,8,paper);text(448,117,'검',12,red)
        else:
            stripe(paper)
            title={'Shipment':'납 품 표','Steel':'냉연 강판','Lot':'부품 식별표','Release':'출하 검사 완료','StampData':'SF PRECISION   /  110','Coil':'COIL'}.get(key,'SF   /   PARTS')
            rect(15,12,482,45,green if key=='Release' else navy)
            text(256,31,title,32,paper)
            text(30,82,'BR-0412   /   P–05',25,black,'lm')
            text(477,83,'26.12',25,navy,'rm')
            for j in range(54):rect(26+5*j,106,rng.randint(1,4),37,black)
            text(405,125,'QC  02',22,navy)
    sheet.save(out/'T_FlowInkC.png')
if __name__=='__main__':make()

