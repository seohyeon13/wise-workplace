"""Fabricated portal frames, two-tone sandwich panels, glazed clerestories and site infrastructure."""
from field_kit import *
import field_portals as steel
def door(body,caption,x,y,angle=90,z=0):
    k=10+len(world.d['doors'])
    world.d['doors'].append(dict(index=k,caption=caption,at=cm((x,y,z)),yaw=heading(angle)))
    body['doors'].append(k) if body is not None else None
    return k
def divider(x0,x1,y,h=430,m='cladding',accent='bay',yaw=0,gap=0,high=240):
    with local((x0,y,0),yaw):
        w=x1-x0
        parts=[(w/2,w)] if not gap else [((w-gap)*.25,(w-gap)*.5),((3*w+gap)*.25,(w-gap)*.5)]
        for x,d in parts:
            solid(m,x,0,h*.5,d,15,h)
            B(accent,x,0,74,d+.2,16,147)
            B('rail',x,0,h-8,d+.5,23,16)
            for k in np.arange(x-d*.5+8,x+d*.5-2,152):
                B('ash',k,0,h*.5,4.5,18,h)
        if gap and h>high:
            B(m,w/2,0,(h+high)/2,gap,16,h-high)
            B(accent,w/2,0,high, gap,24,13)
def portal_wall(label,length,h,accent,doors=(),window=True,light='cladding',rise=0,internal=False):
    # All openings receive their own jambs and headers. x across, outside at +y.
    holes=sorted(doors)
    spans=[];last=-length*.5
    for cx,d,head,caption in holes:
        assert cx-d*.5>=last and cx+d*.5<length*.5,(label,holes)
        spans.append((last,cx-d*.5))
        last=cx+d*.5
    spans.append((last,length*.5))
    a=min(179,h*.24)
    top=h-85
    pane=max(76,min(190,h*.19))
    mid=top-pane
    long=length
    for i,(x0,x1) in enumerate(spans):
        w=x1-x0
        if w<.9:continue
        x=(x0+x1)*.5
        hit(x,0,h*.5,w,22,h)
        B('cement',x,0,20,w,28,40)
        B(accent,x,0,40+a*.5,w,22,a)
        B(light,x,0,(40+a+h)*.5,w,21,h-40-a)
        B('slat',x,0,41+a,w,25,6)
        if window and w>194 and mid>190:
            steel.sidelights(x0,x1,mid,pane,accent)
    for cx,w,hd,caption in holes:
        B(light,cx,0,(hd+h)*.5,w,21,h-hd)
        hit(cx,0,(hd+h)*.5,w,23,h-hd)
        for p in [-1,1]:B('dark',cx+p*(w*.5+9),0,hd*.5,17,41,hd)
        B(accent,cx,0,hd+15,w+65,57,30)
        if w<=174:
            with surface(label+' · personnel door '+str(cx),3070):steel.wicket(cx,w,hd,accent)
            door(None,caption,cx,33.5,90)
            # Only the approach side needs the door ID. The room is
            # already identified by the building plate outside.
            poster(caption,cx,38.,hd+57,148,28,90,'kelp')
            # Rear wall switch is on the interior side, independent of opening direction.
            rim(cx,43,206,148,'stripe',.56,4.)
            rim(cx,-86,201,138,'chalk',.56,4.)
        else:
            with surface(label+' · bay '+str(cx),4100):steel.dock(cx,w,hd,accent)
            B('rail',cx,17,hd+44,w+38,62,88)
            for q in [-1,1]:
                B('saffron',cx+q*(w*.5+11),0,108.,22,44,215.)
                for z in [37,94,151]:B('shadow',cx+q*(w*.5+11),0,z,22.5,44.5,23)
                for dy in [-53,53]:
                    bx=cx+q*(w*.5+50)
                    hit(bx,dy,61,14,14,122,trace=3)
            for z in range(int(hd)+4,int(hd)+83,15):B('shutter',cx,50,z,w+32,8,10)
            if caption and not caption.startswith('현장 출입'):
                poster(caption,cx,59.,hd+45,min(w-41,208),34,90,'navy')
    B(accent,0,0,h-25,long,29,49)
    for s in [-1,1]:B('rail',s*(long-24)*.5,0,h*.5,26,36,h)
    if rise>0:
        for s in [-1,1]:
            v=[(-long*.5,s*2.,h),(long*.5,s*2.,h),(0,s*2.,h+rise),(0,s*2.,h+rise)]
            face(light,v[::-1] if s>0 else v)
    with surface(label+' · cladding',5460):
        steel.skin_steel(spans,holes,length,light,h,a,mid,rise,window)
