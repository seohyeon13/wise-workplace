"""Measure the actual gloves, work surfaces, controls and secondary gestures.
All distances are centimetres in UE world space unless marked mm.
"""
import sys,numpy as np
from scipy.spatial.transform import Rotation
from verify_drive import hand_points,component,db,data,saved,review,write,stats
from crew_skin import getstyle
from crew_timing import ts,FPS
from shift_duties import READERS,PRESS_CHECKS,SCANS,stock_locations,confirm_times,CUFF,DOCK
from workcell_motion import STARTS,BRACE,LOGS,check_points,PAGE_Z
trial='--trial' in sys.argv
report={}
errors=[]
def load(role):
    if trial and role not in ('Quality','Assembly','Drive'):
        return dict(np.load(saved/'FlowData'/('Try'+role+'.npz')))
    return data(role)
def result(role,kind,condition,**kw):
    key=db['roles'][role].get('station',role)
    report.setdefault(key,{})[kind]=kw
    print(key,kind,kw,flush=True)
    if not condition:errors.append((role,kind))
def take(stamps):
    return np.rint(np.asarray(stamps)*FPS).astype('i')
def points(d,side,indices,digit=''):
    p,n=hand_points(d,side,indices)
    return p[:,np.char.startswith(n,digit)] if digit else p
def box(p,origin,half):
    dist=np.abs(p-np.array(origin))-np.array(half)
    return np.linalg.norm(np.maximum(0.,dist),axis=-1)+np.minimum(0.,dist.max(axis=-1))
def finger_gap(d,side,ii,target,digit):
    return np.min(np.linalg.norm(points(d,side,ii,digit)-np.asarray(target)[:,None,:],axis=2),axis=1)
def press(role):
    d=load(role)
    cell,y,panels,materials,trays,watch=PRESS_CHECKS[role]
    outer,stack,rim,lip=stock_locations(cell)
    idx=[];goals=[]
    for j,(a,b) in enumerate(materials):
        idx.extend([a+(b-a)*s for s in (.346,.717)])
        goals.extend([stack,outer] if j%2 else [outer,stack])
    indices=take(idx)
    steel=finger_gap(d,'R',indices,goals,'Index')
    left=finger_gap(d,'L',indices,[rim]*len(idx),'Middle')
    tray=finger_gap(d,'L',take([.5*(a+b) for a,b in trays]),[lip]*len(trays),'Middle')
    # The task is counting. The worker points toward the counter lens
    # without contacting either its surface or the switches below it.
    clearance=[];target=[]
    for j,(a,b) in enumerate(panels):
        t=a+(.83 if j==0 else .46)
        q=points(d,'R',take([t+1.,t+1.61,t+2.43]),'Index')-np.array([-590.,y+66.,128.11])
        nearest=q[np.arange(len(q)),q[:,:,0].argmin(1)]
        clearance.extend(nearest[:,0].tolist())
        target.append(float(np.max(np.abs(nearest[:,1:]),axis=0)[0]))
    result(role,'stock',max(steel)<.55 and max(left)<.55 and max(tray)<.55,
           positions=len(goals),stack_error_mm=stats(10*steel),rail_error_mm=stats(10*left),cart_error_mm=stats(10*tray))
    result(role,'count',3.<min(clearance) and max(clearance)<7. and max(target)<6.85,
           checks=len(panels),lens_gap_cm=stats(np.array(clearance)),extreme_digit_cm=round(max(target),3))
def transport(role):
    d=load(role)
    h=getstyle(db['roles'][role]['style']).height
    elbow,mat,_=component(d,'sleeveL')
    # Undo the left arm T-pose bind to recover the screen basis.
    base=mat@Rotation.from_euler('X',-90.,degrees=True).as_matrix()
    position=elbow+base@CUFF*h
    gap=[];other=[];wall=[];lift=[]
    for a,b in READERS[role]:
        i=np.flatnonzero((ts>=a)&(ts<=b))
        p,labels=hand_points(d,'R',i)
        q=(p-position[i,None,:])@base[i]/h
        index=np.char.startswith(labels,'Index')
        case=box(q,[-1.518,0.,-.38],[1.3065,3.1775,4.304])
        in_screen=(abs(q[:,:,1])<2.56)&(abs(q[:,:,2])<3.13)
        contact=np.where(in_screen&index[None,:],q[:,:,0],100.).min(axis=1)
        other.append(float(np.min(np.where(in_screen&~index[None,:],q[:,:,0],100.))))
        for peak in confirm_times(a,b):
            gap.append(contact[np.argmin(abs(ts[i]-peak))])
            lift.append(contact[np.argmin(abs(ts[i]-peak+.272))])
        wall.append(float(np.min(case)))
    result(role,'cuff',max(abs(np.asarray(gap)))<.106 and min(other)>0. and min(wall)>.01 and min(lift)>.5,
           visits=len(wall),confirmations=len(gap),pad_gap_mm=stats(np.array(gap)*10),
           case_clearance_mm=round(min(wall)*10,3),other_min_mm=round(min(other)*10,3) if min(other)<99. else None)
