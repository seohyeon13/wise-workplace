"""Original artwork for scale prints, etched legend strips and stamped data
plates on the real-time equipment. The hands, screws, glass, bezels and cases
are separate geometry. Bench readings are simulated, not operating limits.
"""
from functools import lru_cache
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageFont,ImageDraw

FONTS=Path('C:/Windows/Fonts')
@lru_cache(128)
def typeface(w,bold=False,korean=False,mono=False):
    name=('malgunbd' if bold else 'malgun') if korean else (
           'consolab' if bold else 'consola') if mono else ('arialbd' if bold else 'arial')
    return ImageFont.truetype(str(FONTS/(name+'.ttf')),max(int(w),6))
def label(d,x,y,txt,size,c='#16242f',bold=True,anchor='mm',limit=999,mono=False):
    s=str(txt)
    f=typeface(size,bold,not s.isascii(),mono)
    if f.getlength(s)>limit:
        f=typeface(size*limit/f.getlength(s),bold,not s.isascii(),mono)
    d.text((x,y),s,c,font=f,anchor=anchor)

# Numbers count major divisions. +X is the dial's normal, 0 degrees is noon.
# No instructions, safe zones, maker trademarks or regulatory markings.
SCALES={
 'pressure':('PRESSURE','bar',0,10,5,10,-135.,135.,'PG  160'),
 'temp':('TEMPERATURE','°C',0,120,6,10,-135.,135.,'TI  160'),
 'flow':('FLOW','L/min',0,100,5,10,-135.,135.,'FI  100'),
 'supply':('DELIVERY','MPa',0,25,5,10,-135.,135.,'PG  100'),
 'water':('FLOW','m³/h',0,50,5,10,-135.,135.,'FI  160'),
 'rpm':('SPEED','r/min',0,1500,5,10,-135.,135.,'SI  144'),
 'voltage':('VOLTAGE','V',0,60,6,10,-108.,108.,'DC  096'),
 'load':('LOAD','A',0,600,6,10,-108.,108.,'AC  144'),
 'drop':('DIFF. PRESS.','Pa',0,500,5,10,-135.,135.,'DP  150'),
 'vacuum':('VACUUM','kPa',-100,0,5,10,-135.,135.,'PI  100'),
 'stage':('OUTPUT','%',0,100,5,10,-135.,135.,'FI  100'),
 'indicator':('COMPARATOR','0.01 mm',0,100,10,10,-180.,180.,'DT  80'),
 'portable':('PRESSURE','bar',0,6,6,5,-135.,135.,'PG  063'),
 'air':('AIR','MPa',0,1.,5,10,-135.,135.,'PG  063'),
}
def sweep(kind,percent):
    lo,hi=SCALES[kind][6:8]
    return lo+(hi-lo)*percent*.01

