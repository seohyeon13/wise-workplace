"""A1 finishing annex. A two-spindle carrier, inspection and flue monitoring.
The die-maintenance bay inside the original press hall retains its crew.
"""
from work_bench import *

def cap_driver():
    Z('wire',0,0,0,12.8,2.83,16)
    Z('foundry',0,0,-6.1,3.5,3.06,16)
    Z('ocean',0,0,-8.04,1.9,3.08,18,r2=2.63)
    Z('iron',0,0,-10.,2.53,2.04,12)
    Z('zinc',0,0,-11.72,1.33,1.25,16)
    for i in range(11):Z('rubber',0,0,-5.3+i*.94,.42,2.96,15)
    B('navy' if 'navy' in palette else 'blue',0,2.54,.17,2.7,1.3,8.1,.45)
    Z('skyblue',0,0,10.,10.,3.21,22)
    B('pvcWhite',2.96,0,11.4,.84,3.52,5.46,.21)
    for i in range(3):B('rail',3.417,0,13.23-i*.61,.15,1.91,.36)
    for z in [5.,14.]:Z('shadow',0,0,z,.38,3.44,17)
    Z('rubber',0,0,15.81,1.61,2.19,12)
    Z('iron',0,0,17.3,2.25,1.77,12)
    X('greenGlow',3.17,0,6.9,.54,.7,8)

def carrier():
    B('rail',0,0,0,56,28,3.,.6)
    for s in (-1,1):
        B('iron',s*21,0,3.,7.,22,4.64,.43)
        B('stripe',s*22,0,5.41,4.,13,1.,.19)
        B('slat',s*26,0,2.73,2,24,3)
        fastener(s*22,-8,5,1.24)
        fastener(s*22,8,5,1.24)
    B('zinc',2,0,5.9,37,16,3.61,.63)
    B('steel',0,0,8.4,28,11.2,1.4,.36)
    for dx in [-11.,0.,11.]:
        B('nickel',dx,-4.,10.3,3.7,3.1,3.,.32)
        Y('iron',dx,-4.,13.,4.86,3.,18)
        ring('zinc',(dx,-4.,13.),1.6,2.84,5.1,1,16)
        Y('shadow',dx,-1.33,13.,.13,1.44,14)
    X('steel',0,-4.,11.,32.,1.53,14)
    for dx in [3.,14.]:
        ring('shadow',(dx,3.5,9.),.93,2.56,1.23,2,18)
        ring('chrome',(dx,3.5,9.58),1.4,2.43,.53,2,18)
    barcode(-12,14.16,.03,14.,2.55,'7B')
def bolt_head():
    Z('darkSteel',0,0,-2.57,5.1,1.12,12)
    for i in range(6):Z('chrome',0,0,-4.71+i*.66,.151,1.29,11)
    Z('nickel',0,0,.44,.88,2.09,14)
    Z('steel',0,0,1.28,1.22,1.94,6)
    Z('shadow',0,0,1.92,.19,1.24,6)
    for i in (-1,1):B('saffron',i*1.52,0,1.938,.64,.63,.104)

