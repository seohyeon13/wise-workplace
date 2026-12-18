"""Spatial sound for FL-01. Motor pitch and tyre bands follow actual wheel speed."""
import numpy as np,json,sys
import mill_sound as S
import dock_motion as M
from mill_sound import h,passband,sine,tone,clock,hit,ramp,sr
from pathlib import Path
def make(rev):
    v=M.route()
    events=[]
    audio={}
    def render(label,data,at,joint,gain,band='Haul',pitch=1.):
        code='Dock'+label+rev
        if label not in audio:
            S.publish(code,data,band,gain)
            audio[label]=dict(S.audio[code])
        for t in (at if isinstance(at,list) else [at]):
            for j in (0,60):
                events.append(dict(sound=label,bone=joint,t=round(j+t,5),gain=gain,pitch=pitch))
    for i,(start,end) in enumerate([(.42,6.47),(10.72,18.1),(18.90,32.35),(36.57,43.29),(44.23,58.64)]):
        t=clock(end-start)
        speed=np.abs(np.interp(t+start,M.ts,v.speed))*.01
        a=np.interp(t+start,M.ts,np.gradient(np.abs(v.speed))*M.FPS)*.01
        strain=np.maximum(0.,a)
        steer=np.abs(np.interp(t+start,M.ts,v.curvature))*140.
        drive=ramp(speed,.02,.23)
        revs=82.+speed*64.+strain*12.
        tyre=.145*passband(t,72.,414.)+.043*passband(t,550.,1133.)
        road=(.53+.47*speed)*(1.+.075*tone(t,10.+9.*speed))
        motor=.261*tone(t,revs)+.073*tone(t,1.997*revs)+.105*tone(t,4.02*revs)
        motor*=.81+.34*strain+.06*tone(t,5.+3.*speed)
        soft=.037*steer*tone(t,672.+124.*speed+4.*sine(t,4.6))
        regen=.063*np.maximum(0.,-a)*tone(t,5.1*revs)
        samples=drive*(tyre*road+motor+soft+regen)
        render('Drive%d'%i,samples,start,'truck',.283)
    t=clock(.644)
    envelope=ramp(t,.001,.025)*(1.-ramp(t,.312,.351))
    beep=envelope*(sine(t,1005.)+.14*sine(t,2010.)+.034*sine(t,3015.))
    warn=[a+i*.936 for a,b in ((10.392,17.87),(36.331,43.02)) for i in range(10) if a+.936*i+.352<b]
    render('Reverse',beep,warn,'reverse',.084)
    for label,start,end,freq in [('Lift',6.72,9.81,212.),('Unload',32.25,35.92,162.)]:
        t=clock(end-start+.38)
        pump=ramp(t,0.,.12)*(1.-ramp(t,end-start-.14,end-start+.08))
        rate=np.interp(t+start,M.ts,np.abs(np.gradient(v.fork))*M.FPS)
        pitch=freq+rate*4.2+2.3*sine(t,7.63)
        a=.25*tone(t,pitch)+.11*tone(t,2.033*pitch)+.14*passband(t,243.,1105.)
        a+=.036*passband(t,1327.,3300.)+.066*tone(t,pitch*3.99)
        render(label,a*pump*(.41+.019*rate),start,'slide',.21)
    t=clock(.526)
    render('Seat',hit(t,107.,.44,.57)+.63*hit(t-.045,174.,.41,.72),[7.38,34.96],'slide',.39)
    render('Latch',hit(t,196.,.81,.58)+.23*hit(t-.077,422.,.74,.69),[6.53,10.32,18.84,32.12,36.34,44.25],'lever',.135)
    for i,(letter,t0,t1) in enumerate([('A',50.76,57.12),('B',38.32,46.77)]):
        t=clock(t1-t0+.39)
        phase=M.belts()[i][4]
        one=np.interp(t+t0,M.ts,phase)
        speed=np.interp(t+t0,M.ts,np.gradient(phase)*M.FPS*M.belts()[i][3])
        drive=(np.clip(speed,0.,120.)*.011)**.69
        motor=(.19*tone(t,77.+speed*.86)+.153*passband(t,115.,681.)+.063*passband(t,1121.,2441.))*drive
        for j in range(1,35):
            k=np.flatnonzero(one>j*(13.7/M.belts()[i][3]))
            if not len(k):break
            x=t[k[0]]
            motor+=h(t-x,.0016,.028)*.18*tone(t,138.+11.*(j%4))
        for start,finish in [(0.,1.22),(t1-t0-1.2,t1-t0)]:
            slide=ramp(t,start,start+.172)*(1.-ramp(t,finish-.16,finish))
            motor+=slide*(.168*tone(t,157.+slide*75.)+.096*passband(t,479.,1590.))
            motor+=.17*hit(t-finish,273.,.71,.71)
        render('Transfer'+letter,motor,t0,'gate'+letter,.248,'Gate')
    spec=dict(version=rev,spans={'Haul':[183.,1180.],'Gate':[125.,769.]},
              sounds=audio,tracks={'Dock':sorted(events,key=lambda e:e['t'])})
    assert all(0.<e['t']<120. for e in events)
    (S.out/('Dock'+rev+'.json')).write_text(json.dumps(spec,indent=1),'utf8')
    db=S.folder/'Crew/dock.json'
    data=json.loads(db.read_text('utf8'))
    data['sound']=rev
    db.write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n','utf8')
    print('Sound',len(audio),'samples',len(events),'triggers',sum(x['sec'] for x in audio.values()))
    return spec
if __name__=='__main__':make(sys.argv[1] if len(sys.argv)>1 else 'F01')
