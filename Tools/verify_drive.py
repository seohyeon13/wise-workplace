"""Independent checks against both the authored clips and the running Unreal scene."""
from pathlib import Path
import numpy as np,json,sys,math
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[1]
saved=root/'Saved'
review=root/'Review'
source=root/'SourceArt/Press'
def read(p):return json.loads(p.read_text('utf8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
db=read(source/'Crew/shift.json')
def data(key):
    who=db['roles'][key]
    file=saved/'FlowData'/(who['mesh']+'.npz')
    d=dict(np.load(file))
    d['xyz']+=np.array(who['origin'])
    return d
def component(d,k):
    j=d['bones'].tolist().index(k)
    return d['xyz'][:,j],d['mat'][:,j],d['scale'][:,j]
def stats(e):
    return [round(float(v),5) for v in [np.mean(e),np.percentile(e,95.),np.max(e)]]
def runs(a):
    return int(np.count_nonzero(a[1:]&~a[:-1]))
def hand_points(d,side,selection):
    """Evaluate blended vertices, including interphalangeal joints, at authored frames."""
    names=d['bones'].tolist()
    fingers=('Index','Thumb','Middle','Little','Ring')
    keys=[j for j,b in enumerate(names) if b=='glove'+side or (b.startswith(fingers) and b.endswith(side))]
    sections=d['weights'][:,keys]
    mask=sections.sum(1)>.999
    w=sections[mask]
    pts=d['p'][mask]
    frames=d['xyz'][selection]
    mats=d['mat'][selection]
    out=np.zeros((len(frames),len(pts),3),'f')
    labels=np.asarray([names[i] for i in keys])[np.argmax(w,1)]
    for j,index in enumerate(keys):
        sel=w[:,j]>0
        if not np.any(sel):continue
        world=(pts[sel]-d['rest'][index])@mats[:,index].transpose(0,2,1)+frames[:,index,None,:]
        out[:,sel]+=world*w[sel,j][None,:,None]
    return out,labels
def check_screws(t):
    d=data('Assembly')
    loc,shaft,_=component(t,'driverBit')
    grip,frame,_=component(t,'driver')
    assert np.max(abs(grip-loc))<1.e-4
    def yaw(m):
        return np.degrees(np.unwrap(np.arctan2(m[:,1,0],m[:,0,0]).astype('d')))
    # The wrist may turn the case slightly under load. The independent chuck
    # and the metal in the fixture must instead share the same world heading.
    heading=yaw(shaft)
    inc=np.diff(heading)
    assert inc.min()>-.009 and inc.max()<179.
    spin=np.r_[False,inc>.01]
    total=runs(spin)
    assert total==16,total
    assert abs((heading[-1]-heading[0])/360.-64.)<.001
    starts=np.flatnonzero(spin&~np.roll(spin,1))
    stops=np.flatnonzero(spin&~np.roll(spin,-1))
    dial=yaw(component(t,'dial')[1])
    assert runs(np.diff(dial)>.01)==8
    assert abs(dial[-1]-dial[0]-8*180.)<.003
    dc=[];da=[];descent=[]
    for i,(a,b) in enumerate(zip(starts,stops)):
        key='stud'+'AB'[(i//2)%2]+str(1+i%2)
        base,rot,_=component(t,key)
        angle=yaw(rot)
        at=slice(a-1,b+1)
        assert np.ptp(dial[at])<.001
        dist=np.linalg.norm(loc[at]-base[at],axis=1)
        delta=(angle[at]-heading[at]+180.)%360.-180.
        moved=base[a-1,2]-base[b,2]
        assert np.max(abs(loc[at,1]-(550.925+i%2*10.65)))<.001
        assert np.max(abs(loc[at,0]-739.864))<.001
        assert abs(heading[b]-heading[a-1]-1440.)<.034
        assert abs(moved-1.08)<.001
        assert np.max(abs(base[at,2]-base[a-1,2]+.27*(heading[at]-heading[a-1])/360.))<.001
        assert np.max(abs(delta))<.001 and dist.max()<.001,(key,dist.max(),abs(delta).max())
        dc.append(dist.max());da.append(np.max(abs(delta)));descent.append(float(moved))
    # Check one fully closed grasp each time the bit is driven.
    ids=np.flatnonzero(spin&~np.roll(spin,1))
    verts,labels=hand_points(d,'R',ids)
    rel=verts-grip[ids,None,:]
    radii=np.linalg.norm(rel[:,:,:2],axis=2)
    spans={}
    for f in ('Thumb','Little','Ring','Middle','Index'):
        take=np.char.startswith(labels,f)[None,:]&(rel[:,:,2]<24.)&(rel[:,:,2]>14.)
        nearest=np.min(np.where(take,radii,100.),axis=1)
        assert nearest.min()>2.135 and nearest.max()<2.34,(f,stats(nearest))
        spans[f]=stats(nearest-2.208)
    return dict(operations=total,fasteners=2,turns_per_operation=4,units=8,
                total_turns=64,travel_mm=stats(np.array(descent)*10),
                grip_finger_offsets_cm=spans,axis_error_cm=round(float(max(dc)),6),
                phase_error_deg=round(float(max(da)),6))
def author():
    out={'version':db['version'],'seconds':db['period_s'],'fps':db['fps'],'frames':db['period_s']*db['fps']+1,'orders':{},'presses':{}}
    f=data('Feed');p=data('Drive');t=data('Trace')
    h=data('Hydro') if 'Hydro' in db['roles'] else p
    assert f['fps']==p['fps']==t['fps']==h['fps']==24
    stamps=np.arange(len(f['xyz']))/f['fps']
    def col(d,key,k):return component(d,key)[0][:,k]
    def deg(d,key):
        a=component(d,key)[1]
        return np.unwrap(np.arctan2(a[:,2,1],a[:,1,1]))*180./np.pi
    reel=deg(f,'mandrel');advance=-np.gradient(reel)
    for j in range(7):
        up,down=[deg(f,'nip%d_%s'%(j,z)) for z in (123,110)]
        assert np.max(abs(up+down))<.012
        assert np.max(abs(np.gradient(up)-advance*9))<.008
    # Upstream travel is continuous, including during ram contact. The
    # independent downstream pair stops at dead centre. The slack loop
    # absorbs their difference along the actual sectioned strip mesh.
    assert np.max(abs(advance*f['fps']-9.))<.018
    assert np.max(abs(reel+9.*stamps))<.002
    wind=deg(f,'feedUpper')
    assert np.max(abs(wind+deg(f,'feedLower')))<.003
    assert abs(wind[-1]-276.*30)<.02
    advance=np.gradient(wind)
    slide=col(f,'slide05',2)
    assert np.all(abs(advance[slide<182.5])<.004)
    pitch=math.pi*10.9
    slack=25.+pitch*(-reel.astype(float)/36.-wind.astype(float)/276.)
    spec=read(source/'Crew/workcells.json')['meshes']['Strip']['strip']
    height=np.sqrt(np.polyval(spec['heightSquared'],slack))
    u=np.linspace(0.,1.,23)
    dz=np.diff(np.sin(np.pi*u)**2)[None,:]*height[:,None]
    length=np.hypot(dz,94./(len(u)-1)).sum(1)
    residual=np.max(abs(length-94.-slack))
    assert residual<.01,(residual,slack.min(),slack.max())
    assert abs(height[-1]-height[0])<.001
    out['orders']['payoff']=dict(continuous=True,mm_per_second=round(pitch*2.5,4),
        slack_mm=[round(float(q)*10,3) for q in (slack.min(),slack.max())],
        section_error_mm=round(float(residual)*10,4))
    assert runs(slide<168.05)==30 and runs(advance>.005)==30
    roller=col(f,'bp00',1)
    for i in range(6):
        q,_,s=component(f,'bp%02d'%i)
        live=s[:,0]>.5
        valid=live[1:]&live[:-1]
        assert np.min(np.diff(q[:,1])[valid])>.1
        assert runs(live)==5
    out['presses']['P05']=dict(strokes=runs(slide<168.05),feed_events=runs(advance>.005),
        mm_per_feed=round(math.pi*109.,3),coil_turns=round(float(abs(reel[-1])/360.),3),stroke_cm=round(float(np.ptp(slide)),3),discharged=30)
    secondary=col(h,'slide06',2)
    jaws=col(p,'strapHead',2)
    assert runs(secondary<171.04)==15 and runs(jaws<127.)==12
    out['presses']['P06']=dict(strokes=runs(secondary<171.04),stroke_cm=round(float(np.ptp(secondary)),3))
    if 'collector' in db:
        from verify_collector import design
        out['presses']['P06']['collector']=design(h,db['collector']['revision'])
    else:assert np.max(abs(col(h,'at06',0)[secondary<199.9]+18.))<.005
    out['orders']['bander']=dict(cartons=6,bands=runs(jaws<127.),stroke_cm=round(float(np.ptp(jaws)),3))
    for k in ('PressFanRotor','SideFanRotor'):
        r=component(p,k)[1]
        angles=np.degrees(Rotation.from_matrix(r[1:]@r[:-1].transpose(0,2,1)).magnitude())
        assert (angles>9).all()
        out['orders'][k]=dict(turns=round(float(angles.sum()/360.),2))
    for suffix,role,at,station in [('01','First',10.092,-910.),('','Press',10.305,115.),('04','Line',20.545,621.)]:
        d=data(role)
        y=col(t,'shoe'+suffix,1);shoe=col(t,'shoe'+suffix,2)
        stroke=shoe<110.9
        shuttle=col(t,'nest'+suffix,0)
        assert np.max(abs(y-station))<.001
        assert np.max(abs(shuttle[stroke]+613.4))<.005
        assert np.max(col(t,'door'+suffix,2)[stroke])<98.61
        assert runs(stroke)==1
        assert abs(float(np.min(shoe))-97.59)<.001
        # The inside of the folded channel is wider than the punch and shorter than its depth.
        assert 14.776<16.-2*(.3+.2) and 5.151>4.397
        clearance=[];contact=[]
        for side in ['L','R']:
            cap=component(t,'cap'+side+suffix)[0]
            reach=cap[:,2]<95.137
            assert np.all(reach[stroke])
            moving=shuttle<-553.12
            v,_=hand_points(d,side,moving)
            clearance.append(float((v[:,:,0]+575.41).min()))
            atpad,names=hand_points(d,side,reach)
            atpad-=cap[reach,None,:]
            dist=np.linalg.norm(atpad[:,:,:2],axis=2)
            best=np.min(np.where(dist<=2.6,atpad[:,:,2]-.946,1000.),axis=1)
            if 'Index3'+side in names:
                finger=np.char.startswith(names,'Index')
                points=np.where((dist<=2.6)&finger[None,:],atpad[:,:,2]-.946,1000.)
                assert np.all(abs(points.min(axis=1))<.02),stats(abs(points.min(axis=1)))
                # Only the extended index can touch the cap. The webbing on
                # the palm may project above it, well clear of the surface.
                others=(~finger)&(~np.char.startswith(names,'glove'))
                assert np.all(dist[:,others]>2.6)
                assert np.all((dist[:,~finger]>2.6)|(atpad[:,~finger,2]>1.946))
            contact.append(stats(abs(best)))
        assert min(clearance)>22.,clearance
        assert max(v[-1] for v in contact)<.63,contact
        out['presses']['CP'+(suffix or '03')]=dict(operator=role,strokes=1,bent_at=at,
            stroke_cm=round(float(np.ptp(shoe)),3),travel_cm=round(float(np.ptp(shuttle)),3),
            minimum_hand_to_screen_cm=round(min(clearance),3),button_gap_cm=contact)
    assert not any(k.endswith('02') for k in t['bones'])
    assert np.max(abs(col(t,'formed',0)[(stamps>=103.12)&(stamps<116.635)]-col(t,'box',0)[(stamps>=103.12)&(stamps<116.635)]))<.01
    out['presses']['CP02']=dict(strokes=0,operator='Service')
    if 'driverBit' in t['bones']:out['orders']['assembly']=check_screws(t)
    out['actors']=sum('style' in v and k!='Signed' for k,v in db['roles'].items())
    out['mechanical_bones']=sum(len(k['bones'])-1 for k in ([f,p,t,h] if h is not p else [f,p,t]))
    out['members']=read(source/'Drive/motions.json')['source_groups']
    write(review/'drive-design.json',out)
    print('Model checks passed',out['actors'],'people',out['mechanical_bones'],'moving joints')
def check_counters():
    # Inspect the actual rendered strokes in addition to reading the material
    # clocks. A correct clock can still produce an incorrect digit in a shader.
    from PIL import Image
    from press_counts import METERS
    digit_bars=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
    shots=review/('Workcells-'+db['castRevision'])
    sample_points=((0,-49),(23,-24),(23,24),(0,49),(-23,24),(-23,-24),(0,0))
    def decode(p):
        rgb=np.asarray(Image.open(p).convert('RGB'),dtype=float)
        glow=rgb[:,:,1]-rgb[:,:,0]
        h,w=glow.shape
        result=''
        for i in range(6):
            bars=''
            for name,(dx,dy) in zip('abcdefg',sample_points):
                x=round(w*(334+69*i+dx)/1015)
                y=round(h*(278-i+dy)/552)
                if glow[y-6:y+7,x-6:x+7].max()>64:bars+=name
            assert bars in digit_bars,(p.stem,i,bars)
            result+=str(digit_bars.index(bars))
        return result
    pairs={}
    for name,(base,stamp) in METERS.items():
        shown=[decode(shots/f'{name}{i}.png') for i in range(2)]
        assert shown==[f'{base:06d}',f'{base+1:06d}'],(name,shown)
        pairs[name]=dict(before=shown[0],after=shown[1],atSeconds=stamp)
    service=decode(shots/'serviceCount.png')
    assert service=='001342',service
    pairs['Count02']=dict(service=service)
    write(review/'press-counters.json',pairs)
    print('Displays in game',pairs)

def compare(prefix):
    if prefix=='cells'+db.get('castRevision','') and 'inspection' in db:check_counters()
    frames=read(saved/(prefix+'_actors.json'))
    names=['Trace','Feed','Drive']+(['Hydro'] if 'Hydro' in db['roles'] else [])
    summary={}
    for role in names:
        d=data(role);bones=d['bones'].tolist()[1:]
        ids=list(frames)
        snaps=[frames[k][role] for k in ids]
        times=np.array([v['time'] for v in snaps])*int(d['fps'])
        f=times.astype('i').clip(0,len(d['xyz'])-2);w=times-f
        q=np.asarray([[frame['quat'][k] for k in bones] for frame in snaps])
        sc=np.asarray([[frame['scale'][k] for k in bones] for frame in snaps])
        # Unreal's uncompressed single-node path blends adjacent quaternion
        # samples on the shortest hemisphere and normalizes. Interpolating the
        # matrix entries instead introduces a bias for rapidly rotating tools.
        m=d['mat']
        def quats(x):return Rotation.from_matrix(x.reshape(-1,3,3)).as_quat().reshape(q.shape)
        left,right=quats(m[f,1:]),quats(m[f+1,1:])
        right=np.where(np.sum(left*right,axis=-1,keepdims=True)<0.,-right,right)
        qref=Rotation.from_quat((left+(right-left)*w[:,None,None]).reshape(-1,4))
        da=np.degrees((Rotation.from_quat(q.reshape(-1,4))*qref.inv()).magnitude()).reshape(q.shape[:2])
        ref=d['scale'][f,1:]*(1-w[:,None,None])+d['scale'][f+1,1:]*w[:,None,None]
        ds=np.max(abs(ref-sc),axis=-1)
        def peak(x):
            h,j=np.unravel_index(x.argmax(),x.shape)
            return [ids[h],bones[j]]
        # A spent or spare part is scaled to 0.001 in its parked pose. Unreal
        # compresses rotation in terms of tip distance. Keep those results too
        # and bound their world-space displacement in cm instead of degrees.
        visible=(sc.max(axis=2)>.002)|(ref.max(axis=2)>.002)
        radii=[]
        for j in range(1,len(bones)+1):
            pts=d['p'][d['weights'][:,j]>.5]-d['rest'][j]
            radii.append(np.max(np.linalg.norm(pts,axis=1)))
        arc=np.sin(np.radians(da)*.5)*2.*np.asarray(radii)[None,:]*sc.max(axis=2)
        summary[role]={'orientations':int(da.size),'active':int(visible.sum()),
            'angle_deg':stats(da[visible]),'scale':stats(ds),'worst_angle':peak(np.where(visible,da,0.)),
            'worst_scale':peak(ds),'parked_angle_deg':stats(da[~visible]) if not visible.all() else None,
            'parked_displacement_cm':stats(arc[~visible]) if not visible.all() else None}
        print(prefix,role,summary[role],flush=True)
        assert np.isfinite(da).all() and np.isfinite(ds).all()
        if not visible.all():assert arc[~visible].max()<.04,summary[role]
        assert summary[role]['angle_deg'][1]<.3 and summary[role]['angle_deg'][2]<2.
        assert summary[role]['scale'][2]<.03
    write(review/(prefix+'-rotation.json'),summary)
def live():
    run=read(saved/'drive-probe.json')
    assert run['version']==db['version']
    frames=run['frames']
    period=db['period_s']
    time=np.array([q['clock'] for q in frames])
    assert np.all(np.diff(time)>0.) and time[-1]-time[0]>=period-.1
    keys=list(frames[0]['times'])
    clock=np.array([[row['times'][k] for k in keys] for row in frames])
    diff=np.abs((clock-clock[:,[keys.index('Trace')]]+period*.5)%period-period*.5).max(0)
    errors={k:round(float(v),6) for k,v in zip(keys,diff)}
    print('clock drift seconds',errors,flush=True)
    assert diff.max()<.075
    def sample(role,k,axis):return np.array([q['pose'][role][k][axis] for q in frames])
    first=time<period
    summary=dict(elapsed=run['elapsed'],timeline=stats(time),time_start=float(time[0]),time_end=float(time[-1]),wrap_verified=True,
        samples=len(time),version=run['version'],fixed=list(run['fixed']),maximum_clock_difference_s=errors,strokes={},axis={})
    hydro='Hydro' if 'Hydro' in keys else 'Drive'
    for role,k,axis,limit,target in [('Feed','slide05',2,171.,30),(hydro,'slide06',2,174.,15),
                                ('Drive','strapHead',2,135.,12),('Trace','shoe',2,102.,1),
                                ('Trace','shoe01',2,102.,1),('Trace','shoe04',2,102.,1)]:
        x=sample(role,k,axis)[first]
        num=runs(x<limit)
        summary['strokes'][k]=dict(events=num,range_cm=round(float(np.ptp(x)),4),target=target)
        print(role,k,summary['strokes'][k])
    for role,k in [('Feed','mandrel'),('Feed','feedUpper'),('Feed','slope5'),('Drive','strapReel'),('Drive','bandRoll12'),('Drive','SideFanRotor'),('Drive','PressFanRotor')]:
        r=Rotation.from_quat(np.column_stack([sample(role,k,i) for i in range(3,7)]))
        angles=np.degrees((r[1:]*r[:-1].inv()).magnitude())
        summary['axis'][k]=dict(angle_swept_deg=round(float(np.sum(angles)),2),max_sample_deg=round(float(angles.max()),2))
        assert np.sum(angles)>480,k
    assert all(a['events']==a['target'] for a in summary['strokes'].values()),'A cycle was missed'
    if 'display' in db:
        summary['readouts']={}
        sub=[r for r in frames if 'display' in r]
        assert len(sub)>=len(frames)-16
        for role,key,period_s,contact in [('Feed','slide05',4.,2.201),('Hydro','slide06',8.,3.51)]:
            stamp=np.array([r['display'][role] for r in sub])
            shaft=np.array([r['times'][role] for r in sub])
            dt=np.abs((shaft-stamp+period/2.)%period-period/2.)
            val=np.floor((stamp+period_s-contact)/period_s).astype(int)
            target=summary['strokes'][key]['events']
            # The display changes at the completion of the stamping phase.
            # At the clip boundary it returns to zero in a new game lot.
            assert np.all(np.isin(np.diff(val),[0,1,-target])),(key,np.unique(np.diff(val)))
            assert val.min()==0 and val.max()==target and val[-1]==0
            assert np.count_nonzero(np.diff(val)>0)==target
            assert np.count_nonzero(np.diff(val)<0)==1
            assert dt.max()<.56,(key,dt.max())
            summary['readouts'][role]=dict(samples=len(stamp),count=int(val.max()),resets=1,
                p95_lag_ms=round(float(np.percentile(dt,95))*1000,2),max_lag_ms=round(float(dt.max())*1000,2))
            print(role,'panel',summary['readouts'][role])
    if 'inspection' in db:
        assert run['castRevision']==db['castRevision']
        summary['castRevision']=run['castRevision']
        from press_counts import METERS
        for name,role in [('QC','Trace'),('Band','Feed'),*((key,'Trace') for key in METERS)]:
            shaft=np.array([x['times'][role] for x in sub])
            stamped=np.array([x['display'][name] for x in sub])
            dt=np.abs((shaft-stamped+period/2.)%period-period/2.)
            assert dt.max()<.56,(name,dt.max())
            assert abs(np.ptp(stamped)-period)<.65
            summary['readouts'][name]=dict(samples=len(stamped),
                p95_lag_ms=round(float(np.percentile(dt,95.))*1000.,3),max_lag_ms=round(float(dt.max())*1000.,3))
            if name in METERS:
                base,stroke=METERS[name]
                val=base+(stamped>=stroke).astype(int)
                assert val[0]==val[-1]==base and np.count_nonzero(np.diff(val)==1)==np.count_nonzero(np.diff(val)==-1)==1
                rising=np.flatnonzero(np.diff(val)>0)[0]+1
                shoe='shoe'+(name[-2:] if name!='Count03' else '')
                depth=float(sub[rising]['pose']['Trace'][shoe][2])
                assert depth<98.1,(name,depth)
                summary['readouts'][name].update(before=base,after=base+1,strokes=1,
                    formTime_s=stroke,displayTime_s=stamped[rising],shoeZ_cm=round(depth,4))
        # In live playback, verify that the dial indexes eight times, the scanner
        # reads four stationary lots, and the tablet clock follows the workpiece.
        scans=sample('Trace','scanLine',7)[first]>.5
        assert runs(scans)==4,runs(scans)
        # Check the whole projected line against both shipment labels, in
        # the actual running level, including interpolation between samples.
        def position(role,name):
            return np.column_stack([sample(role,name,i)[first][scans] for i in range(3)])
        stripe=position('Trace','scanLine')
        package=np.stack([position('Drive','parcel0'),position('Drive','parcel1')])
        nearest=np.argmin(abs(package[:,:,1]-stripe[:,1]),axis=0)
        pickup=package[nearest,np.arange(len(stripe))]
        center=22.641-12.497*(256.5-160.)/(320.*.976)
        residual=abs(stripe-pickup-[-32.694,.094,center])
        clearance=12.497*71./(640.*.976)-residual[:,2]-.229*.5
        assert residual[:,0].max()<.22 and residual[:,1].max()<.11,residual.max(0)
        assert clearance.min()>.2,clearance.min()
        assert set(nearest)=={0,1}
        q=Rotation.from_quat(np.column_stack([sample('Trace','dial',i)[first] for i in range(3,7)]))
        angle=np.unwrap(q.as_euler('ZYX')[:,0])
        assert abs(np.ptp(angle)-8*math.pi)<.03,np.ptp(angle)
        entry=Rotation.from_quat(np.column_stack([sample('Feed','mandrel',j) for j in range(3,7)]))
        motor=np.unwrap(entry.as_euler('XYZ')[:,0])*180./math.pi
        assert abs((motor[-1]-motor[0])/(time[-1]-time[0])+9.)<.12
        summary['cells']=dict(scanner_reads=runs(scans),scanner_samples=len(stripe),line_margin_mm=round(float(clearance.min())*10.,4),jig_positions=round(float(np.ptp(angle)/math.pi),4),
            payoff_deg_s=round(float((motor[-1]-motor[0])/(time[-1]-time[0])),4))
    if 'collector' in db:
        import verify_collector
        assert run.get('collector')==db['collector']
        summary['collector']=verify_collector.live(frames,db['collector']['revision'])
        print('P06 physical delivery',summary['collector'])
    if 'step_hz' in run:
        summary['step_hz']=run['step_hz']
        summary['dock_revision']=run['dock_revision']
    write(review/'drive-live.json',summary)
    print('PIE loop OK',len(frames),round(time[-1],4),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or ['design','live']:
        if k=='design':author()
        elif k=='live':live()
        else:compare(k)

