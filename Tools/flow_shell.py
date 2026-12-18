"""Indoor finishes, protected work islands and process wayfinding."""
from flow_fittings import *
def railing(name,x,start,stop,zone):
    begin(name,'운반 통로 난간 '+name,'box',zone)
    n=math.ceil((stop-start)/180)
    for y in np.linspace(start,stop,n+1):
        B('frame',x,y,1.22,18,18,2.44,.81)
        for i in [-6,6]:
            for t in [-6,6]:bolt(x+i,y+t,2.55,.94,2,1)
        Z('amber',x,y,51,98,4.76,12)
        for z in [20,81]:Z('frame',x,y,z,9.6,4.86,12)
        Z('wire',x,y,101,2.8,5.13,12)
    for z in [51,94]:
        Y('amber',x,(start+stop)/2,z,stop-start,3.2)
        for dy in [10,18]:
            for y in [start+dy,stop-dy]:Y('frame',x,y,z,4.2,3.36)
    B('tool',x,(start+stop)/2,11,2.7,stop-start,16)
    end()
def cross_door(s):
    begin('SideDoor'+('West' if s<0 else 'East'),'측면 출입문','box','cross')
    with local([1166*s,1100,0],0 if s>0 else 180):
        B('slate',0,0,129,15,171,258,1.28,34)
        for t in [-1,1]:
            B('zinc',-8.6,t*80,127,4,10,254,.75)
            B('frame',-11.2,t*75,123,1.73,2.14,246)
            B('ice',-10,t*36.8,124,3,71,242,1,30)
            B('steel',-12.4,t*36.8,20,1.12,68,34)
            B('frame',-12.1,t*38,182,2.1,48,76,.81)
            B('glass',-13.32,t*38,182,.66,43,71)
            for j in range(6):B('slate',-13.73,t*38,153+j*11,.41,43,.48)
            for j in [-13,13]:B('slate',-13.73,t*38+j,182,.41,.62,71)
            B('frame',-14,t*38,105,5,62,11)
            B('steel',-17,t*38,105,4,54,7,.76)
            B('steel',-17,t*49,237,10,23,8)
            for h in [26,134,219]:Z('zinc',-13,t*72,h,14,1.4)
        B('zinc',-10,0,251,5,169,9)
        for t in [-1,1]:
            B('tool',-14.65,t*38,127,1.56,28,9,.33)
            ink('Way',-15.55,t*38,127,27,8.07)
            tube('nickel',(-21,t*54,237),(-23,t*32,250),1.27,8)
            X('zinc',-17,t*32,250,13,1.77)
        B('tool',-12,0,1.26,21,168,2.)
    end()
def overhead():
    begin('FeedBus','자동 라인 배선과 전력 덕트','none','auto')
    # Drops enter the rear of the machine and return to the low bus, below the bridge.
    for y in [-1084,-674,-212,365,835]:
        B('slate',72,y,205,10,10,410)
        B('steel',72,y,3.5,29,28,7,1)
        for x in [-10,10]:
            for j in [-10,10]:bolt(72+x,y+j,7,1.56,2,1)
        B('gray',72,y,408,37,11,5)
        tube('zinc',(72,y,356),(72,y+43,406),2.15,6)
    for x in [57,88]:B('slate',x,-118,417,5.5,1938,19)
    for y in range(-1080,846,31):B('zinc',72,y,412,34,4.7,4)
    for j in range(4):Y('wire',62+j*6,-119,417,1932,2.59,7)
    Y('hose',72,-119,429,1932,2.1)
    # Bring each drop into the motor or the cable gland of the actual installed cabinet.
    # Units in UE cm. The crown drop runs beside the blue vent, clear of its sheet metal.
    for y,ex,ey,ez in [(-1000,41,-1000,54),(-749,8,-774,72),(-597,77,-521,118),
                        (-119,1,-106,83),(522,42,522,68),(687,26,627,165)]:
        for i in range(3):
            x=63+6*i
            mid=[(x+4,y+20,ez+54),(x-2,y+12,ez+27),(ex+12,ey+5*(i-1),ez)]
            if y==-597:mid=[(x+4,y+20,200),(83+3*i,-563,168),(85+3*i,-537,140),(84+3*i,ey+5*(i-1),ez)]
            hose('wire' if i!=1 else 'hose',[(x,y,417),(x,y+12,403),(x+4,y+20,381),(x+4,y+20,242),
                                            *mid,(ex,ey+5*(i-1),ez)],1.66,7)
            Z('zinc',x+4,y+20,236,3,1.92,8)
            X('tool',ex+2.6,ey+5*(i-1),ez,6.2,2.28,6)
    for y in [-674,365]:
        B('tool',52,y,146,36,58,108,1)
        B('ice',32,y,146,6,55,105,1.09)
        B('wire',28,y-21,144,3,2,19)
        ink('Electrical',28.79,y,163,24,20)
        vents(28.88,y,109,40,5)
        B('slate',44,y,202,19,22,9)
        for j in [-5,5]:Z('nickel',44,y+j,307,206,2.11)
    # A suspended compressed air pipe serving each assembly tool balancer.
    Y('steel',800,89,336,1390,3.66,14)
    for y in [-534,-324,0,256,546,730]:
        X('frame',975,y,338,339,2.93)
        tube('tool',(819,y,338),(1143,y,399),2.06,7)
        Y('amber',800,y,336,12,4.3)
    for i,y in enumerate(benches):
        B('ocean',800,y,246,18,15,15)
        cord('hose',[(800,y,245),(797,y-12,257),(745,y,268),(748,y+65,218)],1.22)
    end()
    # Bases are deliberately separate so players cannot pass through a support.
    for i,y in enumerate([-1084,-674,-212,365,835]):
        begin('Pier'+str(i+1),'배선 지주 '+str(i+1),'box','auto')
        B('frame',72,y,51,14,14,86,.8)
        B('amber',72,y,63,14.26,14.26,17)
        if i in [1,3]:B('slate',49,y,120,31,57,43)
        end()
