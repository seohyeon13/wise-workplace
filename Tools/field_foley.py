"""Original machine and handling sounds for the field version.

No sound library, platform synthesizer or network dependency. Rebuild after
baking both districts. Cell tracks follow the same 13 s clock as the hands
and indicators. Motor tracks use real-time shaft speed. Handling tracks use
the physical contact fraction of each individual action, not a UI click.
"""
from pathlib import Path
import json, math, hashlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Content/FieldData'
SR=24000
TAU=math.tau

class Sound:
    def __init__(self,name,duration):
        self.name=name
        self.rng=np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8],'little'))
        self.t=np.arange(round(duration*SR))/SR
        self.wave=self.t*0.
    def noise(self,t,lo,hi):
        z=self.rng.standard_normal(t.size)
        h=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),z)
        return h/max(1.e-8,np.std(h))
    def local(self,t0,duration):
        a=max(0,int(round(t0*SR)))
        b=min(len(self.t),a+int(np.ceil(duration*SR)))
        return self.wave[a:b],self.t[a:b]-a/SR
    def hit(self,at,hz=145.,gain=1.,hard=.75,tail=1.):
        w,t=self.local(at,.047+.61*tail)
        if not len(t):return
        def ring(f,a,d):
            return np.sin(TAU*t*f)*(1-np.exp(-t/.00057))*np.exp(-t/(d*tail))*a
        body=ring(hz,.94,.068)+ring(hz*2.34,.38,.056)+ring(hz*3.18,.26,.053)
        for r,k,d in [(4.3,.27,.086),(6.55,.158,.167),(9.631,.19,.076),(13.79,.07,.102),(21.17,.056,.075)]:
            if hz*r<9100.:body+=hard*ring(hz*r,k,d)
        body+=self.noise(t,90.,1730.)*np.exp(-t/(.024*tail))*.38
        body+=self.noise(t,1060.,8620.)*np.exp(-t/(.011*tail))*.33*hard
        w+=gain*body*(1.-np.exp(-t/.00068))
    def air(self,at,duration,level,lo=340.,hi=5010.,texture=0.):
        w,t=self.local(at,duration)
        if not len(t):return
        k=t/duration
        env=smooth(k*9.)*smooth((1.-k)*4.13)
        if texture:
            env*=.79+.21*np.sin(TAU*k*texture)*np.sin(TAU*k*texture*.11)
            env*=np.clip(1.+.43*self.noise(t,22.,94.),.04,2.)
        w+=level*env*self.noise(t,lo,hi)
    def friction(self,at,duration,gain=1.,hard=0.):
        self.air(at,duration,.106*gain,149.,1511.,9.)
        self.air(at,duration*.87,.082*gain,1777.,7610.,38.)
        for q in (.21,.42,.63,.82):
            self.hit(at+q*duration,self.rng.uniform(176.,341.),gain*.086,hard,.18)
    def motor(self,hz=97.,gain=1.,brush=.48,pulses=13.,speed=1.):
        t=self.t
        freq=hz*speed*(1.+.004*np.sin(t*5.36)+.0027*np.sin(t*11.77))
        phase=TAU*np.cumsum(freq)/SR
        pulse=1.+.106*np.sin(phase*.49)+.09*np.cos(pulses*TAU*t)+.096*np.sin(4.03*t)
        body=.47*np.sin(phase)+.27*np.sin(2.012*phase)+.13*np.sin(3.08*phase)
        air=.092*self.noise(t,113.,786.)+.077*self.noise(t,418.,3180.)
        buzz=.147*np.sin(phase*4.19)+.071*np.cos(phase*8.13)+.05*np.sin(10.26*phase)
        self.wave+=gain*(pulse*(body+brush*buzz)+air*(1.6+brush))
    def move(self,a,b,hz=120.,gain=1.,pitch=1.,ramp=.147,brush=.75):
        w,t=self.local(a,b-a)
        if not len(t):return
        d=b-a
        amp=smooth(t/ramp)*smooth((d-t)/ramp)
        freq=hz*(1.+.24*pitch*amp+.004*np.sin(TAU*5.45*t)+.007*np.sin(13.6*t))
        ph=TAU*np.cumsum(freq)/SR
        drive=.39*np.sin(ph)+.26*np.sin(ph*2.014)+.073*np.sin(ph*4.676)
        drive+=brush*(.13*np.sin(7.07*ph)+.073*np.sin(9.72*ph))
        drive+=.156*self.noise(t,167.,804.)+.09*self.noise(t,825.,3233.)
        w+=gain*amp*(.94+.097*np.sin(ph*.076))*drive
    def key(self,t,f=231.,v=.37):
        self.hit(t,f,v,.58,.29)
        self.hit(t+.084,f*1.34,.52*v,.43,.31)
    def ping(self,at,hz=1422.,gain=.12,d=.065):
        w,t=self.local(at,d)
        if not len(t):return
        w+=gain*smooth(t/.01)*smooth((d-t)/.016)*(np.sin(TAU*hz*t)+.19*np.sin(TAU*2*hz*t))
    def render(self,loop=False,outside=False):
        y=self.wave.copy()
        for delay,gain in [(.0091,.20),(.0147,-.131),(.028,.13),(.039,.084),(.071,-.056)]:
            k=round(delay*SR)
            y[k:]+=self.wave[:-k]*gain*(.31 if outside else 1.)
        if not outside:
            t=np.arange(int(.41*SR))/SR
            ir=self.noise(t,173.,3435.)*np.exp(-t/.128)*smooth((t-.021)/.042)
            y+=.185*fftconvolve(self.wave,ir)[:len(y)]/np.linalg.norm(ir)
        y=sosfilt(butter(2,36.,btype='highpass',fs=SR,output='sos'),y)
        if loop:
            # Fold a separately rendered overlap into the end. The next
            # sample at the wrap is continuous in both value and slope.
            n=round(SR*.21)
            k=np.linspace(0.,math.pi/2,n)
            y[-n:]=y[-n:]*np.cos(k)+y[:n]*np.sin(k)
            y=y[n:]
        else:
            y*=smooth(self.t/.026)*smooth((self.t[-1]-self.t)/.051)
        out=np.tanh(y*.633)*.877
        assert np.all(np.isfinite(out)) and np.max(np.abs(out))<.9 and np.std(out)>.001,self.name
        return np.rint(out*32767.).astype('<i2')
