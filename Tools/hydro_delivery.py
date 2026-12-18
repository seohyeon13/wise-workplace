"""HP-60: physically follow each of 15 parts from feed to a numbered tray.

The open station faces -X. Positive Y is the player's right when looking at
the die. All positions use the original shop coordinates in centimetres.
The tray, lift, parts, rollers and intake doors use the Hydro animation clock.
"""
import numpy as np
import math
from crew_ik import (ts, mat3, ramp, gate, speed, folder, art, cache, read, write,
                     B, X, Y, Z, bolt, foot, tube, local, palette, link, label_patch,
                     plane)
from press_finish import BODY, PLINTH, ROUGH, METAL

SUFFIX='R2'
X0,Y0=-124.5,531.
PITCH=80.
SOURCE=36.
BED=133.291
BASE=70.
T=1.415
LAND=184/24
PRESS=8.
GROUP=40.
TURN=120.
GAIN=3.06
LIFT=21.6
IK=10.9
palette.update(hpBody=(*BODY,METAL,ROUGH),hpBase=(*PLINTH,METAL,ROUGH),
               hpEdge=(.21,.233,.236,.72,.392),hpClip=(.782,.421,.016,.112,.36),
               hpPan=(.026,.184,.176,.116,.387),hpDark=(.015,.033,.041,.18,.48))

def travel(t,a,b):
    return speed((t-a)/(b-a),.241)

def path(x,y,z):
    return np.column_stack(np.broadcast_arrays(np.zeros_like(ts)+x,y,z))

def batch_clock(g):
    return (ts-GROUP*g)%TURN

def tray_pose(u):
    # Full trays wait one group in the open inspection bay. The next
    # transfer takes them inside the right-hand collection cabinet.
    transfer=sum(travel(u,t+1.56,t+4.64) for t in (0.,40.,80.))
    y=Y0+PITCH*(-1.+transfer-2.*travel(u,89.3,96.5)-travel(u,102.8,108.7))
    z=BASE-36.*gate(u,85.71,88.86,110.9,115.4)
    return y,z

def pickup_x(t):
    return SOURCE-(SOURCE+18.)*ramp(t,.52,1.935)+(X0+18.)*travel(t,5.874,6.83)

def landing(t):
    # A 3.06 cm gravity drop from the open forks over two sampled frames.
    # The second half-step is the very small first rebound of the sheet.
    dt=np.clip((t-(LAND-2/24))*12.,0.,1.)
    return GAIN*(1.-dt*dt)+.085*gate(t,LAND,LAND+1/24,LAND+1/24,LAND+2/24)

def stock_level(u,j):
    # The remaining stock lowers only after the feed bar has retracted.
    return BED+T*(j-sum(ramp(u,i*PRESS+3.54,i*PRESS+4.08) for i in range(j)))

def cutout_pose(g,j):
    # The centre is present on the way in. At closure the circular insert
    # goes down through the bed. It recirculates entirely inside the base.
    u=batch_clock(g)
    t=u-PRESS*j
    slot=(5*g+j)*1.48
    x=SOURCE-(SOURCE+18.)*ramp(t,.52,1.935)+(SOURCE+18.)*travel(u,102.21,105.14)
    z=stock_level(u,j)-4.*ramp(t,3.36,3.515)
    z-=(BED-4.-(62.+slot))*ramp(t,3.515,4.046)
    z+=(BASE-36.+j*T-62.-slot)*ramp(u,105.27,109.61)
    z+=(BED-BASE+36.)*ramp(u,114.3,119.1)
    return path(x,Y0,z)

