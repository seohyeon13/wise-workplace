"""Reusable handling equipment at real shop scale. These are all static props."""
from flow_machines import *
def caster(x,y,z=0,r=4.8):
    X('rubber',x,y,z+r,4.32,r,13)
    X('steel',x,y,z+r,5.1,r*.62,10)
    X('tool',x,y,z+r,7.55,r*.24,6)
    for s in [-1,1]:B('zinc',x+s*2.75,y+.35,z+r*1.55,.73,r*1.21,1.4*r)
    Z('tool',x,y+1.2,z+r*2.44,.58*r,4.06,9)
def stool(x,y,angle=0):
    with local([x,y,0],angle):
        for i in range(4):
            with local([0,0,0],i*90):
                tube('steel',(17,0,2),(12,0,44),1.18,7)
                Z('wire',17,0,2.01,4,1.71,7)
        arc('steel',(0,0,18),15.55,.91,2,20)
        Z('tool',0,0,43,2,16.3,16)
        Z('rubber',0,0,46,5.7,17.8,20)
        Z('abs',0,0,49,1,16.73,20)
def fan(x,y,yaw):
    # Shop pedestal fan. Blade broadening and pitch are modelled independently of the front cage.
    with local([x,y,0],yaw):
        Z('rubber',0,0,2,3.91,22.3,24)
        tube('gray',(0,0,4),(0,0,6.7),22,24,14)
        Z('steel',0,0,12,14,5)
        Z('frame',0,0,40,61,3.82,14)
        Z('zinc',0,0,79,41,2.54)
        Z('wire',0,0,70,4.6,5.1)
        X('frame',0,0,103,12,7.9)
        X('gray',3,0,112,23,11,18)
        for t in [0,4,8,12]:X('tool',t,0,112,1.6,11.74,18)
        X('steel',-15,0,112,17,5.)
        actuator('rotor')
        for t in range(0,360,120):
            with local([-13,0,112],t,0):
                rows=[]
                for u in np.linspace(0,1,9):
                    w=5+15*sin(u*2.94)**.75
                    row=[]
                    for f in np.linspace(-.5,.5,5):
                        row.append([f*5.8+2*u,4+24*u,5*u*u+f*w])
                    rows.append(row)
                skin('ice',rows,True);skin('ice',np.asarray(rows)[::-1]-[.35,0,0],True)
        actuator()
        for u in [-20,-6]:
            for r in [8,19,28.8]:
                arc('zinc',(u,0,112),r,.315,0,30,4)
        arc('frame',(-13,0,112),30.3,.71,0,36,5)
        for t in range(0,360,12):
            with local([0,0,112],t,0):
                hose('zinc',[(-21,6,0),(-20,27,1),(-17,30,1),(-10,30,1),(-6,27,1),(-6,9,1)],.203,4)
        X('ice',-21,0,112,3.61,7.3,16)
        X('teal',-23.,0,112,1.24,5.66)
        ink('Socket',-23.71,0,112,9.1,3.2)
        cord('wire',[(8,0,102),(22,2,67),(11,7,7),(8,0,4)],.694)
def tote(x,y,z,w=54,d=39,h=25,m='crate',content=False):
    with local([x,y,z]):
        B(m,0,0,1,w-2,d-2,2,.76)
        for s in [-1,1]:
            B(m,0,s*(d/2-1),h/2,w-1.,1.36,h)
            B(m,s*(w/2-1),0,h/2,1.36,d-1.2,h)
            for a in [-1,1]:
                B(m,a*(w*.5-1),s*(d*.5-1),h*.5,3,3,h-.23)
            for b in [h-2.6,h-.57,4.3]:
                B(m,0,s*d/2,b,w+1,1.37,1.14)
                B(m,s*w/2,0,b,1.3,d+1,1.14)
            for t in [-.41,-.28,.28,.41]:
                B(m,s*w/2,t*d,h/2,1.4,1.35,h-.53)
            B('void',s*(w/2+.04),0,h-5.8,.63,d*.32,4.3)
        if content:
            B('tool',0,0,h*.567,w-5,d-5,h*.26)
            for k in range(2):
                for t in range(3):
                    with local([(-.21+.42*k)*w,(-1+t)*d*.266,h*.68],(t-k)*5):
                        bracket(0,0,0)
        if w>35:ink('Lot',-w/2-.79,0,h*.399,d*.453,h*.29)