def signbracket(x,y,z,card,side,support_height=340):
    # Set onto a cantilever rather than a free-floating HUD marker.
    B('slate',x,y,z,5,132,36,1)
    ink(card,x-2.61,y,z,128,32,'W')
    ink(card,x+2.61,y,z,128,32,'E')
    for dy in [-48,48]:
        Z('zinc',x,y+dy,(z+18+support_height)*.5,support_height-z-18,1.06,7)
        Z('frame',x,y+dy,z+19,6,1.68,8)
def wayfinding():
    begin('DepartmentSigns','공정 구역 표지와 브래킷','none','structure')
    for y,card in [(-910,'Press'),(111,'ZoneA')]:
        signbracket(-738,y,312,card,'E',369)
        for dy in [-48,48]:X('tool',-811,y+dy,369,156,2.44,7)
    for y,card in [(-216,'ZoneB'),(684,'ZoneC')]:
        signbracket(-8,y,269,card,'W',407)
        for dy in [-48,48]:X('tool',31,y+dy,407,84,2.76,7)
    signbracket(794,346,280,'ZoneD','W',336)
    for dy in [-48,48]:X('steel',797,346+dy,335,15,2.02)
    for x,card in [(-494,'Receive'),(819,'Dispatch')]:
        B('slate',x,-1930,269,196,6,48,1)
        ink(card,x,-1926.8,269,190,43,'N')
        for t in [-1,1]:
            B('tool',x+t*78,-1957,269,6,52,6)
    for i,x in enumerate([-582,-291,0,291,582]):
        B('slate',x,1794,394,97,4,28)
        ink('Stock' if i<2 else 'Pallet',x,1791.78,394,94,24,'S')
        for dx in [-40,40]:B('frame',x+dx,1824,394,3,62,3)
    # West cabinet and the wall board use short brackets to the wall.
    for x in [-915,-761]:
        for z in [110,210]:B('steel',x,1975,z,4,17,5)
    # Small numbered end tags on tool uprights.
    for i,n in enumerate(range(33,39)):
        x,y,_=actors[key(n)]['xyz']
        B('frame',x,y,164,2.1,77,18,.62)
        ink('Dies',x+1.21,y,164,74,16,'E')
        for t in [-1,1]:
            B('steel',x,y+t*34,145,2,2,39)
    end()
def shell():
    for i,(a,b) in enumerate([(-1082,-741),(-668,-312),(-257,-23),(355,811)]):
        railing('RailW'+str(i+1),99,a,b,'auto')
    for i,(a,b) in enumerate([(-1053,-796),(-685,-433),(246,464),(682,901)]):
        railing('RailE'+str(i+1),498,a,b,'assembly')
    cross_door(-1);cross_door(1);overhead();wayfinding()
if __name__=='__main__':
    shell()
    write(cache/'shell.json',report)