def part_pose(g,j):
    u=batch_clock(g)
    t=u-PRESS*j
    y,z=tray_pose(u)
    x=pickup_x(t)
    top=stock_level(u,j)
    base=z+T*j
    height=top+(base+GAIN-top)*ramp(t,6.86,7.45)
    height=np.where(t>=7.45,base+landing(t),height)
    # The enclosed magazine returns the same geometry behind opaque metal
    # for the seamless demonstration loop. No part ever changes size.
    back=travel(u,97.55,101.94)
    x=x+(SOURCE-X0)*back
    y=np.where((t<6.84)|(u>97.4),Y0,y)
    height=np.where(u>97.4,BASE-36.+j*T+(BED-BASE+36.)*ramp(u,114.3,119.1),height)
    return path(x,y,height)

def lift_pose():
    z=np.full_like(ts,BED)
    for j in range(5):
        t=(ts-j*PRESS)%GROUP
        z+=(BASE+j*T+GAIN-BED)*gate(t,6.86,7.45,7.79,8.91)
    stroke=(ts-4.)%PRESS+4.
    spread=IK+6.38*gate(stroke,179/24,185/24,8.96,9.35)
    return z,spread

def count_pose():
    # Six printed drum faces. 5/5 stays in front until the outgoing tray
    # actually leaves, instead of following the earlier press stroke.
    t=ts%GROUP
    progress=sum(ramp(t,PRESS*j+LAND,PRESS*j+LAND+.23) for j in range(5))
    return (progress-1.+ramp(t,2.37,2.62))*60.

def plate_name(g,j):
    return 'part06_%02d'%(g*5+j+1)

