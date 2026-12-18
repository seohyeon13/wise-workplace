"""Offline radiance atlas for the training re-enactments.
Unity Technologies' Free VFX collection, CC0. See Review/Field-References.md.
Only the uncompressed HALF scanline files for these effects are accepted.
"""
from pathlib import Path
from zipfile import ZipFile
import io,struct
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'SourceArt/Field/Plumes'
OUTPUT=ROOT/'SourceArt/Field/Surfaces'

def decode(raw):
    fd=io.BytesIO(raw)
    assert fd.read(8)==b'v/1\x01\x02\0\0\0'
    def cstr(r):
        val=r.read(1)
        assert val
        out=b''
        while val!=b'\0':
            out+=val
            val=r.read(1)
            assert val
        return out.decode('ascii')
    a={}
    while name:=cstr(fd):
        cstr(fd)
        size=struct.unpack('<I',fd.read(4))[0]
        if name=='channels':
            # A few RGBA sources declare the size of a three-channel
            # channel list. Read through the list terminator in this case.
            start=fd.tell()
            while cstr(fd):fd.read(16)
            a[name]=raw[start:fd.tell()]
        else:a[name]=fd.read(size)
    assert a['compression']==b'\0'
    x,y,w,h=struct.unpack('<iiii',a['dataWindow'])
    assert (x,y)==(0,0)
    w+=1;h+=1
    channels=[]
    info=io.BytesIO(a['channels'])
    while c:=cstr(info):
        t,_,dx,dy=struct.unpack('<4I',info.read(16))
        assert t==dx==dy==1
        channels.append(c)
    nc=len(channels)
    offsets=np.frombuffer(fd.read(8*h),'<u8')
    img=np.empty((h,nc,w),'f')
    for p in offsets:
        i,size=struct.unpack_from('<II',raw,p)
        assert size==2*nc*w
        img[i]=np.frombuffer(raw,'<f2',nc*w,offset=int(p)+8).reshape(nc,w)
    return img[:,[channels.index(c) for c in 'RGBA' if c in channels],:].transpose(0,2,1)

def source(name):
    file=SOURCE/(name+'-flipbooks.zip')
    with ZipFile(file)as z:
        key=next(k for k in z.namelist() if k.endswith('.exr') and 'temperature' not in k)
        a=decode(z.read(key))
        return a

def pack():
    # RGB carries red/green radiance and coverage, all linear. No guess
    # based on hue is needed to extract coverage for the smoke or dust.
    layers=[('Flame02',16,4,0,0,128,256,16),
            ('SmallFlame01-temperature',16,4,0,1024,128,256,16),
            ('WispySmoke01',8,8,2048,0,128,128,8),
            ('FireBall03',8,8,3072,0,128,128,8),
            ('Explosion01',5,5,2048,1024,256,256,8)]
    atlas=Image.new('RGB',(4096,2048))
    for name,cols,rows,ox,oy,width,height,count in layers:
        frame=source(name)
        color=frame[:,:,:2].clip(0.)
        if name.startswith('Explosion'):
            intensity=np.log2(1.+color*1.55)/7.55
        elif name.startswith('FireBall'):intensity=np.sqrt(color/[13.,5.19])
        elif name.startswith('Wispy'):intensity=np.sqrt(color/.51)
        else:intensity=np.sqrt(color/[2.,1.42])
        if frame.shape[-1]==4:
            coverage=frame[:,:,3]
        elif name.startswith('Small'):
            with ZipFile(SOURCE/(name+'-flipbooks.zip'))as z:
                alpha=Image.open(io.BytesIO(z.read('SmallFlame01_16x4.tga'))).getchannel('A')
                coverage=np.array(alpha,dtype='f')/255.
        else:
            coverage=1.-np.exp(-color[:,:,0]*1.07)
        # Low-temperature soot in these flames has a very broad matte.
        # Keep a soft, thin outer fringe without a grey rectangular veil.
        if name in ('Flame02','SmallFlame01-temperature'):
            coverage=coverage**.74*np.minimum(1.,(color[:,:,0]*12.)**.33)
        pixels=np.dstack((intensity,coverage))
        assert np.isfinite(pixels).all()
        print(name,pixels.shape,np.mean(coverage).round(3))
        grid=Image.fromarray(np.rint(pixels.clip(0.,1.)*255.).astype('uint8'))
        for k in range(cols*rows):
            i,j=k%cols,k//cols
            row=grid.height/rows
            size=grid.width/cols
            tile=grid.crop((round(i*size),round(j*row),round((i+1)*size),round((j+1)*row)))
            # Reserve border pixels at every mip. Heat maps have a very
            # low dark floor so use a black frame for the fully transparent border.
            tile=tile.resize((width-8,height-8),Image.Resampling.LANCZOS)
            atlas.paste(tile,(ox+(k%count)*width+4,oy+(k//count)*height+4))
    out=OUTPUT/'T_FieldThermal.png'
    atlas.save(out,compress_level=3)
    print(out.name,out.stat().st_size)
if __name__=='__main__':pack()