def smooth(t):
    x=np.clip(t,0.,1.)
    return x*x*(3.-2.*x)

def drive(kind):
    f=Sound(kind,5.21)
    hz,g,brush,ripple={
      'spindle':(153.,.42,.82,19.),'timber':(111.,.48,.94,9.1),
      'vent':(77.,.27,.16,15.),'magnet':(59.,.48,.45,8.6),'sifter':(84.,.46,.33,7.2),
      'float':(79.,.28,.34,9.6),'mill':(109.,.47,.57,4.7),'agitator':(65.,.36,.21,3.3),
      'pump':(131.,.35,.48,11.7),'auger':(82.,.46,.61,7.8),'load':(60.,.23,.023,120.),
      'blower':(93.,.41,.61,27.)}[kind]
    f.motor(hz,g,brush,ripple)
    t=f.t
    if kind in ('vent','blower','spindle','timber'):
        l,r=(320.,5612.) if kind=='timber' else (125.,1871.)
        f.wave+=.074*(.8+.12*np.sin(t*8.1))*f.noise(t,l,r)
    if kind in ('timber','mill','auger','magnet','sifter'):
        for i,a in enumerate(np.arange(.032,5.16,1./ripple)):
            v=.31 if kind in ('magnet','sifter') else .184
            f.hit(a+f.rng.uniform(-.024,.024),f.rng.uniform(97.,149.),f.rng.uniform(.28*v,v),.7,.47)
        if kind in ('magnet','mill','auger','sifter'):
            f.wave+=(.026+.013*np.sin(t*7.41))*f.noise(t,2117.,4816.)
        if kind=='magnet':
            for k in range(8):
                a=.066+k*.64
                for d in [0.,.042,.083]:f.hit(a+d,f.rng.uniform(153.,367.),f.rng.uniform(.12,.33),1.16,.53)
    if kind in ('float','agitator','pump'):
        f.wave+=.059*(1.+.21*np.cos(t*7.4))*f.noise(t,179.,1022.)
        for a in np.arange(.031,5.19,.236):
            f.air(a,.208,.034,648.,2597.,5.)
            f.hit(a+.12,f.rng.uniform(228.,408.),.093,.11,.44)
    return f.render(True)

