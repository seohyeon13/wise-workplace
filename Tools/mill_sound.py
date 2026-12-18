"""Offline synthesis for the press bay. Generate mono, non-looping location cues
from individual machine events in the baked clips, without an imported sound library.
"""
from pathlib import Path
import json
import numpy as np
from scipy import signal
from scipy.io import wavfile
root=Path(__file__).resolve().parents[1]
folder=root/'SourceArt/Press'
out=folder/'Audio'
out.mkdir(exist_ok=True)
cfg=json.loads((folder/'Crew/shift.json').read_text('utf8'))
sr=44100
rng=np.random.default_rng(241031)
audio={}
def h(t,attack,release):
    u=np.maximum(0.,t)
    return (1.-np.exp(-u/attack))*np.exp(-u/release)
def passband(t,lo,hi):
    b=signal.butter(2,[lo,hi],btype='bandpass',output='sos',fs=sr)
    p=signal.sosfilt(b,rng.standard_normal(len(t)))
    return p/np.std(p)
def sine(t,f):
    return np.sin(2*np.pi*t*f)
def tone(t,hz):
    return np.sin(np.cumsum(np.broadcast_to(hz,t.shape))*2*np.pi/sr)
def clock(s):
    return np.arange(round(s*sr))/sr
def room(v):
    # Early wall and floor reflections plus short diffuse metal-room decay.
    y=v.copy()
    for delay,g in [(.0069,.218),(.0137,-.135),(.0264,.139),(.0458,.128),(.0556,-.068),(.0761,.072)]:
        k=int(sr*delay)
        y[k:]+=v[:-k]*g
    t=clock(.47)
    ir=passband(t,205.,3600.)*h(t-.024,.018,.103)
    ir*=.231/np.linalg.norm(ir)
    return y+signal.fftconvolve(v,ir)[:len(v)]
def publish(key,v,group,vol,echo=True):
    a=room(v) if echo else v
    a=signal.sosfilt(signal.butter(2,34.,btype='highpass',fs=sr,output='sos'),a)
    a*=np.minimum(1.,np.linspace(0.,len(a)/(.002*sr),len(a)))
    a*=np.minimum(1.,np.linspace(len(a)/(.038*sr),0.,len(a)))
    a=np.tanh(a/np.maximum(np.abs(a).max()*.81,1.e-7))*.826
    name='SW_Floor_'+key+('Cycle' if key=='Drive' and 'Hydro' in cfg['roles'] else '')
    assert len(a)>0 and np.isfinite(a).all() and abs(a).max()<.96
    wavfile.write(str(out/(name+'.wav')),sr,np.rint(a*32767).astype('<i2'))
    audio[key]=dict(asset=name,range=group,gain=vol,sec=round(len(a)/sr,5),
                    peak=round(float(abs(a).max()),5),rms=round(float(np.std(a)),5))
def hit(t,f,rigidity=1.,tail=1.):
    v=.624*h(t,.0009,.079*tail)*sine(t,f)
    for r,g,d in [(1.74,.36,.119),(2.33,.245,.088),(4.71,.173,.126),(6.477,.176,.213),
                  (9.268,.163,.096),(16.907,.093,.162),(23.775,.058,.098)]:
        v+=g*rigidity*h(t,.00053,d*tail)*sine(t,f*r)
    v+=passband(t,95.,1480.)*h(t,.0008,.024*tail)*.421
    v+=passband(t,1010.,8000.)*h(t,.00045,.012*tail)*.42*rigidity
    return v
def ramp(t,a,b):
    x=np.clip((t-a)/(b-a),0.,1.)
    return x*x*(3.-2.*x)
def motion(t,duration,base,rise=.142,fall=.125,whistle=1.):
    mot=ramp(t,0.,rise)*(1.-ramp(t,duration-fall,duration))
    peak=base*(.71+.29*mot)*(.993+.0053*sine(t,4.31)+.0043*sine(t,2.1))
    v=.27*tone(t,peak)+.144*tone(t,2.01*peak)+.108*tone(t,3.98*peak)
    v+=.179*passband(t,117.,577.)+.089*passband(t,735.,2344.)
    v+=whistle*(.053*tone(t,7.91*peak)+.034*tone(t,9.037*peak))
    return v*mot*(.96+.054*tone(t,peak/8.)+.028*sine(t,16.331))