def fasten():
    with cell(7,'AS-07','시트 힌지 브래킷 체결','브래킷 체결',(-2843,-10236,0)) as c:
        c.set([(0.,'치구 이송','0 / 2','점'),(1.86,'치구 위치 확인','0 / 2','점'),
              (3.18,'1번 체결','3.6','N·m'),(4.22,'1번 완료','8.2','N·m'),(6.02,'2번 체결','4.3','N·m'),
              (7.19,'2번 완료','8.1','N·m'),(8.42,'검사 기록 전송','2 / 2','점'),(11.11,'다음 공정 대기','OK','')])
        fitbench(c)
        with c.block('공구 지지대',3580):
            X('chrome',2.,-42.,192.,147,2.3,20)
            for x in [-74,74]:
                B('rail',x,-54.,194.,6,37,8.,1.)
                B('slat',x,-34.,189.,7,8,12.)
            B('skyblue',19,-41,191,17,14,11,1.)
            Y('dark',19,-41,179,11.,8.4,24)
            Y('stripe',19,-35,179,1.1,6.3,20)
            Y('iron',19,-34.,179,1.3,2.2,12)
            hose('rubber',[(19,-39,185),(28,-49,193),(28,-103,195),(80,-105,185),(86,-84,130)],1.03,8)
            B('iron',-2,-43.,93.85,209,37,5.,.71)
            for side0 in (-1,1):
                for x in (-149.,149.):
                    B('rail',x,-43.,82,89.,34.,19.,1.1)
                    B('slat',x+side0*28.,-43.,41.,6,29,82)
                    B('iron',x+side0*28.,-43.,3.,17,36,5)
                B('ocean',0,-43+side0*17,93,384,4.,9.)
                B('tool',0,-43+side0*17,97.5,384,3.6,.92)
            for j in range(42):Y('iron',j*8.1-168,-43.,92.,33.,4.,12)
            for x in [-171.,171.]:
                B('foundry',x,-43.,130.,66.,53.,8.,1.73)
                for sign in (-1.,1.):
                    B('foundry',x,-43.+sign*22.,110.,66.,9.,36.,1.)
                B('shadow',x+math.copysign(30.,x),-43.,110.,4.,44.,35.)
                B('wire',x,-43.,125.5,62.,36.,1.)
                B('dark',x,-43.,134.,49.,42.,3.,1.)
                B('stripe',x,-16.,105.,54.,1.,4.)
                hit(x,-43.,68.,72.,50.,135.,trace=3)
                for i in range(4):B('iron',x,-15.84,113+i*3.,49.,1.1,1.52)
            instruction_hook(-78,-86,133,c.code,c.job,['치구 번호 대조','두 점 체결 기록','외관 확인','검사대 인계'])
            B('ocean',83,-79,110,32,33,38.,3.)
            B('wire',83,-62.,112,30,2.5,26,1.18)
            for q in [-7,0,7]:X('alu',83,-61.,106+q,22,1.,9)
            B('slat',-57,-80,105,31,17,25)
            paddle(-57,-69,108)
            poster('A1    브래킷 조립',-5,-106,216.,166.,29.,90,'kelp',t=4.2)
        c.monitor(44,-78,135,51,75,'ocean',pedestal=91.)
        # Carrier exchange is phase matched to the preceding and following jig.
        # At the repeat seam the incoming bracket becomes the completed one.
        feed=ease(.16,1.83)
        # Both transfers start fully under their 66 cm hoods. In the
        # exchange frame the outgoing jig at x=0 takes over the same bolts.
        pitch=171.
        cx=pitch*(feed-1.)
        for j in [0,1]:
            with c.part('고정 치구 '+str(j),V(cx+pitch*j,-43.,98.),cycle=False,freeze=False):
                carrier()
                if j:
                    for x in [3.,14.]:
                        with local((x,3.5,9.89)):bolt_head()
        engage=bell(1.74,2.74,8.23,9.52)
        set1=ease(3.09,4.38)
        set2=ease(6.01,7.29)
        a=bell(2.26,3.,4.51,5.13)
        b=bell(5.2,5.92,7.42,8.19)
        feed2=ease(4.68,5.69)
        for j,sink in enumerate([set1,set2]):
            x=[3.,14.][j]
            with c.part('체결 나사 '+str(j),V(cx+x,-39.5,111.8-3.91*sink),rz(4.*360.*sink),cycle=False,freeze=False):bolt_head()
        aim=V(27*(1-engage)+(3.+11*feed2)*engage,-28.-11.5*engage,129.+4.56*(1-a-b)-3.91*(a*set1+b*set2))
        w=Human('Assembly',(0.,0.,2.48),-90.,lean=5.8+9.82*engage,low=.43+2.13*engage,turn=13.6*bell(8.8,9.55,10.87,11.69),
              tilt=17.+16.*engage,twist=3.-4.*a+4.1*b,sway=1.8*feed2*engage,gaze=mix(aim-V(0,0,17.),V(44,-78,135),bell(8.6,9.46,11.31,12.04)))
        pin=w.hand(1,aim,1.,'driver',normal=(1.,.08,0.),aim=(.04,-.97,-.13))
        w.hand(-1,(-16.,-36.,109.),bell(1.83,2.43,7.88,8.63),'steady',normal=(-.6,.32,.57),aim=(0.,-.78,-.45))
        with c.part('전동 드라이버',pin,rz((1.-engage)*11.-a*3.+b*2.1)):cap_driver()
        with c.part('비트',pin,rz(1440.*(set1+set2))):
            Z('iron',0,0,-14.68,6.21,.84,6)
            B('lemon',.8,0,-14.92,.23,.38,4.78)
            Z('chrome',0,0,-16.51,2.92,1.38,6)
        # Limit the balancer cable to the actual distance from the tool cap.
        lead=pin+V(0.,0.,18.4)
        end=V(19.,-41.,176.)
        axis=unit(end-lead)
        y=unit(np.cross(V(1,.01,.05),axis))
        r=np.stack([axis,y,unit(np.cross(axis,y))],axis=-1)
        with c.part('현수선',.5*(lead+end),r,V(norm(end-lead),1.,1.)):X('wire',0,0,0,1.,.743,8)
        c.cast(w,'조립')
        c.view((158,147,159),(0,-42,124),57)
        c.view((-18,-66,155),(8,-40,117),57,'AS-07-close')
        c.view((-133,268,191),(8,-67,118),67,'AS-07-wide')

def logistics():
    from work_inspect import scan,process_panel
    with cell(18,'IN-18','코일 입고 라벨 대조','코일 부속품',(-4777,-10334,0),-11) as c:
        scan(c)
    with cell(23,'AC-23','배기 풍량과 차압 확인','흡착탑 계측',(2458,-10257,0),-9) as c:
        process_panel(c,[(0,'점검 대기','01','호기'),(2.45,'유입 풍량','265','㎥/분'),(5.8,'차압 확인','340','Pa'),
                         (9.27,'계측 기록','3 / 3','건'),(10.6,'운전반 전송','완료','')],'환경',1,'teal')
        with c.block('계기 배관'):
            for j in range(3):
                hose('iron',[(61.,-74.,68.+j*19),(80.+j*9,-74.,68.+j*19),(80.+j*9,-74.,8.),(80.+j*9,-190.,8.)],3.31,10)
                X('brass',72.,-74.,68.+j*19.,6.3,5.2,8)
            for xx in (-44,44):
                B('rail',xx,-86,209.,4.,4.,77)
            poster('배기 처리   /   계측반',0.,-88.,236.,168.,29.,90,'kelp')
def shift():
    fasten()
    logistics()