def production(code):
    f=Sound('bay-'+code,13.)
    if code=='AS-07':
        for t in (3.09,6.01):
            f.key(t-.056,186.,.34)
            f.move(t,t+1.28,276.,.62,.81,.149,.96)
            for j in range(3):f.key(t+1.185+j*.039,170.+25*j,.39)
            f.hit(t+1.31,311.,.24,1.38,.54)
        f.move(.21,1.79,83.,.38)
        f.hit(1.78,95.,.57,.68)
    elif code in ('QC-14','WD-20','QC-18'):
        for t in [2.47,3.54,5.53,6.29]:f.key(t,316.,.32)
        f.friction(7.11,.44,.39)
        for a in (8.5,9.73):
            f.friction(a,.144,.76);f.friction(a+.179,.26,.74)
        f.hit(11.66,239.,.27,.2,.31)
    elif code in ('IN-18','PV-16','IN-06','BJ-03','WS-21'):
        for t in (2.81,6.33):
            f.key(t-.11,179.,.129)
            f.ping(t,1496.,.233,.099)
        for t in (8.67,9.72):f.key(t,261.,.29)
    elif code in ('QS-02','FL-12','RC-10','PB-19'):
        f.friction(1.18,.68,.69)
        f.hit(3.26,143.,.36,.47,.56)
        f.ping(4.19,1282.,.128)
        f.key(7.17,250.,.38)
        f.hit(10.84,183.,.27,.43,.52)
    elif code=='LB-03':
        f.move(.18,2.34,87.,.18)
        f.move(1.97,2.99,180.,.342)
        f.friction(2.19,.64,.64)
        f.air(2.96,.429,.155)
        f.hit(3.31,96.,.52,.37,.618)
        f.air(3.63,.37,.11)
        f.move(3.81,6.2,83.,.18)
        f.ping(7.79,1460.,.224,.086)
        f.key(9.57)
    elif code=='PK-22':
        for j in range(8):
            a=j*13./8
            f.air(a+.041,.252,.12,560.,3913.)
            f.hit(a+.295,116.,.46,.61,.56)
            f.air(a+.344,.561,.061,188.,1646.,12.)
            f.key(a+.85,147.,.32)
            f.air(a+.881,.228,.084)
            f.move(a+1.09,a+1.62,119.,.34,1.31,.113)
        for t in (2.09,8.44,10.44):f.key(t,214.,.258)
    elif code=='PI-13':
        f.move(2.14,4.42,86.,.39,.7)
        f.move(5.21,6.86,282.,.168)
        f.move(9.22,11.99,88.,.36)
        for t in [2.32,5.78,9.15]:f.key(t)
    elif code=='TH-09':
        for t in [1.62,3.27,5.12,7.67]:f.key(t,274.,.162)
        f.ping(8.08,1359.,.077)
        for t in [10.14,11.16]:f.key(t,187.,.26)
    elif code=='MK-31':
        f.motor(71.,.168,.47,9.1)
        for t in np.arange(.154,12.88,1.115):
            f.hit(t,101.,.42,.87,.78);f.hit(t+.123,188.,.159,.97,.61)
        for t in (2.07,3.68,6.09,9.76,10.21):f.air(t,.23,.055)
    elif code=='UT-04':
        f.move(1.6,2.36,98.,.26)
        f.move(2.38,9.46,72.,.416,.31,.84,.53)
        f.move(9.37,10.54,105.,.21)
        f.key(9.46)
    elif code=='FL-72':
        f.move(2.37,4.64,86.,.372)
        f.move(5.71,7.05,139.,.273)
        f.hit(7.05,113.,.397,.87,.71)
        f.move(9.41,11.3,134.,.248)
    elif code=='SP-12':
        f.move(2.,10.92,108.,.47,1.,1.32)
        f.air(4.38,4.99,.094,1176.,6523.,31.)
        f.hit(9.64,147.,.395,.57,.45)
    elif code=='BJ-19':
        for a,b in [(2.85,5.2),(6.56,8.61),(10.39,12.86)]:
            f.move(a,b,163.,.178,.83,.28)
            f.ping(a-.37,1695.,.083)
    elif code in ('ST-41','BA-56','BK-03','DL-11','DK-15','DK-16','PS-06','HY-24'):
        offset=(sum(map(ord,code))%7)*.079
        for t in (2.41+offset,7.96-offset,10.45+offset):f.key(t,323.,.089)
        f.ping(10.53+offset,1407.,.078)
    else:
        assert code in ('AC-23','SC-04','VI-11','RM-15','KQ-22','PC-05','PL-08','AH-02'),code
        if code in ('AC-23','PC-05','AH-02','RM-15','VI-11'):
            f.motor(75. if code!='RM-15' else 113.,.184,.68,7.6)
            f.wave+=.076*f.noise(f.t,113.,2245.)
        if code=='VI-11':
            f.move(2.24,9.71,88.,.28,1.21,.43)
            f.key(2.14,152.,.43)
        if code=='RM-15':
            for t in np.arange(.13,12.96,.326):
                f.hit(t,116.,.149,.39,.55)
    if code in ('AC-23','SC-04','VI-11','RM-15','KQ-22','PC-05','PL-08','AH-02','MK-31','UT-04','FL-72','SP-12','BJ-19'):
        for t in (2.27,5.65,9.16):f.key(t,172.,.344)
    return f.render(outside=code[0:2] in ['HY','ST','BK','DL','BA','DK'])

