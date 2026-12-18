"""Handset take, diegetic ring and the call between the two production sites."""
from field_mesh import *
from action_pose import Human, ease, bell, bump, V, T, ang, mix, apply, serialize, norm, frames, col, unit, plane, steer
from scipy.signal import resample_poly,sosfilt,butter
from scipy.io import wavfile
RATE=24000
SPEECH=[
   "안녕하세요. 해진조선 안전관리팀입니다.",
   "급하게 현장 점검이 필요한데요. 잠깐 와 주실 수 있을까요?",
   "정문에 차를 보내 놨어요. 도착하시면 바로 안내해 드릴게요."
]
def body():
    # +Y is the outside of the phone. The back and lenses face the observer.
    B('rubber',0,0,0,7.64,1.23,15.84,.46)
    B('darkSteel',0,.12,0,7.46,1.21,15.65,.43)
    B('shadow',0,-.546,0,7.39,.22,15.46,.094)
    B('coolGlass',0,-.682,0,7.045,.045,15.06)
    B('shadow',0,-.744,7.12,1.72,.065,.31,.027)
    B('rubber',2.,.785,5.39,3.17,.32,4.14,.154)
    for x,z in ((2.63,6.26),(1.39,5.24),(2.61,4.22)):
        Y('zinc',x,.991,z,.27,.671,22,r2=.571)
        Y('shadow',x,1.135,z,.09,.498,22)
        Y('coolGlass',x,1.189,z,.052,.328,19)
        Y('slat',x+.125,1.225,z+.13,.04,.09,10)
    Y('ice',1.277,1.02,6.63,.12,.298,12)
    B('nickel',3.856,.03,2.5,.123,.323,2.88,.044)
    B('nickel',-3.856,.03,1.5,.123,.325,1.57,.044)
    B('shadow',0,.03,-7.912,1.31,.51,.158,.071)
    for i in range(4):Z('shadow',1.27+.431*i,.045,-7.946,.067,.127,9)
    B('zinc',0,.766,-4.16,2.64,.071,.088)
    B('zinc',0,.766,-4.44,1.43,.071,.087)

def motion():
    # A short glance at the handset precedes contact. Both the head and
    # the palm carry the same small nod, including the weight shift.
    read=bell(.19,.877,1.13,1.67)+.61*bell(11.20,11.79,12.08,12.69)
    ear=bell(.949,1.73,11.22,11.99)
    lift=bell(.027,.461,12.33,12.934)
    nod=4.73*bump(5.92,.108)+3.68*bump(6.218,.1)+5.43*bump(10.29,.162)
    w=Human('Operator',(0.,0.,0.),0.,lean=2.42+5.1*read+nod*.12,
        tilt=5.4+27.36*read+nod+1.97*np.sin(T*1.73),turn=11.*read-4.02*ear+2.1*np.sin(.78*T),
        twist=4.1*ear+1.2*read,roll=-4.9*ear,sway=1.22*np.sin(T*1.07)-1.58*ear,width=11.1)
    head,att=w.ch['head']
    # The visitor wears over-ear defenders, so the inner face of the phone
    # rests against the shell of the right earcup.
    listening=head+apply(att,[4.24,14.96,2.873])
    target=V(9.4,22.1,86.8)
    check=V(38.9,10.6,128.2)
    mid=bell(.24,.92,11.97,12.72)
    target=mix(mix(target,check,mid),listening,ear)
    target+=V(4.,8.,-.8)*col(bump(1.33,.19)+bump(11.61,.181))
    turn=ang(-67.,-5.,-29.2)
    frame=steer(ang(7.,18.,8.),turn,mid)
    frame=steer(frame,att@ang(6.2,-31.,2.1),ear)
    # The hand contacts the back below the camera cluster, fingers climbing
    # along the edge, thumb on the screen side.
    grasp=target+apply(frame,[1.68,.64,-3.58])
    up=apply(frame,[-.318,.034,.947])
    palm=apply(frame,[.02,1.,-.04])
    arm=plane(-unit(up),palm)
    trace=w.hand(1,grasp,lift,'phone',normal=palm,aim=up,elbow=(.56,.55,-1.16),
                 grasp=(.81,-2.15,-9.57),arc=2.23,hold_frame=(arm,mid*.919+ear*.081))
    w.hand(-1, V(18.,-20.,88.),.17*ear,'flat',arc=2.)
    keys,poses=w.finish().export()
    actual=trace-apply(frame,[1.68,.64,-3.58])
    phone=serialize(actual,frame,1.)
    contact=norm(actual-listening)[(ear>.995)&(T>=1.90)&(T<11.2)]
    assert np.isfinite(poses).all() and np.isfinite(phone).all()
    assert contact.max()<1.32,(contact.max(),w.error)
    print('Support call',len(poses),'samples, maximum drift',round(contact.max(),3),'cm')
    return keys,poses,phone
