"""Additional wall-side facilities, merged per location and clear of traffic."""
from flow_geo import *

def oil_corner():
    begin('OilStore','윤활유 드럼과 받침대','box','dies')
    with local([-1066,845,0],180):
        # Fork recesses in a low-sided spill deck and a removable black grate.
        for y in [-69,0,69]:B('amber',0,y,5.2,86,19,10.4,1.52)
        B('amber',0,0,13.8,86,157,10,1.83,23)
        B('frame',0,0,19,77,148,2.2,.78,25)
        for x in range(-37,39,4):B('rubber',x,0,20.5,1.37,147,1.59)
        for y in range(-72,74,4):B('wire',0,y,20.31,75,1.26,1.79)
        for t in [-1,1]:
            B('lemon',0,t*76,19,85,5,5,.7)
            B('amber',t*41,0,19,4,149,5,.7)
        for y,c in [(-35,'drum'),(35,'teal')]:
            Z(c,2,y,65.1,88,29,40)
            for z in [22.5,50,79,108.5]:
                ring(c,[2,y,z],28.7,30.1,2.78,2,40)
                arc(c,(2,y,z),30.06,1.28,2,40,7)
            Z('tool',2,y,109.43,1,28.5,36)
            Z(c,2,y,110.1,.96,27.6,36)
            for x in [-16,20]:
                Z('steel',x,y,111.1,1.56,4.5 if x<0 else 3.32)
                Z('wire',x,y,112.42,1.77,3.8 if x<0 else 2.47,6)
            # Wrap the printed stock card onto the drum rather than floating a flat sign.
            idx=cards.index('Orange')
            angle=np.linspace(-.433,.433,11)
            rim=np.column_stack((2-29.21*np.cos(angle),y+29.21*np.sin(angle),angle*0))
            uv=np.zeros((2,len(rim),2))
            uv[:,:,0]=(idx%4+np.linspace(.02,.98,len(rim)))/4
            uv[:,:,1]=1-(idx//4+np.array([.05,.95])[:,None])/12
            skin('label',[rim+[0,0,72.6],rim+[0,0,56.5]],False,uv)
            B('amber',-27.16,y,90,1,9,5,.26)
        # One fitted rotary hand pump. The parked hose runs back to a bracket.
        Z('steel',-16,35,126,27,2.76,14)
        for z in [115,135]:Z('tool',-16,35,z,3.39,4.15,8)
        X('red',-16,35,144,9,10,22)
        X('rust',-21,35,144,3,9,22)
        for a in range(6):
            angle=a*pi/3
            bolt(-22.65,35+7.27*cos(angle),144+7.27*sin(angle),.76)
        X('nickel',-25,35,144,8,2.2,12)
        tube('tool',(-29,35,144),(-29,21,150),1.64,9)
        X('abs',-34.5,21,150,13,2.28,12)
        Z('zinc',-16,35,156,8,2.4)
        hose('tool',[(-16,35,158),(-16,35,161),(-16,34,163),(-16,32,164),(-16,17,164),(-16,15,163),(-16,14,161),(-16,14,158)],2.21,10)
        cord('wire',[(-16,14,158),(-57,-5,81),(-10,-14,52),(13,1,124)],1.38,8,26)
        Y('steel',14,5,125,16,2.12)
        B('tool',13,8,117,4,11,15,1.12)
        # Powder-coated backboard and a stock identification strip.
        for y in [-60,60]:
            B('frame',35,y,100,4.7,4.7,159,.56)
            B('tool',35,y,24,11,13,5,.96)
        B('ice',34,0,173,4,127,25,.76)
        ink('Red',31.83,0,173,120,21)
    end()

def helmet(p,angle,c):
    with local(p,angle,1):
        theta=np.linspace(0,pi*2,23)
        def curve(rx,ry,h,off=0):return np.column_stack((off+rx*np.cos(theta),ry*np.sin(theta),theta*0+h))
        # Rolled rim, short peak and a raised longitudinal crown.
        skin(c,[curve(14.8,11.7,.6),curve(14.55,11.81,4),curve(13.5,11,8.2),curve(11,9.24,11.9),curve(7.54,6.7,14.22),curve(3.4,3.8,15.1),curve(.13,.11,15.4)],True)
        skin(c,[curve(16.23,12.3,-.5,-1.7),curve(16.23,12.3,.53,-1.7),curve(14.8,11.7,.64)],True)
        skin('slate',[curve(14.01,11.1,.64),curve(16.23,12.3,-.6,-1.7)],True)
        for y in [-3.,3.]:
            hose(c,[(-12.1,y,8.6),(-9.7,y,12.5),(-4.3,y,14.95),(4.5,y,15.06),(10,y,12.3),(12.43,y,8.17)],.72,7)
        for t in [-1,1]:
            B('frame',1.72,t*11.64,3.26,5.2,1.68,2.8,.38)
            for i in range(3):
                B('void',-3.8+3*i,t*10.9,7.03,2.16,.71,.9)
        ink('Tag',-14.87,0,4.41,6.2,2.86)
        cord('wire',[(-10,-10,2),(-13,-11,-20),(-12,11,-22),(-10,10,2)],.61,5)

def ppe_rack():
    begin('Hardhats','출입구 보호구 보관대','box','assembly')
    with local([1075,1492,0]):
        for y in [-70,70]:
            B('gray',0,y,11,60,4,5,.69)
            for x in [-23,23]:
                Z('tool',x,y,8,4,2.3)
                Y('rubber',x,y,4.1,4.8,4.1,11)
                Y('zinc',x,y,4.1,5.3,2.31,9)
            B('ice',22,y,102,5,5,180,.72,26)
            tube('gray',(-19,y,14),(21,y,60),2.05,7)
            for z in [54,121,179]:bolt(19.4,y,z,1.22)
        B('slate',23,0,119,2.8,137,143,1.29,23)
        B('ice',20.7,0,120,2.4,134,141,.64,22)
        B('slate',18.32,0,180,2.9,134,23,.63)
        ink('Kit',16.72,0,180,129,22)
        B('gray',0,0,19,54,133,3,.68)
        B('frame',0,0,22,48,130,4,.7)
        for t in [-1,1]:
            B('teal',0,t*31,34,44,58,25,2.1)
            B('crate',0,t*31,44,47,61,5,1)
            B('teal',0,t*31,46.84,39,54,1.22)
            B('void',-22.26,t*31,39,.52,22,4)
            ink('Hold',-22.34,t*31,32,23,8.1)
        for i,z in enumerate([68,109,148]):
            B('frame',18,0,z,3.7,132,7.8,.67)
            for j,y in enumerate([-48,-16,16,48]):
                X('tool',9,y,z,21,1.4,10)
                tube('zinc',(-1,y,z),(-3,y,z+7),1.22,8)
                B('lemon',16,y,z-9,.92,13,3.04)
                if (i,j) not in [(1,0),(2,2),(0,1),(1,1)]:
                    helmet((.1,y,z+1.4),-67+4*((i+j)%3),['label','lemon','ice','label','label','amber'][(i*3+j)%6])
    end()
def generate():
    oil_corner()
    ppe_rack()
    write(cache/'aux.json',report)
if __name__=='__main__':generate()