def doorwall(label,x,y,z,angle,length,h,accent,doors=(),win=True,light='cladding',rise=0):
    with local((x,y,z),angle):
        portal_wall(label,length,h,accent,doors,win,light,rise)
def shed(k,caption,x,y,w,d,h=938,accent='bay',style='navy',front=None,back=None,left=None,right=None,boarding=True,glass=True,light='cladding',ridge=146,stepside=-1,hoist=False,level=0):
    x0,x1=x-w*.5,x+w*.5
    y0,y1=y-d*.5,y+d*.5
    front=front if front is not None else [(0,640,417,'현장 출입   /   01'),(stepside*(w*.5-640),165,246,k+'   출입문')]
    blockinfo=dict(id=k,caption=caption,rect=[x0,y0,x1,y1],doors=[],level=level)
    blockinfo.update(ceiling=h,profile=ridge)
    world.d['blocks'].append(blockinfo)
    with local((x,y,level)):
        chart('hall',0,0,w,d,0,k,style)
        pin(k,0,-d*.11,style)
        with surface(k+' · shell'):
            for index,(cx,cy,ang,length,holes,rise) in enumerate([(0,d/2,0,w,front,ridge),(0,-d/2,180,w,back or (),ridge),(-w/2,0,90,d,left or (),0),(w/2,0,-90,d,right or (),0)]):
                doorwall(k+str(index),cx,cy,0,ang,length,h,accent,holes,glass,light,rise)
            # Face and floor use different UV material slots. The slab has independent walk collision.
            B('shopFloor',0,0,-9.,w+42,d+42,18.6,0,661)
            hit(0,0,-10.,w+35,d+35,20.2)
            for t in np.arange(-w/2+700,w/2,700):surface_xy('darkSteel',t,0,.355,1.32,d-12)
            for t in np.arange(-d/2+700,d/2,700):surface_xy('darkSteel',0,t,.361,w-12,1.28)
            for s in [-1,1]:
                B('darkSteel',s*(w/2-29),0,h-61,66,d+66,39)
                B(accent,s*(w/2+10),0,h,34,d+134,36)
                for yy in [d/2,-d/2]:
                    tube_leg((0,yy,h+ridge),(s*w*.5,yy,h),29,accent)
            if boarding:
                flt=min(716,w*.50)
                poster(k+'    '+caption,0,d/2+29,h-101,flt,104,90,style,t=12)
                for t in [-flt*.31,flt*.31]:
                    B('rail',t,d/2+72,h+14,9,104,7)
                    B('dark',t,d/2+119,h-1,57,23,19)
                    B('day',t,d/2+119,h-11,48,19,2.8)
            count=max(3,round(d/737.))
            bays=np.linspace(-d/2+44,d/2-44,count+1)
            for p in [-1,1]:
                for yy in bays:
                    if any(abs((-p*yy)-cc)<dd*.5+40 for cc,dd,*_ in ((left if p<0 else right) or [])):continue
                    with surface(k+' · post %d %d'%(p,round(yy)),6490):
                        steel.column(p,p*(w/2-42),yy,h)
        # Thin roof skin remains lit inside with a skylight strip and a repeated truss rhythm.
        with surface(k+' · roof',casts=False):
            angle=math.degrees(math.atan2(ridge,w/2))
            for p in [-1,1]:
                a=math.hypot(w*.5,ridge)
                with local((p*w*.25,0,h+ridge*.5+8),angle*p,1):
                    B('roof',0,0,0,a+64,d+84,16)
                    for step in [-.258,.118]:
                        B('slat',p*step*a,0,0,181.,d-158.,22)
                        B('coolGlass',p*step*a,0,0,155.,d-188.,25)
                    for xx in np.arange(-a/2+55,a/2-15,115):B('slat',xx,0,10.,5,d+52,5)
            B('cladding',0,0,h+ridge+32,86,d+143,56)
            for t in np.linspace(-d*.34,d*.34,4):
                B('darkSteel',0,t,h+ridge+78,144,290,48)
                B('slat',0,t,h+ridge+112,178,317,24)
        with surface(k+' · rafters',4700):
            steel.roof_steel(k,bays,w,d,h,ridge,hoist)
            steel.eaves(w,d,h,ridge,accent)
