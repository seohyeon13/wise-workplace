"""Original scale markings and paint masks for the developed shell plate.
Run from the project root before importing the field materials."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random,math
from field_lines import *
SIZE=4096,1024
ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'SourceArt/Field/Surfaces/horizon_diff_4k.jpg'
def make():
    W,H=SIZE
    rng=np.random.default_rng(483921)
    def noise(w,h):
        a=Image.fromarray(rng.normal(0.,1.,(h,w)).astype('f'))
        return np.asarray(a.resize((W,H),Image.Resampling.BICUBIC))
    cloud=noise(77,19)*.625+noise(182,48)*.411+noise(517,143)*.266
    run=noise(1681,21)*.614+noise(702,16)*.36+noise(98,13)*.45
    grain=noise(W,H)
    sea=noise(136,968)*.44+noise(66,19)*.4
    z=ZMAX-(ZMAX-ZMIN)*((np.arange(H,dtype='f')[:,None]/H)%.5-.009)/.482
    m=np.where(z>17.,1.,0.).astype('f')
    a=np.array([31.,52.,65.],'f')
    b=np.array([147.,48.,36.],'f')
    col=b+m[:,:,None]*(a-b)+np.zeros((1,W,1),'f')
    row=(np.arange(W,dtype='f')/W)[None,:]
    along=np.where(np.arange(H)[:,None]<H//2,row,1.-row)*(RUN+62.)-31.
    # Offset successive vertical butt joints between horizontal strakes.
    dz=np.mod(z+83.,193.)
    dx=np.mod(along+418.*np.floor((z+83.)/193.),1053.)
    brightness=.052*cloud+.057*run+.025*grain+.024*sea
    for data,span in [(dz,193.),(dx,1053.)]:
        brightness+=-.16*np.exp(-np.minimum(data,span-data)/2.8)+.079*np.exp(-np.abs(data-5.)/2.76)
        brightness+=.017*np.sin(2*np.pi*data/span)
    brightness+=.014*np.cos((along+np.sin(z/80.)*1.62)*.075)
    brightness+=.031*np.cos((z+93.)*.138)
    brightness+=.033*np.sin(np.floor((z+83.)/193.)*19.46+np.floor((along+418.*np.floor((z+83.)/193.))/1053.)*11.31)
    col*=1.+brightness[...,None]
    # Damp anti-fouling, algae and a narrow salt residue at water level.
    wet=np.clip((WATER+72.-z+12.*sea+6.*cloud)/76.,0.,1.)
    salt=np.exp(-abs(z-WATER-21.-8.*sea-6.*run)/18.)*np.clip(.24+.16*run+.27*cloud+.11*grain,0.,.52)
    col=col*(1.-.36*wet[...,None])+np.array([67.,84.,62.],'f')*salt[...,None]
    im=Image.fromarray(np.uint8(np.clip(col,0,255)))
    d=ImageDraw.Draw(im)
    def face(sz,condensed=False):
        base='C:/Windows/Fonts/'
        fname=next(n for n in (['arialnb.ttf','arialbd.ttf'] if condensed else ['arialbd.ttf','segoeuib.ttf']) if Path(base+n).is_file())
        return ImageFont.truetype(base+fname,sz)
    white='#e4e3d6'
    half=face(19)
    def sign(qx,qy,width,height,txt,fc=white,stretch=1.):
        # Paint simulated stencils at 4x before resampling the alpha.
        f=face(146)
        mask=Image.new('L',(math.ceil(f.getlength(txt))+25,241))
        ImageDraw.Draw(mask).text((5,110),txt,255,font=f,anchor='lm',stroke_width=2)
        mask=mask.crop(mask.getbbox()).resize((round(width),round(height)),Image.Resampling.LANCZOS)
        im.paste(fc,(round(qx-width*.5),round(qy-height*.5),round(qx-width*.5)+mask.width,round(qy-height*.5)+mask.height),mask)
    stains=Image.new('L',im.size)
    dr=ImageDraw.Draw(stains)
    rand=random.Random(4791)
    for side in (1,-1):
        def pt(x,z,complete=False):
            u,v=cloth(x if complete else hull_s(x),z,side)
            return round(u*W),round(v*H)
        def line(pts,w=1,fill=white):
            d.line([pt(x,z) for x,z in pts],fill,w)
        def stamp(x,z,w,h,txt):
            sign(*pt(x,z),max(3,w*W/(RUN+62.)),max(4,h*.482*H/(ZMAX-ZMIN)),txt)
        stamp(7238,393,1586,171,'HAEJIN')
        stamp(15276,515,1089,76,'HAEJIN  HORIZON')
        stamp(3547,475,512,39,'HJ  268')
        # Registration across the transom centreline.
        for word,high,w,h in [('HAEJIN   HORIZON',495,1001,83),('BUSAN',346,432,64)]:
            px,py=pt(0,high,True)
            co=round(.5*w*W/(RUN+62.))
            # Use a temporary over-wide canvas so the two halves match at the stern.
            tmp=Image.new('L',(co*2+18,148))
            ImageDraw.Draw(tmp).text((tmp.width*.5,78),word,255,font=half,anchor='mm')
            tmp=tmp.crop(tmp.getbbox()).resize((co*2,round(h*.482*H/(ZMAX-ZMIN))),Image.Resampling.LANCZOS)
            mask=tmp.crop(((0 if side<0 else co),0,(co if side<0 else 2*co),tmp.height))
            at=px if side>0 else px-co
            im.paste(white,(at,py-mask.height//2,at+co,py-mask.height//2+mask.height),mask)
        # Midships load line and draught scales. All are paint, with no floating panels.
        for x in [1756,8247,14474]:
            for k in range(38):
                z=-277.+20*k
                if k%5==0:stamp(x,z,45.,14.,str(9+k//5)+'M')
                else:line([(x-5,z),(x+5,z)],1,'#e6e2d7')
        x=7834.
        for ang in np.linspace(0.,2.*math.pi,45):
            xq,zq=x+31*math.cos(ang),104.+31*math.sin(ang)
            d.point(pt(xq,zq),white)
        line([(x-47.,104.),(x+47.,104.)],2)
        line([(x+94.,31.),(x+94.,195.)],2)
        for j,name in enumerate(['W','S','T','F']):
            z=48.+j*40
            line([(x+94.,z),(x+133.,z)],2)
            stamp(x+158.,z,19,21,name)
        for x,high in DRAINS+[(15988.,491),(1252.,552),(3662.,546),(12432.,534)]:
            xx,yy=pt(x,high)
            for j in range(49):
                u=rand.triangular(-6,6,0.)
                v=rand.randrange(-2,4)
                length=rand.randrange(9,98)
                dr.line((xx+u,yy+v,xx+u+rand.uniform(-1.71,1.71),yy+length),rand.randrange(37,168),1)
            for y0 in [10,45,72]:
                dr.line((xx-2,yy+y0,xx+2,yy+y0+8),57,2)
        for j in range(224):
            x,y=pt(rand.uniform(0.,RUN),rand.uniform(-116.,572.),True)
            dr.line((x,y,x+rand.uniform(-.6,.6),y+rand.uniform(2.,39.)),rand.randrange(16,94),1)
        for x in (512.,1576.,2703.,4748.,7850.,10881.,13100.,14328.):
            # Fender contact below the deck is only on the berth side.
            if side<0:continue
            xx,yy=pt(x,9.)
            for j in range(29):
                u=rand.randint(-21,21);v=rand.randrange(-73,45)
                dr.line((xx+u,yy+v,xx+u+rand.uniform(-3.,2.),yy+v+rand.uniform(2.,22.)),rand.randrange(11,97),1)
    stain=np.asarray(stains,dtype='f')/255.
    rust=np.array([161.,77.,38.],'f')+cloud[...,None]*np.array([19.,11.,1.],'f')
    c=np.asarray(im,dtype='f')
    strength=np.clip(stain*(.77+.34*run+.21*grain),0.,.83)
    c=c+(rust-c)*strength[...,None]
    c*=1.+(.019*grain+.011*run)[...,None]
    result=Image.fromarray(np.uint8(np.clip(c,0,255)))
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    result.save(TARGET,quality=97,subsampling=0)
    print(TARGET.relative_to(ROOT),result.size,TARGET.stat().st_size)
if __name__=='__main__':make()
