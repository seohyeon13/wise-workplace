"""Portable marine job sheets. One transform drives the device, screen and tap."""
from work_bench import *
import work_core as work

# The two marks lie on the individual parts, plates and register boards in
# field_shops/field_dock. Reduce to an eye vector before lifting the tablet,
# so a more distant object does not cause a sudden nod on the last frame.
MARKS={
    'ST-41':((-5230,-3476,109),(-5483,-3477,138)),
    'BA-56':((8061,-4389,207),(8532,-3936,49)),
    'BK-03':((13793,1461,160),(16578,2336,11)),
    'DL-11':((14462,-5053,161),(16390,-5318,162)),
    'DK-15':((-10847,7293,518),(-10945,6724,757)),
    'DK-16':((-9852,-3134,191),(-11275,-2477,-298)),
    'PS-06':((16952,8354,77),(16952,8094,187)),
    'HY-24':((-1633,-8079,268),(-841,-7661,203)),
}
def sight(c,f):
    def local_target(p):
        v=rot(-c.angle)@(np.array(p)-c.base)
        v[2]-=162.
        return v*78./np.linalg.norm(v)
    a,b=map(local_target,MARKS[c.code])
    return V(0.,0.,162.)+mix(frames(a),frames(b),f)
def record(c,tag,zone,field,items,role='Runner'):
    # The observer alternately studies a physical target and his field notes.
    phase=(sum(map(ord,c.code))%7)*.079
    t1=2.41+phase
    t2=7.96-phase
    t3=10.45+phase
    c.set([(0.,zone,'01','번'),(t1,field,items[0][0],items[0][1]),(4.32,'현물 대조','02','번'),
           (t2,field,items[1][0],items[1][1]),(t3,'기록 전송','완료','')])
    read=bell(.49,1.82,3.22,4.28)+bell(5.87,7.22,11.49,12.56)
    second=ease(4.16,5.47)*(1.-ease(11.79,12.89))
    taps=sum(bell(t-.23,t-.03,t+.13,t+.335) for t in [t1,t2,t3])
    next_key=ease(t2+.58,t3-.61)
    tilt=51.-11.*read+3.*sin(1.14*T)
    turn=-8.*(1.-read)+3.21*read+4.*second
    path=V(-19.+3.34*read+2.36*second,-28.8-9.62*read,94.+20.63*read+1.08*sin(1.79*T))
    r=rz(turn)@rx(tilt)
    eye=sight(c,second)
    w=Human(role,(0.,0.,.81),-90.,lean=2.61+6.78*read,low=.56+1.1*read,
            twist=(-13.+25.*second)*(1.-read)-3.*read,sway=sin(T*1.36+phase)*1.61+next_key*.31,
            gaze=mix(eye,path+V(15.,0.,3.),read))
    grip=w.hand(-1,path,1.,'driver',normal=(-1.,0.,0.),aim=(0.,-1.,-.06))
    panel=grip+apply(r,[15.81,0.,0.])
    touch=panel+apply(r,V(4.26+3.11*next_key,8.75-6.96*taps,2.1-6.2*next_key))
    check=0.*T
    if c.code in ('BA-56','DK-15','PS-06','BK-03'):
        check=bell(4.27,4.89,5.49,6.11)
    # The free finger traces the selected part before the next entry.
    direction=unit(eye-V(0,0,162.))
    trace=V(16.,-2.,136.)+direction*56.
    w.hand(1,mix(touch,trace,check),np.maximum(read,check),'screen',
           aim=mix(V(0.,-1.,-.76),direction,check),arc=6.)
    with c.block('점검 위치',2540):
        c.mark_body(z=.61)
        # A flush ground disc is a survey mark, small enough for a boot.
        Z('rail',37.,-6.,.43,.61,5.13,17)
        Z('nickel',37.,-6.,.84,.23,3.63,15)
        for k in [0.,90.]:
            with local((37.,-6.,.968),k):B('dark',0.,0.,0.,.45,6.1,.13)
    with c.part('현장 패드',panel,r):
        B('rubber',0.,0.,0.,28.72,2.69,18.76,.91)
        B('foundry',0.,-1.1,0.,24.67,1.04,16.44,.4)
        B('shadow',0.,1.34,0.,25.,.52,15.,.24)
        B('rubber',-15.81,0.,0.,3.84,3.2,12.,.85)
        for v in (-1.,1.):
            B('wire',-14.89,0.,v*6.41,6.51,3.39,2.41,.71)
            for u in (-1.,1.):B('stripe',13.43*u,0.,7.33*v,2.82,3.64,4.61,1.)
        Y('greenGlow',13.1,1.69,1.,.44,.52,11)
        Y('marineGlass',9.6,-1.61,5.19,.46,1.24,11)
        poster(c.code,0,-1.76,0.,11.2,4.25,-90,'ice',t=0)
    for i,(a,label,value,unit0) in enumerate(c.states):
        b=c.states[i+1][0] if i+1<len(c.states) else 13.1
        with c.part('현장 작업표 '+str(i),panel,r,start=a,stop=b,casts=False):
            with local((0.,1.69,0.),90.):
                work.screens.patch(work.screens.tile(c.title,label,2*i,c.code,value,unit0),24.17,14.09)
    c.cast(w,tag)
    # Include the physical load, wall or gangway in each field of view.
    views={
       'ST-41':((134,292,231),(0,-290,117),73),
       'BA-56':((141,278,212),(11,-310,159),73),
       'BK-03':((110,139,222),(-5,-237,151),80),
       'DL-11':((121,234,212),(0,-248,133),74),
       'DK-15':((-725,810,438),(-38,-983,275),77),
       'DK-16':((-629,534,494),(41,-544,129),72),
       'PS-06':((112,223,234),(-16,-240,132),76),
       'HY-24':((166,297,320),(-66,-537,168),82)}
    c.view(*views[c.code])
    c.view((3.,-18.,143.),(0.,-35.,105.),76.,c.code+'-pad',track='현장 패드',weight=.84)
    c.view((36.,-8.,154.),(3.,-32.,108.),52.,c.code+'-tap')
    c.view((125.,-210.,178.),(0.,-16.,123.),55.,c.code+'-front')