@lru_cache(24)
def dial_paper(kind):
    legend,unit,lo,hi,steps,sub,start,end,model=SCALES[kind]
    w=864
    c=w/2
    v,u=np.ogrid[-1.:1.:complex(w),-1.:1.:complex(w)]
    p=np.hypot(u,v)
    # The reveal and foil are outside the printed dial. Keep the ink black
    # at normal incidence and grade just the last millimetres by the seal.
    a=np.clip((p-.76)/.24,0.,1.)
    noise=np.random.default_rng(11).normal(0.,2.35,(w,w))
    lum=238.+noise+6.*u-2.*v-9.*p-42.*a**2.61-11.*a*(1.-v)
    bg=np.clip(lum[:,:,None]+np.array([.3,1.,0.]),0,255).astype('u1')
    img=Image.fromarray(bg)
    d=ImageDraw.Draw(img)
    ink=(16,24,30)
    mid=(40,51,58)
    def xy(a,r):
        return (c+c*math.sin(math.radians(a))*r,c-c*math.cos(math.radians(a))*r)
    def arc(radius,t0,t1,color,width):
        h=radius*c
        d.arc((c-h,c-h,c+h,c+h),start=t0-90,end=t1-90,fill=color,width=width)
    comparator=kind=='indicator'
    arc(.931,start,end,'#353e43',2)
    for j in range(1+steps*sub):
        a=start+(end-start)*j/(steps*sub)
        ismain=j%sub==0
        medium=sub%2==0 and j%(sub//2)==0
        length=.148 if ismain else .109 if medium else .065
        thick=10 if ismain else 6 if medium else 4
        d.line([xy(a,.922),xy(a,.922-length)],fill=ink,width=thick)
        if ismain and (not comparator or j<steps*sub):
            val=lo+(hi-lo)*(j/(steps*sub))
            word=('%g'%val)
            if comparator:word=str((j+50)%100)
            label(d,*xy(a,.646 if len(word)<3 else .625),word,59 if len(word)<4 else 48,ink)
    for a in [start,end]:
        d.ellipse((xy(a,.831)[0]-5,xy(a,.831)[1]-5,xy(a,.831)[0]+5,xy(a,.831)[1]+5),fill=ink)
    label(d,c,c*.614,'SF',41,'#123e58')
    d.line((c-68,c*.68,c+68,c*.68),fill='#22536b',width=3)
    label(d,c,c*.758,legend,23,mid,True,limit=220)
    if comparator:
        label(d,c,c*1.369,unit,31,ink)
        label(d,c,c*1.473,model,20,mid,False,mono=True)
    else:
        label(d,c,c*1.491,unit,51 if len(unit)<4 else 41,ink)
        label(d,c,c*1.68,model,23,mid,False,mono=True)
        label(d,c,c*1.778,'SERIES    2',18,mid,False,mono=True)
        d.line((c-86,c*1.59,c+86,c*1.59),fill='#647781',width=2)
    return img.resize((406,406),Image.Resampling.LANCZOS)

def brushed(width,height,tone=(190,197,202),strength=1.):
    rng=np.random.default_rng(width*128+height)
    grain=rng.normal(0.,1.37,(height,1))+rng.normal(0.,2.7,(height,width))
    x=np.linspace(-1.,1.,width)
    grain+=9.*np.exp(-np.power((x+.28)*3,2))-6.*x
    return Image.fromarray(np.clip(np.asarray(tone)+(strength*grain)[:,:,None],0.,255.).astype('u1'))

def dataplate(asset,title,lines):
    w,h=644,350
    im=brushed(w,h);d=ImageDraw.Draw(im)
    ink='#1e282a'
    d.rounded_rectangle((9,8,w-10,h-9),radius=12,outline=ink,width=3)
    d.rectangle((22,21,622,85),fill='#1c3945')
    label(d,39,53,'SF',41,'#f6f6ef',True,'lm')
    label(d,113,54,title,29,'#f6f6ef',True,'lm',326)
    label(d,606,54,asset,29,'#eaf1ef',True,'rm',159,True)
    for i,(first,second) in enumerate(lines[:4]):
        y=118+i*48
        d.line((29,y+24,616,y+24),fill='#52646a',width=2)
        d.line((224,y-24,224,y+24),fill='#52646a',width=2)
        label(d,41,y,first,24,ink,False,'lm',170)
        label(d,241,y,second,27,ink,True,'lm',355,True)
    for i in range(68):
        u=39+i*4
        d.line((u,297,u,324),fill=ink,width=1+((i*19+i*i)%3))
    label(d,610,310,'SERIAL    '+asset+'     REV 02',21,ink,True,'rm',271,True)
    return im.resize((322,175),Image.Resampling.LANCZOS)

def strip_print(a,b='',tone='paper'):
    colors={'paper':((232,233,227),'#202a32','#285369'),'blue':((20,57,76),'#f1f0e5','#84bac4'),
       'black':((34,39,42),'#efefea','#77bdb8'),'gold':((249,175,31),'#282829','#3c3b3c'),
       'white':((240,242,240),'#2b3537','#685735'),'red':((154,36,27),'#fff9ed','#ffdc86'),
       'metal':((191,194,190),'#152325','#28424c'),'green':((12,81,68),'#f8f9f5','#ffda86')}
    bg,c,border=colors[tone]
    w,h=444,136 if b else 96
    im=brushed(w,h,bg,.32 if tone!='metal' else 1.)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,w-5,h-6),radius=7,outline=border,width=2)
    label(d,w/2,45 if b else 47,a,53 if b else 54,c,True,limit=w-38)
    if b:label(d,w/2,100,b,29,border,True,limit=w-40,mono=True)
    return im.resize((222,h//2),Image.Resampling.LANCZOS)
class PrintStock:
    # Short shelves for equipment tags and separate full-size gauge faces
    # keep local texture derivatives stable near a narrow metal bezel.
    def __init__(self):
        self.w,self.h=3072,3072
        self.sheet=Image.new('RGB',(self.w,self.h),'#3b454a')
        self.rows=[]
        self.bottom=6
        self.uvs={}
    def token(self,key,fn):
        if key in self.uvs:return self.uvs[key]
        pic=fn()
        w,h=pic.size
        row=next((r for r in self.rows if r[2]==h and r[0]+w+7<self.w),None)
        if row is None:
            row=[6,self.bottom,h]
            self.rows.append(row)
            self.bottom+=h+11
            if self.bottom>=self.h:raise ValueError(('print atlas capacity',self.bottom,len(self.uvs),key))
        x,y,_=row
        row[0]+=w+11
        self.sheet.paste(pic,(x,y))
        uv=((x+.5)/self.w,(y+.5)/self.h,(x+w-.5)/self.w,(y+h-.5)/self.h)
        self.uvs[key]=uv
        return uv

def thermal_warning():
    # Original pictogram for the actual curved tank's flat warning carrier.
    im=brushed(908,272,(249,176,21),.45)
    d=ImageDraw.Draw(im)
    ink='#221e1e'
    d.rounded_rectangle([4,3,903,267],radius=13,width=6,outline=ink)
    for a,b,c in [((136,29),(240,222),(32,222))]:
        d.line([a,b,c,a],ink,12,joint='curve')
    d.line((78,190,194,190),ink,12)
    for j in range(3):
        p=[(102+j*33+7*math.sin(t*.088),t) for t in range(100+19*(j!=1),173)]
        d.line(p,ink,8)
    label(d,556,93,'고온 응축수 주의',77,ink,True,limit=592)
    d.line((276,164,852,164),ink,3)
    label(d,561,207,'HOT CONDENSATE',45,ink,True,limit=567,mono=True)
    return im.resize((448,136),Image.Resampling.LANCZOS)
def return_panel(ready):
    im=Image.new('RGB',(796,450),'#0b222b')
    d=ImageDraw.Draw(im)
    dark='#12343f';white='#c6dfdc';light='#6edbd2'
    point='#6ff0ac' if ready else '#ffa941'
    d.rectangle((0,0,796,68),fill='#2c505d')
    label(d,21,32,'AC-02     /     회수 계통',35,white,True,'lm')
    label(d,767,34,'LOCAL    02',27,'#a4c6cf',True,'rm',mono=True)
    for i,(code,unit,a,b,k) in enumerate([('PI 23-1','bar','2.60','0.00',.26),('TI 23-1','°C','96.0','24.0',.8)]):
        x=22+384*i
        d.rounded_rectangle((x,86,x+363,322),radius=8,fill=dark,outline='#356071',width=3)
        label(d,x+22,122,code,34,light,True,'lm',mono=True)
        label(d,x+328,124,unit,35,white,True,'rm')
        label(d,x+333,207,b if ready else a,98,point,True,'rm',300,True)
        d.rectangle((x+23,274,x+330,292),fill='#08191f')
        t=(i*.2) if ready else k
        if t>0:d.rectangle((x+23,274,x+23+307*t,292),fill=point)
        for u in range(11):d.line((x+23+30.7*u,292,x+23+30.7*u,300),fill=white,width=2)
    d.rounded_rectangle((24,341,772,426),radius=6,fill=point)
    label(d,398,382,'회수 · 냉각  /  기록 확인' if ready else '응축수  /  배출 기록 없음',40,'#121e23',True,limit=707)
    return im.resize((398,225),Image.Resampling.LANCZOS)

def feed_plate():
    # Simulated feed chart. The three lever centres are unprinted islands
    # to keep the selectors legible when the camera moves off the face.
    im=brushed(1648,812,(39,53,59),.48)
    d=ImageDraw.Draw(im)
    white='#ebebe0'; ink='#14282f'; line='#97a6a8'; a='#5fd5c7'; gold='#eeae49'
    d.rounded_rectangle((7,7,1640,804),23,outline='#bbc2bf',width=6)
    d.rectangle((32,33,1614,128),fill='#d4d9d5')
    label(d,64,76,'SF',64,ink,True,'lm')
    label(d,185,82,'HL-900   /   범용 선반',50,ink,True,'lm')
    label(d,1570,82,'SPINDLE    |    FEEDS',41,ink,True,'rm',691,True)
    x=76
    for top,side,rows,color in [(152,'rpm',[[40,56,80,112,160,225],[315,450,630,900,1250,1800]],a),
                                 (382,'mm/r',[['.04','.05','.07','.10','.14','.18'],['.22','.28','.32','.36','.42','.48']],gold)]:
        for i,row in enumerate([[side,'1','2','3','4','5','6']]+[[chr(65+i),*r] for i,r in enumerate(rows)]):
            for j,txt in enumerate(row):
                l,t=x+128*j,top+i*69
                d.rectangle((l,t,l+128,t+69),fill=color if i==0 else '#25333a',outline='#abb7b9',width=2)
                label(d,l+63,t+35,txt,37,ink if i==0 else (white if j else color),True,limit=115,mono=True)
    label(d,71,670,'SF   |   L-14',42,white,True,'lm',388,True)
    label(d,938,669,'PITCH     0.5 – 8.0 mm',35,white,True,'rm',501,True)
    d.line((71,721,962,721),fill=line,width=3)
    for j in range(15):
        d.line((72+j*63,722,72+j*63,736+(j%2)*8),fill=white,width=3)
    for u,v,tag,n in ((1153,303,'A   B',2),(1453,303,'1  2  3',3),(1153,607,'I   II',2),(1453,607,'4  5  6',3)):
        d.arc((u-112,v-112,u+112,v+112),-190,10,fill=white,width=5)
        for ang in np.linspace(-67,67,n):
            h=math.radians(ang)
            d.line((u+math.sin(h)*117,v-math.cos(h)*117,u+math.sin(h)*98,v-math.cos(h)*98),fill=gold,width=9)
        label(d,u,v+124,tag,43,a,True,limit=194,mono=True)
    return im.resize((824,406),Image.Resampling.LANCZOS)
