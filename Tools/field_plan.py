"""Overview and north-up local plans share the exact centre, span and angle of the UE HUD."""
from field_mesh import *
from PIL import ImageChops
PALETTE={
'dark':'#263c4c','navy':'#23536a','kelp':'#196863','cobalt':'#205984','orange':'#a5532d',
'red':'#843f3f','gold':'#9a6c20','mint':'#256a64','ice':'#425e71','maroon':'#6e4354',
'white':'#336784','teal':'#146b60','info':'#006d68','ship':'#416676','dock':'#596774',
'park':'#345346','road':'#10202f','lawn':'#304d43','block':'#445967','dockyard':'#223d4e',
'water':'#0c4155','pad':'#2c4557','tank':'#46616b','channel':'#234250','yard':'#283e4c'}
def local_plan(name,raw,paths,mx,my,span):
    """North-up instrument inset. Text, doors and the route are drawn by UE."""
    size=2048
    scale=size/span
    im=Image.new('RGB',(size,size),'#D8E2DF')
    d=ImageDraw.Draw(im)
    halls=Image.new('L',im.size,0)
    def at(a,b):
        return (round(size*.5+(a-mx)*scale),round(size*.5+(b-my)*scale))
    for step in range(-22000,22001,1000):
        d.line((at(step,my-span/2),at(step,my+span/2)),fill='#CDD9D7',width=2)
        d.line((at(mx-span/2,step),at(mx+span/2,step)),fill='#CDD9D7',width=2)
    colors={'green':'#AACBB8','ground':'#D4DFD8','water':'#8EC6D3',
            'road':'#F8FBF6','dock':'#ADBDBF','hall':'#9EAFB3',
            'machine':'#B1C0C0','ship':'#F0F5F2','round':'#ABBFC0'}
    def shape(row):
        kind,cx,cy,w,h,angle,title,tone,n=row
        if kind=='pin':return
        if kind=='round':
            d.ellipse([*at(cx-w/2,cy-h/2),*at(cx+w/2,cy+h/2)],colors[kind],'#728F94',2)
            return
        co,si=cos(radians(angle)),sin(radians(angle))
        xy=[at(cx+u*w*co-v*h*si,cy+u*w*si+v*h*co) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
        col=colors.get(kind,'#C6D2CC')
        if kind in ('hall','ship'):
            if kind=='hall':ImageDraw.Draw(halls).polygon(xy,fill=255,outline=0,width=4)
            d.polygon([(u+3,v+6)for u,v in xy],fill='#7D9698')
            d.polygon(xy,fill='#C7D2D0' if kind=='hall' else col,outline='#5B7179',width=4)
        elif kind=='machine':
            d.polygon(xy,fill=col,outline='#899FA2',width=1)
        else:
            d.polygon(xy,fill=col)
    for layer in [('water','ground','road','green','dock'),('hall','ship','round'),('machine',)]:
        for row in raw:
            if row[0] in layer:shape(row)
    # Walkable aisles come from the same clearance grid as pathfinding.
    # Keep the ship silhouette and exterior roads free of a wall overlay.
    walk=OUTPUT/(name+'.walk')
    if walk.is_file():
        data=walk.read_bytes()
        magic,w,h,x,y,step=struct.unpack_from('<4siiiii',data)
        assert magic==b'WALK' and len(data)==24+2*w*h
        costs=np.frombuffer(data,dtype=np.uint8,count=w*h,offset=24).reshape(h,w)
        inside=Image.fromarray(np.where(costs>0,255,0).astype('uint8'))
        offset=at(x-step*.5,y-step*.5)
        right,bottom=at(x+w*step-step*.5,y+h*step-step*.5)
        lanes=Image.new('L',im.size,0)
        lanes.paste(inside.resize((right-offset[0],bottom-offset[1]),Image.Resampling.BILINEAR),offset)
        im.paste('#859C9E',mask=halls)
        im.paste('#E8EFEB',mask=ImageChops.multiply(halls,lanes))
    for a,b,w in paths:
        d.line((at(*a[:2]),at(*b[:2])),'#F6FAF1',max(3,round(w*scale)))
    im.resize((1536,1536),Image.Resampling.LANCZOS).save(OUTPUT/(name+'Radar.png'),compress_level=4)

def draw_chart(graph):
    name=graph['name']; isport=name=='Port'
    x,y,r,s=graph['extent']
    mx,my=(x+r)/2.,(y+s)/2.
    span=graph.get('span',max(r-x,s-y)*1.14)
    size=1776
    scale=size/span
    base='#061421'
    im=Image.new('RGB',(size,size),base);d=ImageDraw.Draw(im)
    def at(a,b):
        return (round(size*.5+(a-mx)*scale),round(size*.5+(b-my)*scale))
    def line(start,end,color,width):d.line([at(*start[:2]),at(*end[:2])],color,max(1,round(width*scale)))
    def rect(a,b,c,e,fill,edge=None,stroke=1):
        d.rectangle([*at(a,b),*at(c,e)],fill,edge,stroke)
    def pin(k,a,b,tone='navy',tier=1):
        u,v=at(a,b)
        px=37 if len(k)<4 else 31
        f=letters(px,True)
        x0,y0,x1,y1=f.getbbox(k)
        w=(x1-x0)//2+14;h=(y1-y0)//2+11
        tone=PALETTE.get(tone,'#224760')
        d.rounded_rectangle([u-w+3,v-h+6,u+w+3,v+h+6],9,'#0d1b25')
        d.rounded_rectangle([u-w,v-h,u+w,v+h],8,tone,'#91cec3',2)
        d.text((u-(x1+x0)//2,v-(y1+y0)//2),k,font=f,fill='#ecf8f6')
    rect(x,y,r,s,'#203746','#527285',5)
    raw=graph['plan']
    if not isport:
        raw=[['road',0,3460,17020,760,0,'','road',0],['road',0,5570,844,3270,0,'','road',0],
            *[['road',k,-648.,760,7720,0,'','road',0] for k in [-2430,2430]],
            ['road',0,-4730,4760,732,0,'','road',0]]+list(raw)
    local_plan(name,raw,graph['paths'],mx,my,span)
    def shape(info):
        kind,cx,cy,w,h,angle,title,tone,n=info
        col=PALETTE.get(tone,'#355467')
        co=cos(radians(angle));si=sin(radians(angle))
        points=[at(cx+u*w*co-v*h*si,cy+u*w*si+v*h*co) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
        if kind=='road':d.polygon(points,'#0b1e2a');return
        if kind=='pin':return
        if kind=='round':
            d.ellipse([*at(cx-w/2,cy-h/2),*at(cx+w/2,cy+h/2)],col,'#7795a3',2)
            return
        if kind in ['hall','ship']:
            d.polygon([(u+3,v+7) for u,v in points],'#071521')
            d.polygon(points,col,'#6890a1',4)
        elif kind=='machine':d.polygon(points,'#244656','#406073',1)
        elif kind=='water':
            d.polygon(points,col)
            for v in range(16):
                e=cy+.44*h-v*h/17
                for u in range(18):
                    start=cx+.051*w*(u-8.6)+39*((u*v)%4)
                    line([start,e],[start+w*.013,e],'#1a5164',27)
        else:d.polygon(points,col)
    for info in raw:
        if info[0] in ('water','ground','road','green','dock'):shape(info)
    for info in raw:
        if info[0] not in ('water','ground','road','green','dock','pin','machine'):shape(info)
    for info in raw:
        if info[0]=='machine':shape(info)
    for a,b,w in graph['paths']:
        line(a,b,'#407571',w)
        line(a,b,'#82b4a7',32.)
    for obj in graph['doors']+graph.get('entryNames',[]):
        i,j=at(*obj['at'][:2]);d.rectangle((i-6,j-6,i+6,j+6),'#5aebc0','#0c202a',2)
    for j in graph['stations']:
        i,v=at(*j['talk'][:2]);d.ellipse([i-5,v-5,i+5,v+5],'#dceae6','#254a57',1)
    for info in raw:
        if info[0]=='pin':pin(info[6],info[1],info[2],info[7],info[8])
    txt='해진조선   /   생산 배치도' if isport else '본단지   /   생산 배치도'
    d.text((65,49),txt,fill='#bed1da',font=letters(40))
    d.text((size-106,44),'N',fill='#b8e8e0',font=letters(34))
    d.polygon([(size-91,98),(size-70,160),(size-91,145),(size-112,160)],'#bbe5d8')
    width=round(scale*5000); left=75;top=size-86
    d.text((left,top-57),'0                     50 m',fill='#9eb6c3',font=letters(32))
    for i in range(5):
        d.rectangle([left+round(i*width/5),top,left+round((i+1)*width/5),top+10],['#93b1c4','#4a6b81'][i%2])
    d.text((size-512,size-128),'■  출입구       ●  현장 단말',fill='#a2cbc2',font=letters(32))
    im.save(OUTPUT/(name+'Plan.png'),compress_level=4)
if __name__=='__main__':
    for key in sys.argv[1:]:draw_chart(read(OUTPUT/(key+'.json')))
