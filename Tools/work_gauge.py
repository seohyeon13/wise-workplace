"""Dimensional inspection. The plunger, needle, displayed reading, pen tip
and individual ink strokes are driven by the same timed measuring pass."""
from work_bench import *
def dial_test(c,job='가공품 외경',kind=0):
    fitbench(c,90,213,86,True,'foundry',True,1)
    title=['외경 기록지','두께 기록지','면 높이 측정표'][kind]
    units=['41.982','15.016','22.009'][kind]
    c.set([(0,'측정대 기준점','00.000','mm'),(1.21,'시편 고정','01','EA'),(2.41,'측정자 하강','···',''),
       (3.64,job,units,'mm'),(6.44,'측정자 복귀','OK',''),(8.49,'점검표 기록','01','LOT'),
       (10.64,'기록 대조','일치','')])
    c.monitor(-49.,-80.,146.,52.,106.,'rail',pedestal=91.)
    with c.block('측정기 프레임',3120):
        B('darkSteel',-13,-49,95.,57.,52,8.,1.71)
        B('darkSteel',-13,-49,100.,56,51,4.,.73)
        for k in [-1,1]:
            B('darkSteel',-11+9.4*k,-46,105,6,17,5.8,1.)
            B('nickel',-11+9.4*k,-46,108.,4.4,15.,1.32)
        Z('chrome',-3,-67,125.,47,3.03,20)
        Z('shadow',-3,-67,106,7,6,18)
        B('foundry',-3,-56,138,14,27,7.,1.13)
        B('slat',-3,-66.,138.,12.,13.4,10.5,1.65)
        for i in range(8):Z('iron',-3,-67.,143.5+i*.68,.236,3.18,18)
        for j in (-1,1):
            X('tool',-3+j*7.,-66.,138.,9.3,1.34,12)
            X('rubber',-3+j*12.,-66.,138.,3.9,3.06,14)
            for deg in (0.,45.,90.,135.):
                with local((-3+j*12.,-66.,138.),deg,0):B('wire',0.,0.,0.,4.63,7.23,1.84,.38)
        X('steel',-4,-46,138,19,4.5,14)
        Z('darkSteel',-10,-46,129,18,4.7,17)
        Y('nickel',-10,-45.,139.,11,6.3,14)
        Y('iron',-10,-39.,139.,6,13.34,25)
        B('slat',13.,-59.,116.,7.,7.,31.,1.4)
        Y('steel',13.,-52,130,16.,4.7,12)
        if kind==0:
            X('iron',-11,-46,111.16,36,2.58,28)
            X('zinc',-10,-46,111.16,24.71,2.61,26)
            for xx in [-28,-23,2,5.7]:X('tool',xx,-46,111.16,1.25,3.,21)
        elif kind==1:
            B('wood',-10,-46,109.64,34.,17.,2.19,.4)
            B('stock2',-10,-46,111.56,34.,17.,1.62,.29)
        else:
            B('slat',-10,-46,109.64,34.,17.,2.15)
            B('teal',-10,-46,112.3,32,15.,3.3,.41)
        for k in range(4):
            fastener(-13+22*(1 if k<2 else -1),-49+20*(-1)**k,102,1.57)
        checklist(30.,-40.,91.72,c.code,job,title,['영점 확인','측정면 상태',job,'반복 측정','검사자'],True,23.5,tint='foundry')
        for j in range(3):
            bin_box(68.+j*2.,-62.+j*6.,91.+j*13.,33.,40.,13.,['ocean','teal','slat'][j],'INS')
        for j in range(4):
            if kind==0:X('zinc',73.,-56.-j*6.,122.,23.,2.46,14)
            else:B('wood2' if kind==1 else 'iron',73.,-56.-j*6.,122.,23.,5.86,3.73,.48)
        poster('품질 확인   /   '+job,0,-101,217.,172.,30.,90,'navy')
        instruction_hook(-81,-81.,123.,c.code,job,['일련번호 확인','외관 확인','기준시편 보관'])
    down=bell(2.31,3.56,5.42,6.28)
    tap=bell(.84,1.38,6.31,7.15)
    press=bell(1.28,2.03,6.64,7.45)
    with c.part('레버',(13.,-43.,130.),ry(down*58.-43.)):
        X('iron',0.,0.,0.,7.,4.2,12)
        X('zinc',6.7,0.,0.,14.,1.89,13)
        X('foundry',13.,0.,0.,8.,3.92,16)
        Y('rubber',13.,4.,0.,12.,2.4,13)
        Y('slat',13.,8.8,0.,5.,2.72,15)
    angle=ry(down*58.-43.)
    handle=V(13.,-43.,130.)+apply(angle,[13.,9.8,0.])
    surface=[113.77,112.37,114.0][kind]
    gauge=119.3-(119.3-surface)*down
    with c.part('측정촉',V(-10.,-46.,gauge)):
        Z('chrome',0.,0.,5.69,10.53,1.09,13)
        Z('wire',0.,0.,.62,1.2,.473,9)
    needle=-107.+128.*down+9.4*bump(3.52,.075)-4.44*bump(3.65,.06)
    dial(c,-10.,-36.66,139.,11.91,needle,'비교 측정기')
    # A quarter turn of the body precedes the written check. The pen is
    # returned to its rest in the document holder before the next cycle.
    pick=bell(6.83,7.69,11.49,12.13)
    write=bell(7.71,8.33,10.42,11.26)
    # Rows 1 and 2 already contain the reference and surface checks.
    # Draw into rows 3 and 4 of the form's actual status column.
    shift=ease(9.04,9.58)
    timing=[(8.51,8.68,8.93),(9.73,9.91,10.16)]
    small=ease(*timing[0][:2])+ease(*timing[1][:2])-shift
    long=ease(*timing[0][1:])+ease(*timing[1][1:])-shift
    penx=35.21+.43*small+.88*long
    peny=-37.29+1.864*shift+.45*small-.88*long
    contact=bell(8.35,8.49,8.95,9.11)+bell(9.53,9.71,10.2,10.36)
    restPt=V(48.4,-38.7,92.89)
    point=mix(restPt,V(penx,peny,97.46-5.374*contact),write)
    lift=bell(7.7,8.19,10.67,11.18)
    point+=V(0.,0.,3.6*lift*(1.-write))
    # The first hand steadies the job. After measurement it slides to
    # the opposite edge of the clipboard, leaving the status column clear.
    settle=bell(7.14,7.93,10.77,11.67)
    left=mix(V(-24.,-39.,111.74),V(18.6,-31.8,95.88),ease(6.39,7.99))
    w=Human('Quality',(0,0,2.48),-90.,lean=5.+8.*tap+13.*pick,low=1.1+3.*pick,twist=4.16*tap+14.05*pick,
            sway=2.74*pick-1.2*tap,tilt=12.,gaze=mix(mix(V(-10,-44,112),V(-8.,-42.,139.),bell(2.08,2.66,5.51,6.14)),point,pick))
    nudge=ease(6.39,7.69)
    w.hand(-1,left,tap+settle,'steady',
           normal=mix(V(-.85,.48,.13),V(0.,0.,-1.),nudge),
           aim=mix(V(.14,-.97,-.21),V(.86,-.41,-.32),nudge))
    yaw=-101.5-4.*small+5.4*long+1.18*write*sin(T*4.)
    right=w.hand(1,mix(handle,point,nudge),np.minimum(1.,press+pick),'driver',
                 normal=(1.,.12,.15),aim=(.12,-.72,-.72),pen=(yaw,nudge))
    written=contact>.98
    assert np.max(np.linalg.norm((right-point)[written],axis=1))<.19
    # The two check strokes share the same path and clock as the nib.
    tip=mix(restPt,right,bell(7.69,7.79,11.25,11.44))
    rot=writing_frame(yaw)[2]
    with c.part('기록 펜',tip,rot):
        Z('nickel',0.,0.,.86,1.72,.085,12,r2=.55)
        Z('ocean',0.,0.,7.51,11.62,.595,12)
        Z('rubber',0.,0.,3.56,3.85,.63,12)
        for z in [2.26,3.04,3.86,4.64,5.4]:Z('darkSteel',0.,0.,z,.16,.65,12)
        Z('lemon',0.,0.,11.89,1.92,.627,12)
        Z('nickel',0.,0.,13.87,1.85,.695,11)
        B('chrome',0.,.68,11.59,.48,.236,4.73,.08)
    with c.block('기록 도구 홀더',2530):
        Z('foundry',48.4,-38.7,91.38,2.11,2.74,15)
        Z('nickel',48.4,-38.7,92.56,.76,1.54,14)
    for i,(begin,knee,end) in enumerate(timing):
        for j,(x,y,dx,dy,a,b) in enumerate([(35.21,-37.29,.43,.45,begin,knee),
                                            (35.64,-36.84,.88,-.88,knee,end)]):
            angle=math.degrees(math.atan2(dy,dx))
            with c.part('확인 획 %d.%d'%(i+1,j+1),(x,y+1.864*i,92.043),rz(angle),
                scale=V(ease(a,b),1.,1.),start=a,stop=12.93,casts=False,freeze=False,cycle=False):
                length=math.hypot(dx,dy)
                B('foundry',length*.5,0.,0.,length+.05,.225,.086)
    c.cast(w,'검사')
    c.view((128,140,163),(4,-43,121),57)
    c.view((-85,17,136),(-7,-42,127),57,c.code+'-read')
    c.view((18,-19,145),(33,-41,96),46,c.code+'-pen')
    c.view((26,-33,171),(35,-40,93),31,c.code+'-ink')