def dolly(x,y,k=0):
    with local([x,y,0]):
        for s in [-1,1]:
            for t in [-1,1]:caster(s*23,t*37,r=4.11)
        B('frame',0,0,11.58,60,89,2.85,.81)
        B('orange' if k==0 else 'blue',0,0,13.01,61,90,2,.7)
        hose('steel',[(21,41,13),(21,41,81),(19,41,84),(-19,41,84),(-21,41,81),(-21,41,13)],1.62,8)
        X('wire',0,41,84,33,2.02)
        for i in range(2):
            for m in range(1+(i+k)%2):
                tote(0,-21+40*i,14+24*m,55,36,24,('amber','crate','drum')[(i+k)%3],i==0 and m==k%2)
def bench_lamp(y,k):
    x=768
    B('slate',x+31,y,185,6,196,8)
    for t in [-78,78]:
        B('zinc',x+31,y+t,198,4.5,4.5,62)
        B('zinc',x+1,y+t,229,66,4.5,3.5)
        tube('steel',(x+30,y+t,203),(x-10,y+t,228),1.13,6)
    B('frame',x-22,y,226,20,174,5,.86)
    B('light',x-22,y,223,17,168,1.33)
    for s in [-1,1]:
        Y('label',x-22+4.4*s,y,222,156,1.63,9)
    B('ocean',x-23,y,239,4,81,21,1)
    ink('Assembly',x-25.25,y,239,76,18)
    B('frame',x+32,y,5,6,6,10)
    B('tool',x+32,y,119,3,3,220)
    Z('steel',x+32,y,280,117,1.68)
    B('slate',x+32,y,335,14,9,9)
    # Suspended tool balancer, yellow supply hose and compact driver parked on the end hook.
    with local([x-20,y+65,0]):
        Z('tool',0,0,217,12,1.42)
        X('wire',0,0,207,9,7.7,14)
        X('amber',-4,0,207,3,6.52)
        X('steel',-6,0,207,1.45,2.06)
        Z('frame',0,0,172,57,.61,5)
        Z('steel',0,0,142,9,1.18,8)
        Z('teal',0,0,134,13,2.77)
        Z('frame',0,0,125,6,1.96,9)
        Z('nickel',0,0,120,6,.56,6)
        t=np.linspace(0,10*pi,65)
        hose('amber',np.stack([6+3.6*np.sin(t),4+3.6*np.cos(t),199-1.71*t],1),.54,5)
        cord('amber',[(6,7.6,145),(7,7,134),(0,0,138)],.54)
def wc_mat(x,y,w,d):
    B('wire',x,y,.66,w,d,1.32)
    for j in range(2,int(w)-1,3):
        B('frame',x-w*.5+j,y,1.44,1.37,d-3,.31)
    for j in [-1,1]:B('amber',x+j*(w*.5-1.9),y,1.55,2.17,d-2,.23)