def manual(style,item,seconds,contact):
    f=Sound('hand-'+style+'-'+item,seconds)
    a=max(.23,min(seconds-.33,contact*seconds))
    if style=='cradle':
        f.move(.16,2.51,116.,.36,.81,.29)
        for t in (.8,2.51,3.94,5.14):f.hit(t,97.,.48,.69,.67)
        f.friction(3.88,1.23,.82)
        for t in (6.43,6.53):f.key(t,183.,.39)
    elif style=='barricade':
        f.move(.93,4.81,76.,.33,.84,.19)
        for t in np.linspace(1.18,4.81,16):f.key(t,f.rng.uniform(190.,315.),.18)
        f.hit(4.9,105.,.42,.54,.83)
        f.hit(6.05,171.,.6,.77,.52)
        f.friction(6.86,.71,.57)
        f.key(7.69,264.,.31)
    elif style=='guard' and seconds>=7.:
        offset=3.2 if seconds>9. else 0.
        if offset:
            f.hit(.69,179.,.24,.69,.71)
            f.friction(.81,.93,.79)
            f.hit(2.54,137.,.59,.67,.64)
        f.move(offset+.93,offset+2.91,116.,.31,.9,.35)
        f.hit(offset+2.93,88.,.71,.71,.4)
        f.friction(offset+3.42,.84,.89)
        f.hit(offset+4.37,168.,.48,.79,.41)
        for dt in (-.77,-.12,.04):f.key(a+dt,213.,.31)
    elif style=='deck' and seconds>=8.:
        f.friction(.71,1.04,.75)
        f.hit(1.68,163.,.44,.78,.54)
        f.key(2.38,231.,.31)
        f.move(2.2,5.33,93.,.27,.91,.21)
        f.hit(5.24,119.,.47,.48,.58)
        f.move(5.25,6.33,128.,.21,.84,.26)
        f.hit(6.38,158.,.35,.51,.79)
        f.key(a-.06,209.,.28)
        f.hit(a,193.,.42,.72,.61)
    elif style=='pickup' and item in ('cloth','fence'):
        f.key(.8,211.,.27);f.move(1.,2.16,64.,.31)
    elif style=='pickup':
        f.friction(.65,.5,.54)
        if item in ('rag','tag','cloth','marker','danger','fall','tape','seal','roof','dust'):
            f.friction(1.03,.533,.78)
        elif item in ('lock','pin','gauge','sling','test'):
            f.hit(.95,284.,.344,1.24,.411)
            f.key(1.17,335.,.23)
        else:f.hit(.98,137.,.34,.68,.51)
    elif style in ('press','isolate','lever'):
        hard=style!='press'
        f.hit(a-.017,119. if hard else 183.,.8 if hard else .47,.77,.42)
        f.key(a+.058,181.,.38)
    elif style in ('lock','pin','harness'):
        if item=='inlet':
            for s in (.87,2.89):
                f.hit(s-.123,147.,.28,.45,.77)
                f.move(s,s+.85,107.,.23,.81,.18)
                f.friction(s+.23,.44,.86)
                f.hit(s+.86,166.,.42,.52,.54)
        f.hit(a-.283,273.,.347,1.28,.67)
        f.hit(a-.112,325.,.211,1.32,.49)
        f.hit(a,174.,.62,1.04,.48)
        f.key(a+.072,253.,.41)
    elif style=='tag':
        f.friction(a-.687,.53,1.31)
        f.friction(a-.24,.39,.86)
        f.hit(a+.012,183.,.241,.32,.29)
        f.friction(a+.19,.447,.81)
    elif style=='signal':
        f.key(1.43)
        f.move(1.57,5.31,69.,.61,.648,.61)
        for t in (1.61,2.43,3.2,3.97,4.74):f.key(t,126.,.19)
        f.hit(5.31,62.,.962,.68,1.04)
        f.hit(5.367,148.,.346,.457,.65)
    elif style=='curtain':
        f.move(.16,1.47,63.,.21,.86,.14)
        f.hit(1.52,163.,.51,.59,.61)
        f.key(1.76,239.,.44)
        f.friction(2.1,3.18,1.14)
        for i in range(10):
            t=2.29+.294*i
            f.key(t,f.rng.uniform(221.,293.),.25)
        for t in np.linspace(2.41,5.03,6):f.hit(t,89.,.22,.29,.39)
        f.hit(5.29,128.,.61,.53,.8)
        f.key(5.49,197.,.37)
    elif style=='place':
        f.friction(.69,.49,.32)
        f.hit(.96,102.,.27,.36,.32)
    elif style=='barrier' and seconds>=6.:
        f.move(.09,1.22,75.,.18,.91,.31)
        f.hit(1.29,172.,.47,.71,.6)
        f.key(2.52,214.,.49)
        f.move(2.79,a-.88,84.,.29,.87,.18)
        for j,t in enumerate(np.linspace(2.79,a-.88,12 if seconds<10. else 24)):
            f.key(t,f.rng.uniform(152.,296.),.16 if j%6 else .34)
            if j%3==0:f.hit(t+.045,79.,.239,.52,.34)
        f.hit(a-.11,115.,.74,.62,.84)
        f.key(a+.02,215.,.46)
    elif style=='log':
        f.key(.775,346.,.244)
        f.friction(1.492,1.066,.619)
        f.friction(2.904,.314,.547)
        f.key(4.189,238.,.267)
    elif style=='line':
        f.friction(.83,.51,.63)
        f.hit(1.57,187.,.317,.738,.428)
        f.key(1.74,282.,.244)
        f.move(1.93,12.39,78.,.194,.75,.26)
        f.friction(2.04,10.18,.431,.58)
        for i,t0 in enumerate(np.linspace(2.08,12.22,24)):
            f.hit(t0,79.+i%2*13.,.127,.512,.33)
        f.hit(12.39,111.,.42,.72,.46)
        f.key(12.45,272.,.36)
    elif style=='store' and seconds>6.:
        f.key(.72,136.,.41)
        f.move(.82,1.89,87.,.19,.67,.28)
        f.key(1.92,144.,.38)
        f.hit(3.94,118.,.57,.77,.48)
        f.move(5.19,6.37,95.,.17,.67,.28)
        f.hit(6.42,126.,.47,.68,.43)
        f.key(6.47,115.,.31)
    elif style=='waste' and seconds>4.:
        f.hit(.81,114.,.34,.71,.4)
        f.friction(1.01,.39,.71)
        f.key(1.46,121.,.18)
        f.friction(2.26,.64,.87)
        f.hit(2.81,123.,.19,.61,.22)
        f.friction(3.34,.72,.54)
        f.hit(4.13,109.,.51,.95,.47)
        f.key(4.16,186.,.28)
    elif style in ('clean','waste'):
        f.friction(.682,.737,.71)
        f.friction(1.507,.542,.742)
        f.hit(a,177.,.243,.32,.43)
    elif style in ('verify','measure'):
        f.friction(.611,.45,.549)
        f.key(a-.16,191.,.383)
        f.ping(a+.1,1248.,.163,.084)
    elif style in ('barrier','guard','frame','deck','gate','sling','brace'):
        f.hit(.811,153.,.385,.64,.52)
        f.friction(.947,max(.29,a-1.136),.81,.43)
        f.hit(a,88.,.68,.748,.88)
        f.hit(a+.095,163.,.349,.933,.63)
    else:
        f.friction(.76,.704,.64)
        f.hit(a,142.,.39,.587,.512)
        f.key(a+.12,241.,.25)
    return f.render()