def service():
    d=load('Service')
    xyz,mat,_=component(d,'tablet')
    minima=[];gap=[];times=[];body=[];targets=[]
    for start in range(0,len(ts),40):
        i=np.arange(start,min(len(ts),start+40))
        p,n=hand_points(d,'R',i)
        q=(p-xyz[i,None,:])@mat[i]/getstyle(5).height
        index=np.char.startswith(n,'Index')
        panel=box(q,[0.,0.,.926],[8.8,12.57,.181])
        minima.append(float(panel.min()))
        body.append(float(panel[:,~index].min()))
        for s in [-1,1]:
            for j in [-1,1]:
                body.append(float(box(q,[8.11*s,11.855*j,.081],[1.947,1.644,1.202]).min()))
        for frame,vert,pad in zip(i,q[:,index],panel[:,index]):
            if pad.min()<.022:
                times.append(frame)
                gap.append(pad.min())
                targets.append(vert[pad.argmin()])
    visits=np.split(np.array(times),np.nonzero(np.diff(times)>1)[0]+1)
    rows=np.array([-0.145,-2.544,-4.943])
    which=[np.argmin(abs(targets[times.index(v[0])][0]-rows)) for v in visits]
    result('Service','tablet',min(minima)>-.012 and min(body)>-.01 and which==[0,1,2]*9,
           row_touches=len(which),ordered=which==[0,1,2]*9,index_gap_mm=stats(np.array(gap)*10),
           bezel_clearance_mm=round(min(body)*10,3))
def grasp(role,d,side,i,handles,radius):
    p,n=hand_points(d,side,i)
    q=p-np.asarray(handles)[:,None,:]
    r=np.linalg.norm(q[:,:,:2],axis=2)
    results=[]
    for digit in ('Thumb','Index','Middle','Ring','Little'):
        used=np.char.startswith(n,digit)[None,:]&(abs(q[:,:,2])<5.213)
        results.extend(np.min(np.where(used,r,100.),axis=1)-radius)
    results=np.array(results)*10
    return stats(abs(results)),float(min(results)),float(max(results))
def assembly(trace):
    d=load('Assembly')
    ids=take([t+k for t in STARTS for k in (4.49,8.116)])
    err,a,b=grasp('Assembly',d,'L',ids,np.repeat(BRACE[None,:],len(ids),axis=0),2.208)
    result('Assembly','support',a>-1.35 and b<1.9,operations=len(ids),abs_gap_mm=err)
def quality(trace):
    d=load('Quality')
    pen,mat,_=component(trace,'marker')
    times=[];xy=[]
    for i in range(3):
        for j in range(3):
            for t,x,y in check_points(i,j):
                times.append(t);xy.append([x,y,PAGE_Z])
    ii=take(times)
    error=np.linalg.norm(pen[ii]-xy,axis=1)
    q,n=hand_points(d,'R',ii)
    local=(q-pen[ii,None,:])@mat[ii]
    radii=np.linalg.norm(local[:,:,:2],axis=-1)
    digit=[]
    for key in ('Index','Thumb','Middle'):
        use=np.char.startswith(n,key)[None,:]&(local[:,:,2]>1.934)&(local[:,:,2]<7.)
        digit.extend((np.min(np.where(use,radii,100.),axis=1)-.738)*10)
    result('Quality','pen',error.max()<.09 and max(abs(np.asarray(digit)))<1.84,
           tick_marks=9,stroke_error_mm=stats(10*error),finger_offsets_mm=stats(np.abs(digit)))
    g=component(trace,'caliper')[0]
    i=take([54.62,55.,55.52,55.764,56.074,56.513,56.850])
    err,a,b=grasp('Quality',d,'R',i,g[i]+[-3.42,0.,9.46],2.208)
    opening=g[:,1]-.55-850.
    measured=opening[take([55.52,55.764,56.074])]
    result('Quality','caliper',a>-1.41 and b<1.91 and np.max(abs(measured-16.))<.005,
           width_mm=stats(measured*10),grasp_error_mm=err)
def packing(trace):
    d=load('Packing')
    drive=data('Drive')
    laser,_,active=component(trace,'scanLine')
    tool=component(trace,'scanner')[0]
    i=np.flatnonzero(active[:,0]>.5)
    diff=[];stopped=[]
    # Determine the centre from the label and the UV gutter independently.
    bar=22.641+12.497*(160.-(221.+292.)/2.)/(320.*.976)
    for j in i:
        locations=[]
        for k in ('parcel0','parcel1'):
            p,_,s=component(drive,k)
            if s[j,0]>.9:locations.append((p[j],np.linalg.norm(p[j+1]-p[j-1])))
        place,travel=min(locations,key=lambda q:abs(q[0][1]-laser[j,1]))
        diff.append(laser[j]-place-[-32.694,.094,bar]);stopped.append(travel)
    diff=np.abs(diff).max(axis=0)
    err,a,b=grasp('Packing',d,'R',i,tool[i],2.201)
    home=take([b+.21 for a,b in SCANS])
    valid=np.max(abs(tool[home]-DOCK))<.001
    # The projected line is 2.29 mm high. Even its edges must stay on the bars.
    clearance=12.497*71./(2.*320.*.976)-diff[2]-.229/2.
    result('Packing','reader',valid and clearance>.22 and np.all(diff<[.16,.02,1.0]) and max(stopped)<.002 and a>-1.3 and b<2.,
           scans=len(SCANS),scan_frames=len(i),bar_margin_mm=round(float(clearance*10.),4),drift_cm=np.round(diff,4).tolist(),grip_error_mm=err,returned=bool(valid))
def main():
    for role in PRESS_CHECKS:press(role)
    for role in READERS:transport(role)
    service()
    trace=load('Trace')
    assembly(trace);quality(trace);packing(trace)
    assert not errors,errors
    assert len(report)==9
    if not trial:write(review/'worker-duties.json',dict(revision=db['castRevision'],performers=report))
    print('Verified all 9 workers')
if __name__=='__main__':main()