def assemble():
    for k,y in enumerate(benches):
        begin('BenchDress'+str(k+1),'조립대 국부 조명과 공구 '+str(k+1),'none','assembly')
        bench_lamp(y,k)
        wc_mat(661,y,91,174)
        B('frame',758,y+10,91.225,54,27,1.45)
        for j in range([3,2,3][k]):
            with local([776-j*18,y+10,91.95],90+(k+j)%3*4):
                bracket(0,0,0)
        # A5 routing sheets in a metal clip on the back of each bench.
        B('frame',806,y-5,138,2,38,48)
        ink('Board',807.25,y-5,138,36,45,'E')
        for t in [-1,1]:B('steel',808,y-4+t*13,161,2,3,3)
        end()
    begin('BenchStool','조립대 이동식 의자','complex','assembly')
    stool(648,58,21)
    end()
    begin("BenchStool2","조립대 의자 2","complex","assembly")
    stool(644,-413,34)
    end()
    begin('AssemblySupply','조립 부자재 선반','complex','assembly')
    for k,y in enumerate([-429,16,456]):
        with local([1054,y,0]):
            for x in [-34,34]:
                for j in [-91,0,91]:
                    B('slate',x,j,95,5,5,190)
                    B('tool',x,j,1.2,13,11,2.4)
                    for z in range(24,187,21):B('void',x-2.52,j,z,.28,1.63,3.23)
            for i,z in enumerate([14,67,119,169]):
                B('zinc',0,0,z,73,184,4)
                B('slate' if k==1 else 'ocean',-37,0,z,4,186,6)
                for j in [-1,1]:
                    if i==3 and (k==0 or j<0):continue
                    if (i+k)%2:
                        tote(0,j*46,z+2,61,70,36,['crate','drum','amber'][i%3])
                    else:
                        for p in [-1,1]:
                            yy=j*46+p*20
                            B('stock2' if j<0 else 'stock',0,yy,z+16,57,37,28,.36)
                            B('tape',0,yy,z+30.27,57,4,.64)
                            ink('Lot',-28.6,yy,z+16,23,11)
            for t in [-1,1]:
                tube('slate',(-33,91*t,20),(34,91*t,157),1.61,5)
    end()
    begin('Metrology','정반과 측정기 · 품질 검사','box','assembly')
    with local([744,858,0]):
        for t in [-1,1]:
            for j in [-1,1]:
                x=37*t;y=76*j
                foot(x,y);B('teal',x,y,46,6,6,83,.62)
        B('teal',0,0,77,86,161,13,1.22)
        B('stone',0,0,89,88,167,12,1.33,20)
        B('steel',0,0,95.14,86,165,.28)
        B('slate',5,22,43,65,77,57,.85)
        for i in range(4):
            z=22+i*13.5
            B('ivory',-29,22,z,3.5,74,12.31,.44)
            B('wire',-31,22,z+1,1.1,33,5.)
            B('nickel',-32,22,z+3,3.7,36,1.5)
        for j in [-1,1]:
            B('slate',40,j*72,135,5,5,99)
        B('ice',41,0,153,2.7,148,61,.66)
        ink('Board',39.4,-41,153,54,46)
        ink('Quality',39.4,28,160,67,23)
        B('ocean',41,0,195,5,113,26,.57)
        ink('QC',38.3,0,195,109,23)
        # Digital height gauge, vernier scale and a circular inspection fixture.
        B('tool',0,-12,98.5,22,29,6.59,.77)
        B('steel',4,-12,128,4.8,8,60,.32)
        for i in range(28):B('wire',1.39,-11.8,103+1.9*i,.33,4.5 if i%5==0 else 2.36,.29)
        B('slate',0,-12,120,16,19,16,1.56)
        ink('Status',-8.07,-12,120,16,11)
        Y('steel',-4,3,117,18,1.12)
        Z('tool',-4,11,114,7,1.31)
        Z('steel',-4,11,99,6,15,22)
        bracket(-4,11,102)
        for i in [-1,1]:bracket(-18+i*12,-44,95.4)
        B('paper',-20,45,96,29,22,1.)
        ink('Board',-20,45,96.71,26,20,'U')
        Z('frame',12,51,114,36,3.1,12)
        B('wire',10,51,136,5.6,48,31,1.66)
        ink('Table',7.08,51,136,44,26)
        cord('wire',[(13,62,124),(13,82,97),(40,69,88),(27,70,66)],.8)
    end()
def tote_line():
    # Small batches are seen at different stages, not every container is full.
    begin('Parts','성형 부품과 고무 매트','none','press')
    for i,n in enumerate([24,26,29,32]):
        x,y,z=actors[key(n)]['xyz']
        if i not in [1]:
            B('tool',x,y,36,51,67,16)
            for j in range(3):
                for k in range(3):
                    with local([x-15+j*15,y-20+k*20,44+(k%2)*5.4],84+((j+2*k+i)%4)*4):
                        bracket(0,0,0)
        if i!=1:wc_mat(-496,presses[i],106,165)
    end()
    begin('TrolleyA','자동 프레스 배출 대차','box','auto')
    dolly(-53,-32,1)
    end()
    begin('TrolleyB','공정 대기 대차','box','auto')
    dolly(-37,770,0)
    end()
    begin('PressFan','작업용 선풍기','box','press')
    fan(-470,297,164)
    end()
    begin('SideFan','조립대 선풍기','box','assembly')
    fan(607,-105,-18)
    end()
    begin('GaugeCart','가공품 측정대','box','auto')
    with local([-32,291,0]):
        for t in [-1,1]:
            for a in [-1,1]:
                caster(27*t,40*a)
                B('steel',27*t,40*a,54,4,4,82)
        B('ocean',0,0,92,63,89,7,1.34)
        B('teal',0,0,97,64,91,4)
        B('frame',0,0,22,61,88,5)
        tote(0,18,24.5,51,39,31,'drum')
        Z('slate',0,16,101,4,18,20)
        Z('zinc',5,23,115,26,1.4)
        Y('tool',3,16,126,21,1.2)
        Z('tool',3,6,119,16,.62)
        dial(2,6,122,7.)
        bracket(-7,10,103)
        B('ivory',0,-16,100,31,22,1)
        ink('Board',0,-16,100.61,30,21,'U')
        ink('Quality',-31.63,0,92,35,6)
    end()
def fittings():assemble();tote_line()
if __name__=='__main__':
    fittings()
    write(cache/'fittings.json',report)

