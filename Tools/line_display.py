"""Paired, live production panels using one material and oscillator-free machine time.
Screen and light assembly are one section per machine. Distances in cm, UV1
stores the machine or lamp selector. No overlay needs a network connection.
"""
import json,functools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from crew_skin import g,link,begin_rig,collect,folder
from flow_geo import B,local,X,Y,Z,ring
SPECS={
 5:dict(x=-137.29,y=-355.,z=148.97,w=32.13,h=22.05,lamp=[48.,-375.,344.],seconds=4.,per_lot=30,punch=2.201,title="자동 프레스",code="BR–0412"),
 6:dict(x=-75.29,y=629.,z=155.59,w=29.988,h=21.35,lamp=[-13.,627.,198.],seconds=8.,per_lot=15,punch=3.51,title="2차 성형",code="HP–60")}
@functools.lru_cache(None)
def font(n):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def atlas(ver):
    # 2 columns x 3 status bands, with a glyph buffer beneath.
    img=Image.new('RGB',(2048,2048),'#111b22')
    pen=ImageDraw.Draw(img)
    for id,spec in SPECS.items():
        x=(id-5)*1024
        for j,msg in enumerate(["운전","정지 대기","정지"]):
            y=j*640
            dark='#101d24'
            paper='#deebe6'
            muted='#adc1be'
            green=('#68f0b1','#ffbd50','#ffac44')[j]
            def bar(a,b,c,d,col):pen.rectangle((x+a,y+b,x+c,y+d),fill=col)
            def txt(px,py,message,n=36,col=paper,anchor='lm'):
                pen.text((x+px,y+py),message,font=font(n),fill=col,anchor=anchor)
            bar(1,1,1022,638,dark)
            bar(14,12,1010,108,'#203b44')
            bar(16,13,27,108,green)
            txt(46,57,'P–0%d   /   %s'%(id,spec['title']),48)
            txt(967,55,msg,52,green,'rm')
            bar(24,126,598,438,'#0c191e')
            bar(620,125,1001,438,'#182a31')
            txt(52,170,'LOT    ·    가공 수량',35,muted)
            txt(561,347,'/   %02d'%spec['per_lot'],59,muted,'rm')
            txt(652,172,'품번' if id==5 else '설비',35,muted)
            txt(650,243,spec['code'],58,green)
            bar(649,296,961,298,'#38575d')
            txt(650,363,'%.1f   s  /  회'%spec['seconds'],41,paper)
            txt(35,493,'공정',36,muted)
            bar(178,477,982,514,'#36515a')
            bar(22,554,1001,615,'#1a313b')
            tx=['투입','가공','복귀','배출'] if id==6 else ['공급','가공','복귀','이송']
            for i in range(4):
                txt(151+i*237,582,tx[i],31,paper,'mm')
                if i:bar(24+i*237,568,25+i*237,602,'#5e787c')
    # Isolate the individual glyphs for a counter, without a per-frame font cost.
    for i in range(10):
        x=i*112
        pen.rectangle((x,1920,x+111,2047),fill='#0c191e')
        pen.text((x+56,1977),str(i),fill='#b7f8dc',font=font(118),anchor='mm')
    name='T_Production'+ver
    img.save(folder/(name+'.png'))
    return name
def display(machine,ver,cache):
    spec=SPECS[machine]
    x,y,z=map(spec.get,['x','y','z'])
    w,h=spec['w'],spec['h']
    begin_rig({'root':[0.,0.,0.]})
    # UV1.x encodes the part: 0/1 = screen, 2/3/4 = tower light,
    # 5 = on-panel pilot. No positional comparisons in the pixel shader.
    def surface(points,index,uv):
        n=len(points)//2;f=[[i,i+1,i+n+1,i+n] for i in range(n-1)]
        g.add('label',points,f,False,uv=np.array(uv)+[index*2.,0.])
    with link('root'):
        o=np.array([x,y,z]);a=np.array([0,w*.503,0]);b=np.array([0,0,h*.505])
        surface([o-a-b,o-a+b,o+a-b,o+a+b],machine-5,[(0,0),(0,1),(1,0),(1,1)])
        xx,yy,zz=spec['lamp']
        for i in range(3):
            pts=[];uv=[]
            for t in (0.,1.):
                for j,theta in enumerate(np.linspace(0.,np.pi*2.,29)):
                    pts.append((xx+3.876*np.cos(theta),yy+3.876*np.sin(theta),zz+29.77+i*7.+5.448*t))
                    uv.append((j/28.,t))
            surface(pts,i+2,uv)
        # Follow the green pilot centre on the original control face.
        q=np.array([(-16.-109.-10.42-2.61) if machine==5 else (-14.-49.-10.42-2.61),
                    y-(45 if machine==5 else 42)*.095,137.-.265*63. if machine==5 else 144.-.265*61])
        pts=[];uv=[]
        for r in (1.487,.001):
            for j,t in enumerate(np.linspace(0.,-np.pi*2.,17)):
                v=np.array([0.,np.cos(t)*r,np.sin(t)*r])
                pts.append(q+v)
                uv.append((.5+v[1]/3.,.5+v[2]/3.))
        surface(pts,5,uv)
    data=collect(False)
    p=data['p']
    mn=p.min(0);mx=p.max(0);origin=np.rint((mn+mx)*.5);origin[2]=0.
    data['p']-=origin
    data['slots']=np.array(['SFRead'])
    name='SM_StationRead%s%s'%(machine,ver)
    np.savez(cache/(name+'_ue.npz'),**data)
    return dict(mesh=name,origin=origin.tolist(),bounds=[mn.tolist(),mx.tolist()],collision='none',slots=['SFRead'])
def build(ver,cache):
    rows={'Read%d'%i:display(i,ver,cache) for i in SPECS}
    return rows,atlas(ver)