MOTORS={
    'S14 · spindle':('spindle',.27,2450),
    'S20 · contact wheel -285.0':('timber',.31,2420),
    'S13 · forced ventilation':('vent',.285,1620),
    'S02 · magnetic drum 0':('magnet',.31,2410),
    'S04 · moving screen box':('sifter',.319,2620),
    'S12 · paddle 0':('float',.293,2060),
    'S15 · roller 0':('mill',.29,2300),
    'F2 · KQ-1 · 교반 흐름':('agitator',.27,1850),
    'S22 · pump rotor':('pump',.24,1760),
    'S08 · dosing rotor':('pump',.32,2110),
    'S19 · auger drive':('auger',.29,2180),
    'S19 · return fan':('vent',.213,1540),
    'S09 · TR-04 외부 부하':('load',.214,1170),
    'S24 · forced ventilation':('blower',.33,1860)
}
def build():
    dest=OUT/'FloorAudio.pcm'
    bank={}
    index=dict(rate=SR,drives=[],cells=[],actions=[])
    seen=set()
    preview={}
    with dest.with_suffix('.pcm.tmp').open('wb') as fp:
        fp.write(b'SFA1')
        def clip(key,call):
            if key not in bank:
                samples=call()
                assert samples.ndim==1 and samples.dtype==np.dtype('<i2')
                bank[key]=dict(offset=fp.tell(),count=len(samples))
                fp.write(samples.tobytes())
                preview[key]=samples
            return bank[key]
        for site in ('Main','Port'):
            data=json.loads((OUT/(site+'.json')).read_text('utf8'))
            for obj in data['meshes']:
                name=obj['key']
                if name not in MOTORS:continue
                seen.add(name)
                assert len(obj['motion'])>=11
                typ,gain,radius=MOTORS[name]
                index['drives'].append(dict(key=name,site=site,gain=gain,range=radius,
                                       **clip('drive-'+typ,lambda:drive(typ))))
            for seq in data['cells']:
                code=seq['code']
                gain,radius=.37,1250
                if code in ('ST-41','BA-56','BK-03','DL-11','DK-15','DK-16','PS-06','HY-24'):gain,radius=.254,461
                if code in ('PK-22','SP-12','FL-72','UT-04','MK-31','RM-15','VI-11','AH-02','AS-07'):gain,radius=.302,1820
                assert seq['period']==13.
                index['cells'].append(dict(key=code,site=site,gain=gain,range=radius,
                      **clip('lane-'+code,lambda:production(code))))
            for j in data['stations']:
                for op in j['objects']:
                    style=op['style'];item=op['item'] if style=='pickup' else ''
                    if op.get('leadIn',0)>0. and style=='lock':item='inlet'
                    duration=round((op['frames']-1)/30.,5)
                    tap=op.get('switchAt',op.get('transfer',.51))
                    if tap>1.:tap=.56
                    key='h-%s-%s-%.4f-%.3f'%(style,item,duration,tap)
                    index['actions'].append(dict(no=j['number'],token=op['token'],gain=.51,
                            **clip(key,lambda:manual(style,item,duration,tap))))
    assert seen==MOTORS.keys(),list(MOTORS.keys()-seen)
    assert len(index['actions'])>=145
    dest.with_suffix('.pcm.tmp').replace(dest)
    index['length']=dest.stat().st_size
    dest.with_suffix('.json').write_text(json.dumps(index,ensure_ascii=False,indent=1)+'\n','utf8')
    stats={k:[round(len(w)/SR,4),round(float(np.max(np.abs(w)))/32767,4),round(float(np.std(w))/32767,5)]for k,w in preview.items()}
    report=ROOT/'Saved/FieldReview'
    report.mkdir(parents=True,exist_ok=True)
    (report/'FoleyStats.json').write_text(json.dumps(stats,indent=1),'utf8')
    print('mono 24k',len(stats),'cues',round(index['length']/1e6,2),'MB',
          [len(index[q])for q in ('drives','cells','actions')])
if __name__=='__main__':build()