def make():
    t=clock(1.08)
    for i,f in enumerate((59.51,65.33,83.28)):
        v=hit(t,f,.72)+.237*hit(t-.083,f*1.573,1.42,.64)+.162*hit(t-.116,.92*f,.7,.48)
        v+=.113*h(t-.027,.007,.27)*passband(t,101.,687.)
        publish('Press%d'%i,v,'Heavy',.741 if i!=2 else .652)
    t=clock(.712)
    publish('Slide',motion(t,.565,76.,.118,.216,.39)+.26*hit(t,96.,.827,.431),'Line',.174)
    publish('Valve',.31*hit(t,131.,.838,.56)+.18*passband(t,880,5900)*h(t,.027,.147),'Line',.202)
    publish('Catch',hit(t,154.,1.52,.64)+.34*hit(t-.088,194.,1.13,.61)+.234*hit(t-.182,286.,.61,.31),'Task',.264)
    publish('Contact',hit(t,193.,1.34,.554)+.23*hit(t-.039,216.,1.21,.397),'Task',.177)
    publish('Latch',hit(t,171.,.627,.33)+.55*hit(t-.042,223.,.57,.24),'Near',.152)
    publish('Box',.79*hit(t,88.,.23,.47)+.214*h(t-.028,.041,.107)*passband(t,447.,3514.),'Task',.177)
    t=clock(1.612)
    v=motion(t,1.34,95.31,.224,.221,.65)
    v+=passband(t,801.,3734.)*.063*(.713+.287*sine(t,17.73))*h(t,.216,1.153)
    v+=.349*hit(t-1.31,129.,.664,.514)
    publish('Feed',v,'Line',.217)
    t=clock(1.921)
    publish('Lift',motion(t,1.616,118.51,.195,.269)+.083*passband(t,521.,4507.)*h(t,.171,.654),'Line',.162)
    t=clock(1.508)
    publish('Transfer',motion(t,1.183,78.43,.249,.382)+.451*hit(t-1.162,95.,.671,.36),'Task',.178)
    t=clock(1.207)
    motor=motion(t,1.089,273.228,.213,.061,1.51)
    publish('Driver',motor+.611*hit(t-1.068,247.,.892,.298)+.252*hit(t-1.112,173.,.431,.198),'Near',.116)
    t=clock(1.131)
    publish('Band',motion(t,.684,148.,.186,.135,1.39)+.641*hit(t-.68,182.,.824,.731)
         +.321*hit(t-.773,147.,.568,.61),'Task',.181)
    t=clock(3.84)
    m=motion(t,3.511,65.12,.313,.36,.473)
    for j in range(12):m+=.144*hit(t-.235-.266*j,112.+9.*np.sin(j),.417,.257)
    publish('Roll',m,'Task',.126)
    t=clock(.484)
    for j in range(4):
        f=73.+j*7.844
        v=hit(t,f,.183,.383)+.364*hit(t-.064,.83*f,.131,.362)
        v+=.12*passband(t,931,5067)*h(t-.053,.021,.086)
        publish('Boot%d'%j,v,'Near',.099)
    # A phase-locked machine bed with a short crossfade at each repetition.
    t=clock(6.167)
    for key,b in [('Fan',48.77),('Drive',59.98)]:
        cycle=key=='Drive' and 'Hydro' in cfg['roles']
        if cycle:t=clock(3.413)
        v=motion(t,3.409 if cycle else 6.16,b,.161,.159,.243)*.53+passband(t,78.,1337.)*.157
        v+=(.049+.018*sine(t,5.611))*passband(t,347.,4340.)
        v*=np.sqrt(ramp(t,0,.16)*(1.-ramp(t,3.061,3.409) if cycle else 1.-ramp(t,6.,6.16)))
        publish(key,v,'Bed',.083 if key=='Fan' else .069,False)