def checks():
    with cell(0,'ST-41','강재 묶음별 판재 번호와 장수 대조','강재 입고',(-4954.,-3107.,0.),-35.) as c:
        record(c,'강재','소재표 조회','묶음 확인',[('P 12','번'),('08','장')])
    with cell(0,'BA-56','반출 대기 블록 번호와 지지대 대조','블록 반출',(7732.,-4029.,0.),54.) as c:
        record(c,'반출','반출 번호','검수 항목',[('B 056',''),('02','점')],'Quality')
    with cell(0,'BK-03','선행 의장 블록 위치와 구획 확인','구획 확인',(13545.,2155.,0.),46.) as c:
        record(c,'의장','구획 조회','표기 대조',[('B 03',''),('B 04','')],'Line')
    with cell(0,'DL-11','선행 의장 출고 차량과 자재 인수표 대조','배차 확인',(14192.,-4824.,0.),49.) as c:
        record(c,'배차','차량 대기','출고 순서',[('TR 11',''),('02','대')])
    with cell(0,'DK-15','건조 도크 내 조립 구획과 공정표 대조','도크 진도',(-9165.,7280.,0.),-90.) as c:
        record(c,'공정','도크 진도','구획 확인',[('D 15',''),('02','열')],'Assembly')
    with cell(0,'DK-16','취부 완료된 도크 블록과 탑재 도면 대조','취부 기록',(-9147.,-3139.,0.),-101.) as c:
        record(c,'취부','탑재 확인','도면 대조',[('D 16',''),('04','열')],'Quality')
    with cell(0,'PS-06','배관 이송 담당자가 의장품 대기 위치를 대조','배관 이송',(17154.,8606.,0.),-11.) as c:
        record(c,'이송','적재 위치','이송 대조',[('06','열'),('04','본')])
    with cell(0,'HY-24','의장 안벽에서 승선자 명부와 방문 인원 대조','승선 확인',(-1519.,-7847.,0.),89.) as c:
        record(c,'승선','방문 기록','승선 대조',[('HJ268',''),('02','명')],'Line')
