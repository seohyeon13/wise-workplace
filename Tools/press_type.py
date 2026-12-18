"""Typeset fictional Korean workshop markings at native print resolution."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json
out=Path(__file__).resolve().parents[1]/'SourceArt/Press/Patina'
sheet=Image.new('RGB',(2048,2048),(40,40,39))
draw=ImageDraw.Draw(sheet)
ivory=(218,211,188);black=(17,23,29);red=(159,25,14);navy=(21,50,69);yellow=(244,180,27)
def rect(x,y,w,h,c):draw.rectangle((x,y,x+w-1,y+h-1),c)
def text(x,y,t,pt,color=black,anchor='mm'):
    draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',pt),fill=color,anchor=anchor)
def wheel(x,y,r,c):draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
def radial(x,y,a,r):return (x+math.sin(a)*r,y-math.cos(a)*r)
plates=[]
def plate(uv,pos,w,h,face='front'):plates.append([uv,pos,w,h,face])
rect(0,0,688,688,black)
wheel(344,344,321,(177,173,155));wheel(344,344,314,black)
for i in range(120):
    a=i*math.pi/60
    draw.line([radial(344,344,a,266 if i%10==0 else 278 if i%5==0 else 291),radial(344,344,a,304)],fill=ivory,width=7 if i%10==0 else 3)
    if i%10==0:text(*radial(344,344,a,220),str(i*3),43,ivory)
text(344,227,'SPM',30,ivory)
text(344,458,'SF   PRESS',24,ivory)
draw.line([radial(344,344,-.6,265),radial(344,344,math.pi-.6,70)],fill=yellow,width=13)
wheel(344,344,33,ivory);wheel(344,344,21,(86,84,75))
for k in range(4):
    x=704;y=12+k*161
    rect(x,y,600,148,navy)
    rect(x+5,y+5,590,138,ivory)
    rect(x+10,y+10,580,128,navy)
    text(x+149,y+68,'SF',104,ivory)
    text(x+393,y+73,f'CP–0{k+1}',75,ivory)
    rect(1324,y,700,148,black)
    text(1674,y+68,f'SF / PR-0{k+1}     45T',73,ivory)
rect(4,706,794,460,ivory)
rect(14,714,774,97,red)
text(401,756,'위  험     끼임 주의',62,ivory)
draw.polygon([(143,845),(34,1056),(252,1056)],fill=black)
draw.polygon([(143,870),(53,1044),(233,1044)],fill=yellow)
text(143,978,'!',108)
for j,row in enumerate(['프레스 작업 구역','관계자 외 접근 금지','안전 수칙을 준수하세요']):
    text(508,870+j*77,row,37)
text(404,1116,'SAFE FACTORY    /    PRESS LINE     ·     01',29,navy)
rect(812,706,800,460,(171,172,161))
rect(823,718,778,438,black)
text(1211,770,'기 계 식   프 레 스',52,ivory)
for j,row in enumerate(['MODEL      CP  –  045 A','CAPACITY           45  t','SERIES       24 – 0618','PRESS     DIV.           SF']):
    rect(866,824+j*71,688,3,ivory)
    text(1212,857+j*71,row,36,ivory)
rect(1626,706,410,460,navy)
text(1832,776,'MONITOR',44,ivory)
rect(1648,830,365,109,(8,22,31));text(1832,884,'001342',62,(135,230,170))
text(1832,994,'COUNTER',31,ivory);text(1832,1086,'STATUS   ●',36,(150,209,160))
rect(8,1186,1070,236,ivory)
text(544,1244,'프레스 정기 점검 기록표',59)
for j in range(13):
    rect(26+j*85,1300,3,105,navy)
    if j<12:text(69+j*85,1324,str(j+1),30)
    if j<9:text(69+j*85,1376,'○',36,red)
for j in range(3):rect(26,1300+52*j,1024,3,navy)
for i in range(4):
    x=(i%2)*1006+10;y=1440+i//2*290
    rect(x,y,990,275,(209,201,176))
    text(x+228,y+70,['부품 보관','검사 대기','출하 자재','부품 보관'][i],59)
    text(x+707,y+66,f'LOT     SF-{i+22}04',45,navy)
    for j in range(72):
        rect(x+40+j*8,y+129,3+(j*41)%6,104,black)
    text(x+779,y+174,'↑ ↑',65)
    text(x+779,y+231,'THIS SIDE UP',26)
sheet.save(out/'T_Imprint.png')
for k,cy in enumerate([-1100,-400,300,1000]):
    def mark(uv,x,y,z,w,h,face='front'):
        plate(uv,[-640+y,cy-x,z],w,h,face)
    mark([10,10,668,668],0,50.95,219,27.7,27.7,'dial')
    mark([705,13+k*161,597,145],0,47.69,248.8,55,13.2)
    mark([1325,13+k*161,697,145],0,47.46,191,40.2,7.4)
    mark([5,708,790,456],0,51.78,149,32.3,17.8)
    mark([813,708,797,456],-35,46.17,225,21.6,12.2)
    mark([1628,708,405,456],-66,48.53,127,14,12)
    mark([9,1187,1067,232],0,54.02,53,30,7.4)
    mark([5,708,790,456],-70.25,0,196,30,19,'side')
    mark([813,708,797,456],-70.25,0,177,20,11,'side')
    mark([5,708,790,456],70.25,0,196,30,19,'other')
for k,cy in enumerate([-1300,-800,-300,200,700]):
    for j,h in enumerate([12.5,168.5,318.5]):
        for s in [-1,1]:
            n=(k+j+(s>0))%4
            plate([11+(n%2)*1006,1441+n//2*290,986,271],[-984.74,cy+s*68,h+18],32,9)
(out/'plates.json').write_text(json.dumps(plates,indent=1),'utf8')