def pcm(path,signal):
    (OUTPUT/path).write_bytes(np.rint(np.clip(signal,-.97,.97)*32767.).astype('<i2').tobytes())
def ring():
    # A repeating two-register chime with a soft vibration pulse.
    t=np.arange(round(3.28*RATE))/RATE
    sound=np.zeros_like(t)
    for onset,note in ((.04,698.46),(.187,932.33),(.311,1174.66),(.475,1396.91),
                       (.819,932.33),(.976,1174.66),(1.17,1396.91)):
        u=np.clip(t-onset,0.,1.)
        p=2*np.pi*note*u
        sound+=.115*(np.sin(p)+.28*np.sin(2.012*p)+.126*np.sin(3.004*p))*np.minimum(1.,u*146.)*np.exp(-u*8.24)
    for b in (.0,.7):
        a=np.clip((t-b)/.34,0.,1.)
        sound+=.066*np.sin(2*np.pi*(116*t+14.*(t-b)**2))*np.sin(np.pi*a)**.6
    pcm('VisitorRing.pcm',sound)
def dialogue():
    # Korean lines are rendered offline from the installed system voice.
    # They remain local to this project and require no network at run time.
    track=[]
    offset=1.581
    for i,txt in enumerate(SPEECH):
        sr,d=wavfile.read(ROOT/'SourceArt/Field/Phone'/('Dispatch%d.wav'%i))
        a=d.astype(float).reshape(-1)/32768.
        valid=np.flatnonzero(np.abs(a)>.0075)
        a=a[max(0,valid[0]-round(.055*sr)):valid[-1]+round(.123*sr)]
        a=resample_poly(a,RATE,sr)
        a=sosfilt(butter(3,(296,3520),fs=RATE,output='sos',btype='band'),a)
        a=np.tanh(a*(.158/max(.001,np.std(a))))*.732
        meta=dict(begin=round(offset,4),end=round(offset+len(a)/RATE,4),text=txt,reply=False)
        track.append((meta,a))
        offset=meta['end']+.268
        if i==1:
            track.append((dict(begin=offset,end=offset+1.87,text='네, 가능합니다. 어디로 가면 될까요?',reply=True),None))
            offset+=2.12
    track.append((dict(begin=offset,end=offset+1.62,text='알겠습니다. 바로 가겠습니다.',reply=True),None))
    duration=round(offset+3.26,4)
    n=round(duration*RATE)
    t=np.arange(n)/RATE
    sound=np.zeros(n)
    for onset,note in [(1.385,769.),(duration-1.616,647.),(duration-1.509,532.)]:
        p=np.clip((t-onset)/.084,0.,1.)
        sound+=.072*np.sin(2*np.pi*t*note)*np.sin(np.pi*p)**2
    for meta,a in track:
        if a is None:continue
        start=round(meta['begin']*RATE)
        sound[start:start+len(a)]+=a
    pcm('VisitorCall.pcm',sound)
    return duration,[d for d,a in track]
def bake(data):
    keys,poses,phone=motion()
    assert data['operatorBones']==keys
    ring()
    duration,lines=dialogue()
    # This geometry is dormant in normal operation and while replaying cases.
    mesh=len(data['meshes'])
    with surface('F3 · dispatch handset',1100,True,family(5,256,256),pivot=(0.,0.,0.)):
        body()
    data['dispatch']=dict(mesh=mesh,frames=len(poses),length=duration,caption=lines,
       data=0,carry=poses.size,role='Operator',at=[0,0,0],bones=keys)
    (OUTPUT/'VisitorCall.pose').write_bytes(poses.astype('<f4').tobytes()+phone.astype('<f4').tobytes())
if __name__=='__main__':
    motion()
    print(dialogue()[0])
    ring()
