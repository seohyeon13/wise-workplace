"""Interactive automatic split doors. The fixed frame and two moving leaves own separate collision."""
from campus_mesh import *
PORTS=[
    # key, name on HUD, outward yaw, sliding rail offset, underside of head, jamb colour
    ('East','A1  프레스동 동문',0.,32.,251.,'bay'),
    ('West','A1  프레스동 서문',180.,32.,251.,'bay'),
    ('Shipping','D1  출하 물류동 동문',0.,31.,246.,'mint'),
    ('Assembly','B1  조립동 남쪽 입구',0.,34.,267.,'cargo'),
    ('AssemblyNorth','B1  조립동 북쪽 입구',0.,34.,267.,'cargo'),
    ('Office','C1  기술사무동 서문',180.,49.,276.,'baydark'),
    ('OfficeSouth','C1  기술사무동 남문',90.,49.,276.,'baydark'),
    ('Distribution','D2  물류센터 출하실',90.,34.,260.,'mint'),
    ('Gatehouse','G1  경비실',0.,32.,247.,'baydark')]
def leaf(a,s,h,m,storefront=False):
    z0=4.2;z1=h-5.
    width=a+1.8
    mid=s*width*.5
    # Top-hung, with a safety edge on the meeting stile.
    web=6.3 if storefront else 8.
    bottom=29. if storefront else 101.
    top=h-(34. if storefront else 53.)
    B(m,0.,mid,(bottom+z0)/2,6.,width-.5,bottom-z0,1.)
    B(m,0.,mid,(top+z1)/2,6.,width-.5,z1-top,1.)
    for v in (.5*web,width-.5*web):
        B(m,0.,v*s,(bottom+top)/2,6.,web,top-bottom+1.,.8)
    B('rubber',0.,s*.66,(z1+z0)*.5,7.1,1.51,z1-z0)
    B('dark',0.,mid,z0+1.1,7.3,width-1.,4.)
    B('slat',0.,mid,17.,6.8,width-3.,17.)
    for y in (web,width-web):
        B('alu',0.,y*s,(bottom+top)*.5,6.7,2.5,top-bottom)
    for z in (bottom,top):B('alu',0.,mid,z,6.7,width-3.,2.5)
    # One pane only, to avoid translucent layering artifacts.
    y0,y1=mid-(width-2.*web)*.5,mid+(width-2.*web)*.5
    face('clear_',[(0.,y0,bottom),(0.,y1,bottom),(0.,y1,top),(0.,y0,top)])
    if storefront:
        B('frost',0.,mid,113.,1.9,width-.5,13.)
        B('sea',0.,mid,104.,2.,width-.5,3.)
        B('chalk',0.,mid,124.,1.7,width-.5,3.)
    else:
        B('slat',0.,mid,89.,6.8,width-3.,6.)
        B('rail',0.,mid,83.,6.7,width-3.,4.)
    for side in (-1.,1.):
        y=s*12.
        x=side*4.
        if not storefront:
            badge('Mark',x,mid,48.,min(43.,width-11.),19.,0 if side>0 else 180,'dark',1.2)
        # A rigid vertical bar has space behind it for the gloved fingers.
        for z in (105.,145.):
            X('rail',side*5.,y,z,5.,4.25,12)
            X('alu',side*8.,y,z,9.,2.42,10)
        Z('alu',side*12.,y,125.,44.,2.34,14)
        Z('dark',side*12.,y,125.,30.,2.49,14)
        for z in (109.,141.):Z('saffron',side*12.,y,z,2.31,2.55,12)
        key='Left' if s*side>0 else 'Right'
        badge(key,x+side*.15,mid,h-24.,22.,18.,0 if side>0 else 180,'dark',1.)
def guide(a,h,m,code,depth):
    B('dark',0.,0.,h+3.,16.,4*a+23.,20.,1.6)
    B('alu',12.,0.,h+7.,11.,4*a+25.,12.,1.)
    B(m,9.,0.,h-1.,9.,4*a+25.,6.)
    for t in (-1.,1.):
        B('saffron',15.,t*(2*a+2.),h+4.,6.,17.,16.)
        B('dark',0.,t*(2*a+7.),20.,9.,7.,31.)
    B('shadow',13.,0.,h-4.,14.,39.,12.,2.)
    B('greenGlow',21.,0.,h-4.,3.,22.,3.)
    # Right-hand call station on each face. The sliding panels pass behind
    # the control. Its mounted push pad can actually be reached from either side.
    for side in (-1.,1.):
        front=29. if side>0 else -depth
        cy=-side*(a+19.)
        B(m,front-side*8.,cy,h*.5,7.,11.,h-1.)
        B('dark',front-side*6.,cy,130.,9.,17.,34.,2.)
        B('slat',front-side*1.7,cy,130.,3.,14.,31.)
        B('shadow',front,cy,137.,2.,10.,11.)
        B('greenGlow',front+side,cy,138.,2.,7.,2.)
        X('dark',front+side,cy,123.,4.,5.22,12)
        X('mint',front+side*3.,cy,123.,2.,4.3,12)
        X('greenGlow',front+side*4.,cy,123.,.55,2.8,12)
def make():
    doors={}
    for i,(key,title,yaw,d,h,m) in enumerate(PORTS,1):
        x,y,a=db['doors'][key]
        p=np.array([x,y,0.])+rot(yaw)@[d,0.,0.]
        p=p.round(3).tolist()
        deep=d+{'East':55.,'West':55.,'Shipping':43.,'Assembly':19.,'AssemblyNorth':19.,
                'Distribution':22.,'Office':23.,'OfficeSouth':23.,'Gatehouse':22.}[key]+15.
        # Shared geometry for equal-sized openings, with distinct controller states.
        same={'West':'East'}.get(key)
        gid='Slider'+key
        if not same:
            for s in (-1,1):
                with layer(gid+('Left' if s<0 else 'Right'),'solid',True,'Access',at=[0.,0.,0.]):
                    leaf(a,s,h,m,key.startswith('Office'))
            with layer(gid+'Rail','solid',True,'Access',at=[0.,0.,0.]):guide(a,h,m,key,deep)
            for suffix in ['Left','Right','Rail']:at(gid+suffix,p,yaw)
        else:
            for suffix in ['Left','Right','Rail']:instance(gid+suffix,'Slider'+same+suffix,p,yaw)
        doors[key]=dict(index=i,caption=title,at=p,yaw=yaw,range=257.,travel=a+4.,clearance=a-10.,backSwitch=deep+4.25,
                       left=gid+'Left',right=gid+'Right',rail=gid+'Rail',duration=1.04 if a<95 else 1.17)
    db['access']=doors
    with layer('A1Wayfinding','none',False,'A1',False,dist=4640.):
        for s in (-1.,1.):
            for x in (648.,886.):
                arrow(s*x,1100.,0. if s>0 else 180.,.48,'chalk',1.36)
if __name__=='__main__':
    begin('Y01')
    db.update(read(ART/'site.json'))
    make()
    write(ART/'site.json',db)
