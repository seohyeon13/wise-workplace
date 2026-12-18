"""Reconstruct the linear skin from UE world-space joint frames and original vertex weights.
This checks actual compressed poses independently of the source grip optimiser.
"""
from verify_drive import data,hand_points,component,stats,read,write,saved,review,db
from scipy.spatial.transform import Rotation
import numpy as np,sys
prefix=sys.argv[1]
frames=read(saved/(prefix+'_actors.json'))
view=list(frames)
def measured(role):
    a=data(role)
    keys=a['bones'].tolist()
    snap=[frames[v][role] for v in view]
    def take(field):return np.array([[f[field][k] for k in keys] for f in snap])
    world=take('bones')
    angles=Rotation.from_quat(take('quat').reshape((-1,4))).as_matrix().reshape((len(snap),len(keys),3,3))
    scales=take('scale')
    stamps=np.array([r['time'] for r in snap])*db['fps']
    i=np.minimum(stamps.astype(int),len(a['xyz'])-2)
    mix=stamps-i
    predicted=a['xyz'][i]+(a['xyz'][i+1]-a['xyz'][i])*mix[:,None,None]
    error=np.linalg.norm(predicted[:,1:]-world[:,1:],axis=-1)
    a['xyz']=world
    a['mat']=angles*scales[:,:,None,:]
    a['scale']=scales
    return a,stats(error)
def offset(a,side,views,target,body):
    k=np.asarray([view.index(v) for v in views])
    points,names=hand_points(a,side,k)
    origin,axis,_=component(body,target)
    q=(points-origin[k,None,:])@axis[k]
    return q,names
report=dict(series=prefix,version=db['version'],coordinate_errors_cm={},push={},assembly={},tablet={})
people={}
for k in ('Press','First','Line','Assembly','Service','Dispatch','Runner','Quality','Packing','Trace'):
    people[k],report['coordinate_errors_cm'][k]=measured(k)
tr=people['Trace']
for side,v in (('R','button'),('L','hold')):
    q,names=offset(people['Press'],side,[v],'cap'+side,tr)
    radius=np.linalg.norm(q[0,:,:2],axis=-1)
    z=q[0,:,2]-.946
    i=np.argmin(np.where(radius<=2.6,z,1000.))
    report['push'][v]={'bone':str(names[i]),'offset_mm':round(float(10*z[i]),4),'pad_radius_mm':round(float(10*radius[i]),4)}
q,names=offset(people['Assembly'],'R',['screw1','screwside','screw2','drillbit'],'driver',tr)
for key in ('Thumb','Index','Middle','Ring','Little'):
    pts=q[:,np.char.startswith(names,key)]
    d=np.linalg.norm(pts[:,:,:2],axis=2)
    nearest=np.where((pts[:,:,2]>14.291)&(pts[:,:,2]<24.),d,100.).min(axis=1)
    report['assembly'][key]=stats((nearest-2.208)*10.)
for side in ('L','R'):
    a=people['Service']
    q,names=offset(a,side,['inspect','inspect2','inspect3','inspect4','terminal','logbook2','logbook3'],'tablet',a)
    q/=1.014
    screen=(abs(q[:,:,0])<7.65)&(abs(q[:,:,1])<11.2)
    inside=screen&(q[:,:,2]<1.055)&(q[:,:,2]>-1.231)
    report['tablet'][side]=dict(inside=int(inside.sum()),above_max_vertices=int((screen&(q[:,:,2]>1.107)).sum(axis=1).max()))
report['tested_views']=len(view)
if 'foldStart' in view:
    report['carton']={}
    for s,sign in (('R',1),('L',-1)):
        current={}
        for label in ('foldStart','foldSide','foldEnd','withdraw','send'):
            target='box' if label=='send' else 'lid'+s
            xyz,labels=offset(people['Packing'],s,[label],target,tr)
            x,y,z=xyz[0].T
            if label=='send':
                inside=(np.abs(y)<13.77)&(z>0.)&(z<8.358)
                gap=-x-11.1835
            else:
                inside=(np.abs(x)<11.096)&(y*sign<=0)&(y*sign>-13.638)
                gap=z-np.where(np.abs(y)>11.72,.318,.273)
            if label=='withdraw' and not inside.any():
                current[label]={'clear':True}
                continue
            idx=int(np.argmin(np.where(inside,gap,np.inf)))
            assert inside[idx],(label,s)
            mm=round(float(gap[idx]*10),4)
            current[label]={'bone':str(labels[idx]),'offset_mm':mm}
            if label=='withdraw':assert mm>0.,(label,s,mm)
            else:assert abs(mm)<1.5,(label,s,mm)
        report['carton'][s]=current
    print('Carton',report['carton'])
print('Push',report['push'],'Shaft',report['assembly'],'Tablet',report['tablet'])
print('XYZ max cm',max(r[-1] for r in report['coordinate_errors_cm'].values()))
assert all(k['bone'].startswith('Index') and abs(k['offset_mm'])<1. and k['pad_radius_mm']<4. for k in report['push'].values())
assert max(max(abs(i) for i in v) for v in report['assembly'].values())<1.8
assert report['tablet']['L']['above_max_vertices']==0 and not any(v['inside'] for v in report['tablet'].values())
write(review/'grip-ue.json',report)