def describe():
    events={}
    for key,item in cfg['roles'].items():
        data=np.load(root/'Saved/FlowData'/(item['mesh']+'.npz'))
        bones=data['bones'].tolist()
        xyz=data['xyz']
        def event(name,at,link,gain=1.,speed=1.):
            assert link in bones,(key,link)
            assert 0.<at<cfg['period_s']
            events.setdefault(key,[]).append(dict(sound=name,t=round(float(at),5),bone=link,
               pitch=round(float(speed*rng.uniform(.972,1.029)),5) if audio[name]['range']!='Bed' else 1.,
               gain=round(float(audio[name]['gain']*gain),5)))
        def crossings(bone,axis,level):
            a=xyz[:,bones.index(bone),axis]
            return (np.flatnonzero((a[:-1]>level)&(a[1:]<=level))+1.)/cfg['fps']
        if key=='Feed':
            for j,t in enumerate(crossings('slide05',2,168.08)):
                event('Press%d'%(j%2),t,'slide05')
                event('Slide',t-.532,'slide05')
                event('Valve',t+.333,'slide05',.611)
                event('Feed',j*4.+.19,'feedUpper')
            for j in range(6):
                bone='bp%02d'%j
                y=xyz[:,bones.index(bone),1]
                for f in np.flatnonzero((y[:-1]<-69.)&(y[1:]>=-69.)):
                    event('Catch',(f+1)/cfg['fps'],'slope5',.81)
            if 'Hydro' in cfg['roles']:
                # Motor runs across the feed and punch only. Do not trigger
                # the next cycle when parked near the wraparound boundary.
                for j in range(30):event('Drive',.171+4*j,'mandrel')
            else:
                for j in range(20):event('Drive',.037+6*j,'mandrel')
        elif key==('Hydro' if 'Hydro' in cfg['roles'] else 'Drive'):
            for j,t in enumerate(crossings('slide06',2,170.821)):
                event('Lift',8*j+2.091,'slide06')
                event('Press2',t,'slide06',.864,.93)
                event('Lift',8*j+4.086,'slide06',.786,.86)
                event('Valve',8*j+5.759,'slide06')
        if key=='Drive':
            for j in range(6):
                t=j*20.
                event('Roll',t+1.258,'bandRoll12')
                event('Band',t+5.866,'strapHead')
                event('Band',t+8.883,'strapHead')
                event('Transfer',t+10.327,'bandRoll12',.646,.779)
            for q in ['PressFanRotor','SideFanRotor']:
                for j in range(20):event('Fan',.063+6.*j,q)
        elif key=='Trace':
            for suffix in ['','01','04']:
                for t in crossings('shoe'+suffix,2,97.729):
                    event('Press2',t,'shoe'+suffix)
                    event('Transfer',t-1.682,'nest'+suffix)
                    event('Transfer',t+.789,'nest'+suffix,.817)
                    event('Latch',t-1.884,'capR'+suffix)
                    event('Valve',t+.267,'shoe'+suffix,.774)
            for h in cfg['handoffs']:
                event('Contact',h['end']-.015,'formed' if h['half_cm']==8. else 'blank')
            ix=bones.index('driverBit')
            m=data['mat'][:,ix]
            q=np.unwrap(np.arctan2(m[:,1,0],m[:,0,0]))
            spin=np.gradient(q)>.042
            for z in np.flatnonzero(spin[1:]&~spin[:-1]):event('Driver',z/cfg['fps'],'driver')
            event('Latch',55.459,'caliper')
            event('Box',106.334,'box');event('Box',108.761,'box')
            event('Roll',109.732,'box',.76)
        elif key not in ('Service','Signed','Hydro','Feed'):
            for b in ['bootL','bootR']:
                f=xyz[:,bones.index(b)]
                # Identify local valleys directly after a lifted, moving foot.
                j=bones.index('shade'+b[-1])
                dz=f[:,2]-xyz[:,j,2]
                base=np.percentile(dz,20.)
                prev=-28
                for i in np.flatnonzero((dz[:-1]>base+.226)&(dz[1:]<=base+.226)):
                    if i<2 or i-prev<7 or np.ptp(dz[max(0,i-10):i+1])<1.1:continue
                    gain=np.clip(np.linalg.norm(f[i,:2]-f[max(i-12,0),:2])/30.,.54,1.12)
                    event('Boot%d'%rng.integers(4),i/cfg['fps'],b,gain)
                    prev=i
        if key in events:events[key].sort(key=lambda e:e['t'])
    if 'collector' in cfg:
        from hydro_delivery import sounds
        sounds({'tracks':events})
    return events
if __name__=='__main__':
    make()
    events=describe()
    from collections import Counter
    kinds=Counter(x['sound'] for items in events.values() for x in items)
    print('Triggers',kinds)
    assert kinds['Press0']+kinds['Press1']==30 and kinds['Press2']==18
    assert kinds['Driver']==16 and kinds['Band']==12 and kinds['Catch']==(45 if 'collector' in cfg else 30)
    report=dict(version=cfg['version'],rate=sr,spans=dict(Heavy=[170,2360],Line=[134,1540],
      Bed=[127,874],Task=[97,951],Near=[61,619]),sounds=audio,tracks=events)
    (out/'events.json').write_text(json.dumps(report,indent=1),'utf8')
    print(len(audio),'sounds',sum(kinds.values()),'events')
