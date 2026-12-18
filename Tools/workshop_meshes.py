"""Local revisions of the installed workbench labels, QC screen and coil path.
Use the original baked faces, preserving all other panels and UV charts.
"""
from pathlib import Path
import json
import numpy as np
from flow_layout import cache,art,out,read,write
from drive_split import subset

def travel(data,origin):
    # The buffer geometry is sampled at the original machine datums. Store a
    # distance coordinate on every surface including both .4 cm cut edges.
    x,y,z=(data['p']+origin).T
    before=y<-760.
    # The flat feed overlaps the flexible span by half a millimetre.
    buffer=(y>=-706.01)&(y<=-611.99)&(abs(y+612.05)>.01)
    assert not np.any(buffer&before)
    def profile(mask):
        ys=np.unique(y[mask])
        zs=np.array([z[mask&(y==a)].max() for a in ys])
        return ys,zs
    coil_y,coil_z=profile(before)
    lengths=np.r_[0,np.cumsum(np.hypot(np.diff(coil_y),np.diff(coil_z)))]
    loop_y,loop_z=profile(buffer)
    assert len(loop_y)==23 and len(coil_y)==28
    u=(loop_y+706.)/94.
    sag=np.sin(np.pi*u)**2
    h=np.linspace(0.,42.,601)
    extra=np.hypot(np.diff(loop_y),h[:,None]*np.diff(sag)).sum(1)-94.
    height2=np.polyfit(extra,h*h,4)
    assert np.max(abs(np.polyval(height2,extra)-h*h))<.012
    # Integral of arc length at each cross section, polynomial in slack.
    arc=np.cumsum(np.hypot(np.diff(loop_y),h[:,None]*np.diff(sag)),axis=1)
    arc=np.column_stack([np.zeros(len(h)),arc])
    gain=(arc-94.*u)
    # The shape is close to s - sin(4 pi s) / (4 pi). Store a compact
    # quadratic correction so the travel marks advance without creeping.
    c=np.linalg.lstsq(np.stack([extra,extra**2],1),gain,rcond=None)[0]
    drift=np.max(abs(extra[:,None]*c[0]+extra[:,None]**2*c[1]-gain))
    assert drift<.08,drift
    span=np.where(before,0.,np.where(buffer,1.,2.))
    s=np.where(before,np.interp(y,coil_y,lengths)-lengths[-1]-92.,y+706.)
    s=np.where(span==2.,s+25.,s)
    offset=np.where(buffer,116.7-np.interp(y,loop_y,loop_z),0.)
    t=lambda a:np.where(buffer,np.interp(y,loop_y,a),0.)
    # The exporter preflips UV1, so pack the Blender V convention on UV2/3 here.
    data['uv0'][:]=np.stack([span,(x+39.)/17.9],1)
    data['uv1'][:]=np.stack([s/100.,1.-offset/20.],1)
    data['uv2'][:]=np.stack([t(c[0]),1.-t(c[1])*100.],1)
    return {'heightSquared':height2.tolist(),'arcErrorCm':float(drift),
            'inletCm':float(lengths[-1]),'bridgeCm':92.,'bufferChordCm':94.,
            'u':u.tolist(),'extraAtRestCm':25.}

def revise(rev):
    table=read(out/'models.json')
    versions=read(out/'revisions.json')
    report={}
    machines=read(art/'Drive/units.json')['units']
    for name in ('BenchDress1','BenchDress3','Metrology','Strip','Crown','Fixture'):
        row=table[name]
        original=machines[name]['mesh'] if name in ('Crown','Fixture') else row['mesh']
        d=dict(np.load(cache/(original+'_ue.npz')))
        charts=np.load(cache/(original+'_charts.npy'))
        o=np.array(row['pos'])
        v=d['p']+o
        face=d['q']
        p=v[face];center=p.mean(axis=1)
        tag=d['ids']==1
        keep=np.ones(len(face),bool)
        info={}
        if name=='BenchDress1':
            # Reuse the assembly sign in the existing atlas. Only the first
            # bench was mislabelled. The packing area retains its own sign.
            selected=tag&(center[:,2]>230.)
            assert selected.sum()==1
            ix=face[selected].flatten()
            # UVs on disk are in Blender coordinates here.
            old=d['uv0'][ix]
            if old[:,0].min()>.75:d['uv0'][ix]+=np.array([-.75,1./12.])
            reference=np.load(cache/'SM_Flow_BenchDress2_ue.npz')
            desired=reference['uv0'][reference['q'][reference['ids']==1][0]]
            assert np.allclose(d['uv0'][ix],desired,atol=.0001)
            info['sign']='부품 조립'
        elif name=='BenchDress3':
            # Retire the loose sample parts and their support where the new
            # dial fixture sits. The overhead sign is printed with the jig.
            sample=(p[:,:,2].min(1)>=90.)&(p[:,:,2].max(1)<110.)&(p[:,:,0].max(1)<787.)
            assert sample.sum()==240
            keep&=~(sample|(tag&(center[:,2]>230.)))
            info['sign']='가이드 롤러 조립'
        elif name=='Metrology':
            # Board, gauge and hardcopy sit exactly on the original supports.
            # Remove the three old printed faces to prevent depth fighting.
            for at in [(735.93,846.,120.),(724.,903.,96.71),(751.08,909.,136.)]:
                hit=tag&(np.linalg.norm(center-at,axis=1)<.02)
                assert hit.sum()==1
                keep&=~hit
        elif name=='Strip':info['strip']=travel(d,o)
        else:
            from press_finish import automatic
            info['paint']=automatic(name,d)
        if not keep.all():d=subset(d,keep)
        from press_finish import SUFFIX
        new=original+rev+(SUFFIX if name in ('Crown','Fixture') else '')
        bounds=np.stack([d['p'].min(0)+o,d['p'].max(0)+o])
        assert np.max(abs(bounds-np.array(row['bounds'])))<.01,name
        np.savez(cache/(new+'_ue.npz'),**d)
        np.save(cache/(new+'_charts.npy'),charts[keep])
        versions[row['mesh']]=new
        report[name]=dict(mesh=new,slots=['FlowIron','FlowInk'][:row['sections']],retiredFaces=int(sum(~keep)),**info)
        print(name,new,'faces',len(d['q']),flush=True)
    write(out/'revisions.json',versions)
    write(art/'Crew'/'workcells.json',dict(revision=rev,meshes=report))
    return report
if __name__=='__main__':
    import sys
    revise(sys.argv[1])