def roller(label,x,y,w,ht=382,yaw=0,txt='출하 대기'):
    with local((x,y,0),yaw):
        B('motor',0,0,ht/2,w+60,23,ht+28)
        for zz in np.arange(16.,ht,32.):B('shutter',0,15,zz,w,12,29)
        for s in [-1,1]:B('foundry',s*(w/2+17),0,ht*.5,27,46,ht)
        B('ash',0,0,ht+31,w+83,87,58)
        poster(txt,0,48,ht+32,min(w*.6,215),42,90,'navy')
        hit(0,0,ht*.5,w+34,34,ht)
        steel.dock(0,w,ht,'slate',True)
def tarmac(a,b,width=716,z=.07,crosswalk=False):
    dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy)
    with local(((a[0]+b[0])*.5,(a[1]+b[1])*.5,z),math.degrees(math.atan2(dy,dx))):
        surface_xy('roadDeck',0,0,0,length,width)
        for p in [-1,1]:
            surface_xy('street',0,p*7,.24,length,8)
            surface_xy('chalk',0,p*(width/2-21),.215,length,8)
        for u in np.arange(-length/2+617,length*.5-312.,2190.):
            for p in [-1,1]:arrow(u-109*p,p*width*.237,90+p*90,1.14,'chalk',.55)
        chart('road',0,0,length,width,0,'','dark')
def zebra(x,y,yaw=0,w=718,z=.89):
    with local((x,y,z),yaw):
        for t in np.linspace(-w*.5+38,w*.5-38,12):surface_xy('chalk',t,0,0,35,242)
        for p in [-1,1]:surface_xy('chalk',p*173,p*172,.052,w*.394,17)
def tree(x,y,s=1.,variant='Plane',yaw=0,z=0):
    from field_flora import tree_at
    tree_at(x,y,z+.67,yaw,s,variant)
def green(x,y,w,d,qty,seed=0):
    from field_flora import border
    rand=random.Random(seed)
    border(x,y,w,d,11.,min(w,d)>405,seed+188)
    for k in range(qty):
        u,v=(k+.5)/qty-.5,rand.uniform(-.14,.14)
        if w<d:u,v=v,u
        tree(x+w*u,y+d*v,rand.uniform(.74,1.39),rand.choice(['Fir','Elm','Plane','Lime']),rand.randrange(360),12)
def fence(a,b,h=241,m='rail'):
    dist=math.dist(a,b)
    with local((*a,0),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))):
        hit(dist/2,0,h*.55,dist,19,h*1.1,trace=2)
        B('cement',dist*.5,0,21.,dist,25,42)
        for z in (48,h-6):B(m,dist*.5,0,z,dist,7,8)
        for x in np.linspace(0,dist,int(dist//345)+2):B(m,x,0,h*.5,9,9,h)
        # Infill is an open pattern of individual steel bars.
        for i in np.arange(18,dist,59):
            face(m,[(i,0,45),(i+6,0,45),(i+6,0,h),(i,0,h)])
            face(m,[(i,0,h),(i+6,0,h),(i+6,0,45),(i,0,45)])
def streetlight(x,y,yaw=0):
    placed('CampusLight',x,y,0,yaw,1.,18100)
    hit(x,y,145.,22,22,290.,trace=3)
def vehicle(k,x,y,yaw=0,s=1.,z=0,collide=True):
    info=S['meshes'][S['objects'][k]['mesh']]
    lo,hi=np.array(info['localBounds'])
    placed(k,x,y,z,yaw,s,19200)
    with local((x,y,z),yaw):
        if collide:
            r=(lo+hi)*.5*s;d=(hi-lo)*s
            hit(*r,*d,trace=2)
def post_sign(txt,x,y,w=312,h=75,angle=90,color='navy',z=224):
    with local((x,y,0),angle-90):
        for s in [-1,1]:
            B('rail',w*.384*s,0,z/2,7,8,z)
            hit(w*.384*s,0,z/2,7,8,z,trace=3)
        poster(txt,0,0,z,w,h,90,color,t=6)
        hit(0,0,z,w,6,h,trace=3)