def atlas(rev):
    from PIL import Image,ImageDraw,ImageFont
    src=read(folder/'shift.json')['atlas']
    # Preserve the original warning label on the moving slide (cell 26).
    with Image.open(folder/(src+'.png')) as old:
        img=old.convert('RGB')
    assert img.size==(2048,3200)
    dark='#112832';light='#f3f1e7';gold='#ffbf43';mint='#a6f3d2'
    def print_cell(i,w,h,bg,callback):
        tile=Image.new('RGB',(w,h),bg)
        pen=ImageDraw.Draw(tile)
        def text(s,x,y,n,color=light,anchor='mm'):
            pen.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n),
                     anchor=anchor,fill=color)
        callback(pen,text)
        img.paste(tile.resize((512,320),Image.Resampling.LANCZOS),(512*(i%4),320*(i//4)))
    def nameplate(title,sub,accent):
        def paint(pen,text):
            pen.rectangle((28,26,43,343),fill=accent)
            text(sub,92,83,66,accent,'lm')
            text(title,88,228,137,light,'lm')
        return paint
    print_cell(0,974,375,dark,nameplate('빈 트레이','HP-60    /    IN',gold))
    print_cell(1,1050,375,'#134e50',nameplate('성형품 회수함','HP-60    /    OUT',mint))
    print_cell(2,1020,375,dark,nameplate('성형품 적재','P-06    /    HP-60',gold))
    print_cell(3,1010,339,'#134e50',lambda d,t:t('회수 대기',505,148,192))
    for j in range(3):
        def card(pen,text):
            pen.rectangle((0,0,203,239),fill='#f8bf51')
            text('%02d'%(j+1),100,105,127,dark)
            text('HP-60',485,107,118,light)
        print_cell(4+j,750,240,dark,card)
    for j in range(6):
        def dial(pen,text):
            text(str(j),203,172,296,mint if j==5 else gold)
            text('/ 5',546,188,205,light)
        print_cell(8+j,820,409,'#0d2028',dial)
    def arrow(pen,text):
        pen.rectangle((53,119,550,195),fill=gold)
        pen.polygon([(487,29),(746,158),(487,288)],fill=gold)
    print_cell(14,795,320,dark,arrow)
    print_cell(15,753,198,dark,lambda p,t:t('HP-60',376,86,142,light))
    name='T_HydroDelivery'+rev
    img.save(folder/(name+'.png'))
    return name

def sign(i,x,y,z,w,h):
    # Korean labels and the stop arrows share the press trim material.
    with link('root',1):
        label_patch(i,[x,y,z],w,h,-1)

def fixed():
    """Static supports form a compact, blocking extension of the press base."""
    front=X0-18.4
    with link('root'):
        for y in (434,499,563,632,705):
            for x in (X0-12.35,X0+12.35):
                foot(x,y,r=3.42)
                B('hpBase',x,y,14.,5.4,5.4,19.,.52)
            B('frame',X0,y,17.3,30.,6.6,4.6,.44)
        # Enclosed return behind the doors. A short neck joins the press.
        for s in (-1,1):
            B('hpBase',X0+s*16.64,571.,40.,2.24,290.,43.6,.55,50.)
            B('hpDark',X0+s*16.27,571.,62.18,2.6,289.,2.14,.33,52.)
        B('hpBase',X0,571.,20.26,34.54,290.,3.21,.58,43.)
        for y in (427.,715.):B('hpBase',X0,y,42.23,34.98,2.10,41.81,.42)
        B('hpBase',-92.4,Y0,45.,37.4,39.,42.7,.9)
        # Alternating industrial access panels and recessed flush latches.
        for i,y in enumerate((451,491,531,571,611,651,691)):
            col='hpBody' if i in (0,6) else 'hpBase'
            B('hpDark',front+.56,y,40.,.76,38.99,35.46,.255)
            B(col,front+.21,y,40.,.72,38.33,34.81,.245)
            if i in (1,3,5):
                for n in range(4):
                    B('frame',front-.186,y,29.+2.49*n,.38,19.93,.98,.147)
                    B('hpEdge',front-.37,y,29.46+2.49*n,.46,20.,.34,.071)
                B('wire',front-.224,y+12.,48.5,.54,3.,7.46,.211)
                X('zinc',front-.541,y+12.,50.,.528,.812,9)
            for side in (-1,1):
                for z in (24.79,55.15):
                    bolt(front-.06,y+side*16.91,z,.542)
        for y in (451,691):
            # The door retracts behind the overhead beam on each side.
            # Cutaways remain closed during the hidden tray return.
            s=-1 if y<Y0 else 1
            inside=y-s*23.8
            for a in (-1,1):
                B('hpBody',X0+a*16.73,y,74.2 if s>0 else 72.6,2.17,47.67,25.6 if s>0 else 21.3,.481)
            B('hpBody',X0,y+s*22.9,74.89 if s>0 else 72.59,34.52,2.04,26.54 if s>0 else 21.94,.46)
            # Stay below the button consoles on the left side.
            cap=87. if s>0 else 82.49
            B('hpBody',X0,y,cap,35.89,47.99,2.31,.46)
            # Overlap both jambs and the shutter. The previous thin header
            # left an oblique sight line over the closed collection door.
            B('hpDark',X0,inside,83.86 if s>0 else 81.94,35.41,2.04,
              6.57 if s>0 else 2.64,.241)
            B('hpEdge',X0,inside-s*1.04,81.38,31.,.44,1.21,.095)
            B('hpDark',X0,inside,63.87,32.,1.42,4.34,.18)
            for n in range(5):
                B('slate',X0+1.1,y+s*(1.+n*2.95),cap+1.32,19.9,1.47,.43,.115)
            for x in (X0-16.42,X0+16.42):
                B('hpBase',x,inside,73.19,2.48,3.37,20.89,.228)
                B('amber',x,inside-s*1.752,77.,1.76,.27,7.19)
            B('tool',front+.105,y,74.6,1.14,39.41,15.16,.34)
            for off in (-18.,18.):X('nickel',front-.54,y+off,74.65,.15,.54,8)
        # Paired cap strips and recessed powered rollers.
        for s in (-1,1):
            B('steel',X0+s*16.44,571.,64.38,2.512,194.52,3.08,.22,38.)
            B('nickel',X0+s*16.44,571.,66.,2.21,194.43,.23,.075,39.)
        B('hpDark',X0,571.,60.75,32.,193.9,1.6,.33)
        for j in range(24):
            y=479.+8.*j
            X('tool',X0,y,63.,34.,.89,10)
            X('zinc',front+.13,y,63.,.78,.98,8)
        # Lift rails flank the discharge. Keep the view from the aisle open.
        for s in (-1,1):
            y=Y0+s*LIFT
            B('hpBase',-104.6,y,113.1,4.36,4.57,59.96,.411)
            B('hpBase',-112.15,y,82.96,19.91,5.58,3.36,.476)
            Z('nickel',-119.1,y,117.52,69.2,1.43,12)
            Z('steel',-109.94,y,117.52,69.2,.88,10)
            B('hpBase',-111.36,y,152.26,21.41,6.77,3.64,.614)
            B('hpClip',-122.17,y,152.16,.42,5.84,2.39,.104)
            for x in (-119.1,-109.94):
                Z('tool',x,y,154.24,.83,1.24,6)
            tube('tool',[-104.6,y,92.],[-82.,y,97.7],2.22,9)
        # Small inlaid drum reads tray fill, and travels with the lift clock.
        B('hpDark',front-.322,539.,46.,1.28,51.81,15.66,.42)
        for a in (-1,1):
            B('frame',front-1.09,555.,46.+a*4.83,1.62,17.37,2.81,.374)
            B('frame',front-1.07,555.+a*8.07,46.,1.44,1.94,11.07,.361)
        B('tool',front-.39,611.,46.,1.215,36.,13.,.52)
        for y in (491.,580.,650.):
            B('hpDark',front-.38,y,46.,1.098,16.37,7.3,.437)
        # Opaque housing around the lower end of the stock magazine.
        B('hpBase',34.,Y0,112.32,31.54,31.89,41.62,.621)
        B('tool',35.8,Y0,132.45,26.36,29.3,1.51,.18)
        for s in (-1,1):
            B('hpBase',36.,Y0+s*13.76,140.54,25.63,2.14,15.2,.326)
        B('hpBody',36.,Y0,147.67,27.91,30.41,2.21,.418)
        # Recess for the circular offcut visible when the workpiece clears.
        Z('hpDark',-18.,Y0,133.252,.043,4.836,28)
        Z('tool',-18.,Y0,115.822,33.45,5.31,18)
        # Narrow bridge from the existing die support up to the receiving fork.
        B('steel',-101.,Y0,132.73,24.25,27.71,1.04,.108)
        for s in (-1,1):
            y=Y0+s*14.8
            B('hpBase',-100.21,y,129.1,26.44,3.89,11.57,.476)
            B('hpClip',-101.,y,135.06,21.118,2.673,.613,.119)
            B('tool',-101.61,y,123.4,21.,3.5,2.4,.321)
            tube('zinc',[-108.,y,124.1],[-87.,y,103.3],1.763,9)
    sign(0,front-.581,451,74.6,33.,12.93)
    sign(1,front-.581,691,74.6,34.8,12.92)
    sign(2,front-1.07,529.14,46.,29.8,11.82)
    sign(3,front-1.11,611.,46.,32.,10.94)
    for y in (491.,580.,650.):sign(14,front-1.03,y,46.,15.73,6.45)

def make_tray(index):
    # Low side cutouts leave the thin lifting forks a clear exit.
    B('hpPan',0,0,-1.72,29.3,32.62,3.03,.58)
    B('hpDark',0,0,-.183,25.09,27.65,.338,.083)
    for s in (-1,1):
        B('hpEdge',s*9.,0,-3.38,2.79,32.,.60,.138)
        B('hpPan',0,s*15.19,1.07,28.88,2.28,2.64,.284)
        B('hpPan',s*13.54,0,1.14,2.19,30.61,2.88,.269)
        # The middle of the front lip is low, so all five cut edges show.
        for d in (-1,1):
            B('hpPan',s*12.376,d*13.971,4.,3.28,3.481,8.61,.376)
            B('hpClip',s*12.376,d*13.971,8.27,3.19,3.44,.38,.092)
            X('zinc',s*14.078,d*13.971,5.33,.17,.56,7)
    B('hpDark',-14.742,0,-.20,.38,16.8,5.49,.114)
    label_patch(4+index,[-14.994,0,-.18],15.76,4.93,-1)

def blank():
    plane('zinc',-11.,11.,-12.,12.,(0.,0.,4.68),0.,T,7)
    for s in (-1,1):
        # Satin edge with a narrow shear line; readable in a stack.
        B('hpEdge',s*10.951,0,T*.5,.112,23.94,T-.038)
        B('hpEdge',0,s*11.952,T*.5,21.96,.115,T-.036)
        B('zinc',s*10.973,0,T-.352,.106,23.91,.498)
        B('steel',0,s*11.97,T-.352,21.83,.102,.498)

def moving(b):
    phase=ts%PRESS
    # Independent physical pieces. The camera can track the same holed
    # plate beyond the old end point, through two separate tray advances.
    for g in range(3):
        y,z=tray_pose(batch_clock(g))
        org=[X0,Y0+PITCH*(g-1),BASE]
        with b.body('tray06_%d'%(g+1),org,path(X0,y,z)),local(org):
            make_tray(g)
        for j in range(5):
            org=[X0,Y0+PITCH*(g-1),BASE+j*T]
            with b.body(plate_name(g,j),org,part_pose(g,j)),local(org):
                blank()
            with b.body('core06_%02d'%(g*5+j+1),org,cutout_pose(g,j)),local(org):
                Z('zinc',0.,0.,T/2,T,4.676,28)
    # A separate captive pusher follows the trailing edge, then returns
    # while the lift is disengaging. The feed bar stays behind the die.
    with b.body('feed06',[0,0,0],path(SOURCE+12.75-(SOURCE+18.)*gate(phase,.52,1.935,2.061,3.474),Y0,133.42)):
        B('bronze',0,0,.542,3.478,23.69,1.102,.206)
        B('steel',13.6,0,.46,24.,6.7,.864,.096)
    shoe=gate(phase,5.453,5.816,6.878,7.018)
    eject=(X0+18.)*travel(phase,5.874,6.83)*(1.-travel(phase,7.04,7.978))
    with b.body('eject06',[0,0,0],path(-5.83+eject,Y0,131.29+2.631*shoe)):
        for s in (-1,1):B('bronze',0,s*10.22,0,2.317,2.516,1.283,.211)
    # Vertical forks take the load flush with the slide bed, lower it to
    # just above the stack, part laterally and come up outside the sheet.
    z,spread=lift_pose()
    for side,name in [(-1,'L'),(1,'R')]:
        y=Y0+side*LIFT
        org=[X0,y,BED]
        with b.body('lift06_'+name,org,path(X0,y,z)),local(org):
            B('hpBase',9.72,0,14.044,14.77,5.14,4.04,.45)
            B('steel',5.40,0,6.43,4.48,4.814,12.95,.36)
            B('hpBase',1.31,0,1.6,11.85,4.89,6.52,.421)
            B('hpClip',-4.777,0,1.78,.292,4.312,4.459,.144)
            for x in (5.40,14.56):
                Z('tool',x,0,14.32,4.065,1.92,10)
            for a in (-1,1):
                bolt(-4.86,0,1.8+a*1.22,.365)
        with b.body('fork06_'+name,org,path(X0,Y0+side*spread,z)),local(org):
            B('steel',0,0,-.637,18.65,3.73,1.251,.197)
            B('hpEdge',0,side*2.096,-.534,12.34,1.61,1.36,.094)
            B('hpClip',-8.89,0,-.72,.952,3.81,1.23,.083)
            for x in (-2.19,4.62):
                Y('nickel',x,side*6.,-.69,10.,.58,9)
    # A pair of rolling doors close before the lift inside the housing
    # moves. Only an empty tray ever emerges on the left.
    q=ts%GROUP
    doors=gate(q,.72,1.435,4.785,5.536)
    for s,name in ((-1,'In'),(1,'Out')):
        y=Y0+(PITCH if s<0 else 2.*PITCH)*s-s*23.8
        org=[X0,y,73.51]
        with b.body('door06_'+name,org,path(X0,y,73.51-19.27*doors)),local(org):
            B('slate',0,0,0,31.41,1.194,15.396,.214)
            for n in range(-3,4):
                B('hpEdge',0,-s*.682,2.019*n,30.743,.361,1.762,.111)
            B('hpClip',0,-s*.71,7.21,30.41,.36,1.17,.132)
    # Surface velocity matches the indexed carrier transfer, four turns
    # per pitch. The brass plug on each outer end makes rotation readable.
    turns=np.floor(ts/GROUP)+travel(q,1.56,4.64)
    roll=mat3(0,0,-1440.*turns)
    r=PITCH/(8.*math.pi)
    for j in range(24):
        p=[X0,479.+8*j,BASE-3.68-r]
        with b.body('roller06_%02d'%j,p,angles=roll),local(p):
            X('steel',0,0,0,28.996,r,12)
            for x in (-12.42,12.42):
                X('hpEdge',x,0,0,1.541,r+.009,12)
            B('nickel',0,0,r-.084,22.66,.436,.201)
            X('bronze',-14.55,0,1.764,.14,.502,7)
    # Actual rotating register, with a separate label on each face.
    p=[-137.75,555.,46.]
    with b.body('filled06',p,angles=mat3(0,count_pose(),0)):
        for i in range(6):
            with local(p,-60*i,1):
                B('hpDark',-6.64,0,0,.124,14.,7.73)
                label_patch(8+i,[-6.738,0,0],13.897,6.89,-1)

def sounds(audio):
    # Keep the same sound family and variation of the original press.
    track=audio['tracks']['Hydro']
    track[:]=[e for e in track if not e['bone'].startswith(('part06_','tray06_','door06_'))]
    for i in range(15):
        track.append(dict(sound='Catch',t=round(PRESS*i+LAND,5),bone=plate_name(i//5,i%5),
                          pitch=round(1.055-.019*(i%5),4),gain=.198))
    for i in range(3):
        track.append(dict(sound='Roll',t=GROUP*i+1.56,bone='tray06_%d'%(i+1),pitch=1.231,gain=.091))
        track.append(dict(sound='Latch',t=GROUP*i+5.46,bone='door06_Out',pitch=.934,gain=.121))
    track.sort(key=lambda e:e['t'])

def publish(revision,doc,audio):
    from crew_equipment import make_fixture
    from drive_line import Batch,hydraulic,drive
    rev=revision+SUFFIX
    rig=Batch('Hydro','P–06 · 2차 성형과 완성품 회수')
    hydraulic(rig)
    entry=rig.finish(rev)
    motion=read(drive/'motions.json')
    assert set(motion['rigs']['Hydro']['groups'])==rig.baked
    motion['rigs']['Hydro']=dict(entry,groups=sorted(rig.baked),joints=list(rig.bind))
    motion['collectorRevision']=rev
    write(drive/'motions.json',motion)
    doc['roles']['Hydro']=entry
    tray=make_fixture('Collector',fixed,rev,'complex')
    doc['fixtures']['Collector']=tray
    doc['collector']=dict(revision=rev,atlas=atlas(rev),capacity=5,trays=3,
                          release=LAND,period=PRESS,transferStep=PITCH)
    sounds(audio)
    return [entry['mesh'],tray['mesh']]

if __name__=='__main__':
    doc=read(folder/'shift.json')
    audio=read(art/'Audio/events.json')
    files=publish(doc['castRevision'],doc,audio)
    write(folder/'shift.json',doc)
    write(art/'Audio/events.json',audio)
    print('Export',' '.join(files),flush=True)
