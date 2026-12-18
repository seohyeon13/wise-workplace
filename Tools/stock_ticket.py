"""Local production lot tickets. A shared 2048 atlas, not one texture per stand."""
from steel_parts import *
from PIL import Image, ImageFont, ImageDraw
from functools import lru_cache
where=art/'Stock'
where.mkdir(exist_ok=True)
def ticket(index,x,y,z,w,h):
    p=np.array([x,y,z]);a=np.array([.5*w,0,0]);b=np.array([0,0,.5*h])
    u0=(index%2+.009)/2;u1=(index%2+.991)/2
    v0=1.-(index//2+.979)/5;v1=1.-(index//2+.021)/5
    add('paper',[p-a-b,p-a+b,p+a+b,p+a-b],[[0,1,2,3]],
        uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
def holder(index,x,y,z,width=27.):
    h=width*.401
    B('frame',x,y,z,width+.85,.654,h+.81,.119)
    B('zinc',x,y+.275,z,width+.56,.29,h+.49,.072)
    ticket(index,x,y+.45,z,width,h)
    for s in (-1,1):
        B('tool',x,y+.456,z+s*h*.504,width+.492,.24,.342,.042)
        B('tool',x+s*width*.497,y+.478,z,.314,.288,h+.172,.052)
        Y('nickel',x+s*(width*.5-.524),y+.563,z+h*.5-.61,.175,.291,12)
@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
def plates(version):
    img=Image.new('RGB',(2048,2048),'#e4e2d9')
    g=ImageDraw.Draw(img)
    black='#152123';paper='#edece4'
    for i in range(10):
        x=i%2*1024;y=int(i//2*409.6)
        def r(a,b,c,d,col=black):g.rectangle((x+a,y+b,x+c,y+d),col)
        def text(a,b,value,n,col=black,an='lm'):g.text((x+a,y+b),value,col,font=font(n),anchor=an)
        line=i//2+1
        raw=i%2==0
        if i<8:
            title='절단 소재' if raw else '성형품'
            band='#71492d' if raw else '#204668'
            code='CP–0'+str(line)
            part='UB-2410'+('-B' if raw else '-U')
            lot='L126-'+str(line)+'B'
            dims='240 × 100 × 2t' if raw else '160 × 100 × 44'
        else:
            title='강판 입고';band='#39464a';code='IN–0'+str(i-7)
            part='SP–1660';lot='R126–0'+str(i-7)
            dims='1660 × 1100 × 2t'
        r(8,8,1015,401,paper)
        r(29,24,995,158,band)
        text(60,88,title,74,paper);text(957,92,code,68,paper,'rm')
        for t in (175,272,378):r(33,t,994,t+3)
        for j in (32,188,566,994):r(j,175,j+3,378)
        text(55,222,'품 번',40);text(55,319,'LOT',42)
        text(211,220,part,50);text(209,320,lot,48)
        text(779,222,dims,40,black,'mm')
        at=604
        for j in range(61):
            width=(i*71+j*j+3*j+j//6)%5
            r(at,295,at+width,357)
            at+=6
    img.save(where/('T_UBTicket'+version+'.png'))

