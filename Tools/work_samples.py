"""Small-lot sample handling. A sealed reference pot travels from a rack to
the pan, stays during the reading, then returns to its numbered impression."""
from work_bench import *

def sample_jar(m='teal',code='01',color='wheat',content=0):
    Z('iron',0.,0.,.38,.76,5.1,19)
    Z('ice',0.,0.,7.8,14.8,5.01,19)
    Z('steel',0.,0.,14.67,2.1,4.82,17)
    Z(m,0.,0.,16.,2.8,5.56,23)
    for k in range(20):
        with local((0.,0.,16.),k*18.):
            B(m,5.61,0,0,.4,.66,2.45)
    Z('paper',0.,0.,17.47,.21,3.69,19)
    Z(color,0.,0.,17.67,.27,2.22,19)
    B('pvcWhite',0.,4.58,8.,6.9,1.54,8.21,.31)
    B(m,0.,5.349,11.,6.83,.28,1.5)
    poster(code,0.,5.39,8.46,6.4,3.66,90,'ice',t=0.)
    for j in range(11):B('darkSteel',-2.34+j*.478,5.45,5.61,.23,.13,1.43)

def sample_test(c,kind,stages):
    c.set(stages)
    cap=['ocean','emerald','saffron','teal'][kind]
    tint=['darkSteel','skyblue','wheat','ice'][kind]
    fitbench(c,90,207,85,True,cap,kind!=1,1)
    with c.block('시료 계량대',3640):
        B('slat',-9.,-54.,94.,44.,43.,6.8,1.)
        B('pvcWhite',-9.,-54.,99.,42.,42.,7.21,1.36)
        Z('wire',-9.,-54.,104.,3.,17.4,27)
        Z('tool',-9.,-54.,106.,1.6,15.88,27)
        Z('steel',-9.,-54.,106.84,.67,15.,26)
        Y('wire',-22.,-32.76,98.35,1.1,2.47,17)
        B('wire',-5,-32.63,98.,19.,2.,6.)
        B('darkSteel',-5.,-31.48,98.,15.9,.61,5.)
        for j in range(3):B('greenGlow',-9.+3.63*j,-31.09,98.,2.2,.23,2.44)
        B('iron',-32.,-41.,119.,18.,17.,13.,1.27)
        B(cap,-32.,-31.,119.,16.,3.,11.,.61)
        Y('tool',-26.73,-29.,119.,4.,3.2,16)
        Y('signal',-37.,-28.,119.,4.,2.45,13)
        B('rail',-32.,-42.,104.,8,10,23)
        B('darkSteel',41.,-54.,92.3,48.,55.,3.,.8)
        for i in range(3):
            for j in range(3):
                x=26+i*15.
                y=-39.-j*16.5
                ring('alu',(x,y,95.),6.38,7.21,3.34,2,17)
                if i==j==0:continue
                with local((x,y,94.),(j-i)*8.35):
                    sample_jar(cap if j==0 else 'foundry','0'+str(1+i+j*3),tint)
        if kind==1:
            B('iron',0.,-96.,145.,189.,6.,91.,1.)
            B('pvcWhite',0.,-92.5,145.,184.,2.,86.)
            for u in [-91.,91.]:B('slat',u,-98.,152.,8.,7.,131.)
            light_bar(0,-74,208,175.)
        instruction_hook(76.,-83.,133.,c.code,c.job,['시료 번호 대조','용기 상태','계량값','판정 기록'])
        for i in range(2):
            bin_box(-64.,-64.+i*2.7,91.+i*14.,54,46,14.,cap if i else 'rail')
        if kind==1:
            from field_regrind import regrind
            # Bottom is at 107 cm. Keep the outermost pieces behind the
            # lowered front of the sampling bin.
            with local((0.,0.,4.7)):
                regrind(9,-64.,-61.8,20.45,17.52,9.18)
            poster('PP   /   12',-64.,-37.51,109.05,28.,4.,90,'navy',t=.16)
        for k in range(0 if kind==1 else 27):
            x=-84.+(k*17)%41
            y=-76.+(k*17)%33
            with local((x,y,111+k%5*.9),k*53):
                if kind==0:
                    X('alu' if k%2 else 'iron',0,0,0,10.,1.36,7)
                    X('tool',4,0,0,1.41,2.36,6)
                else:
                    Z('stock2',0,0,0,6.,3.,7)
                    Z(tint,0.,0.,3.,.92,3.14,9)
        poster(c.title+'    /    '+c.code,0.,-99,222.,193.,30.,90,'kelp')
    c.monitor(-7.,-81.,158.,61.,91.,'iron',pole=True,pedestal=90.)
    take=bell(.7,1.62,10.99,11.91)
    move=bell(1.85,3.88,8.41,10.73)
    rise=bell(1.71,2.39,3.26,4.17)+bell(8.17,8.78,10.13,10.82)
    contact=bell(4.36,5.13,7.37,8.04)
    press=bell(5.21,5.52,5.67,6.02)+bell(6.57,6.93,7.13,7.52)
    pot=V(26.-35.*move,-39.-15.*move+6.*rise,94.12+13.15*move+14.61*rise)
    # Wrist and the cylindrical surface share their tangential contact point.
    hold=V(3.81,3.1,10.8)
    grabbing=bell(.62,1.66,4.37,5.21)+bell(7.19,8.13,11.1,12.18)
    holdleft=bell(4.31,5.22,7.6,8.43)
    leaning=take*(.69+.27*move)
    look=mix(pot+V(0.,0.,10),V(-7.,-77.,153.),bell(4.62,5.47,7.01,8.07)+bell(11.4,12.19,12.26,12.76))
    w=Human(['Line','Runner','Quality','Assembly'][kind],(0.,0.,2.45),-90.,lean=5.+leaning*12.,
            low=1.2+1.68*take,twist=6.*take-17.*move,sway=1.84*take-3.3*move,gaze=look)
    anchor=w.hand(1,pot+hold,grabbing,'driver',normal=(1.,.36,.06),aim=(-.21,-1.,-.34))
    # Keep the wrist in front of the torso after pressing, and the elbow
    # back and out. The default pole became collinear on the taller rigs.
    w.hand(-1,V(-26.73,-21.-5.02*press,119.+2.36*(1.-press)),holdleft,
           'buttons',aim=(0.,-1.,-.11),elbow=(-.8,1.,-.3))
    attached=bell(1.6,1.69,4.16,4.28)+bell(8.1,8.16,10.85,10.96)
    actual=mix(pot,anchor-hold,attached)
    with c.part('밀봉 시료',actual,rz(12.6*rise)):
        sample_jar(cap,'01',tint)
    with c.part('계량 확인 버튼',V(-26.73,-26.37-1.72*press,119.)):
        Y('emerald',0,0,0,4.4,2.69,14)
    checker_lamp(c,(-22.,-32.7,98.4),bell(4.87,5.31,8.06,8.27),'안정 표시')
    c.cast(w,['선별','수지','계량','시료'][kind])
    c.view((147.,142.,155.),(-4.,-47.,120.),59.)
    c.view((-109.,65.,176.),(-9.,-48.,144.),53.,c.code+'-front')
    c.view((-56.,-36.,188.),(1.,-44.,115.),64.,c.code+'-pan')
