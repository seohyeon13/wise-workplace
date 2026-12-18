"""Extract the working members without changing the original steel bake or station datums."""
import sys
from pathlib import Path
import numpy as np
import flow_geo as g
from flow_layout import art,out,cache,read,write
import flow_machines as m
import flow_logistics as l
import flow_fittings as f
folder=art/'Drive'
folder.mkdir(exist_ok=True)
def subset(z,mask):
    q=z['q'][mask]
    ix,inv=np.unique(q,return_inverse=True)
    d={k:v[ix] for k,v in z.items() if k not in ('q','sm','ids')}
    return dict(d,q=inv.reshape(q.shape).astype('i'),ids=z['ids'][mask],sm=z['sm'][mask])
def split(rev='D'):
    table=read(out/'models.json')
    use=read(out/'atlas.json')['machines']
    targets=('PressFan','SideFan','Reel','Leveler','Crown','Fixture','Packing','Transfer')
    units={};motion={}
    def save():
        name=g.identity[0]
        parts=g.parts[:];g.parts.clear()
        if name not in targets:return
        row=table[name]
        base=row['mesh']
        assert base=='SM_Flow_'+name
        raw=dict(np.load(cache/(base+'.npz')))
        baked=dict(np.load(cache/(base+'_ue.npz')))
        ps=np.vstack([s[0] for s in parts])
        assert ps.shape==raw['p'].shape and np.allclose(ps,raw['p'],rtol=1.e-7,atol=.0001),(name,ps.shape,raw['p'].shape)
        assert np.array_equal(raw['q'],baked['q'][:,::-1])
        origin=np.array(row['pos'],'f')
        pos=baked['p']+origin
        delta=pos-ps
        assert np.max(np.ptp(delta,axis=0))<.002
        labels=[];active='fixed'
        for idx,part in enumerate(parts):
            active=g.groups.get(idx,active)
            labels.extend([active]*len(part[1]))
        labels=np.array(labels)
        stat=labels=='fixed'
        assert np.any(stat) and not np.all(stat) and len(labels)==len(raw['q'])
        target='SM_LineRest'+name+rev
        rest=subset(baked,stat)
        np.savez(cache/(target+'_ue.npz'),**rest)
        charted=name in use
        if charted:
            chart=np.load(cache/(base+'_charts.npy'))
            np.save(cache/(target+'_charts.npy'),chart[stat])
        bounds=rest['p']+origin
        slots=['FlowIron' if charted else 'FlowCoat','FlowInk'][:int(rest['ids'].max())+1]
        a=dict(mesh=target,source=base,slots=slots,bounds=np.round([bounds.min(0),bounds.max(0)],3).tolist(),
            fixed=int(stat.sum()),replaced=int((labels=='replace').sum()),groups={},origin=origin.tolist(),shift=delta[0].tolist())
        for group in sorted(set(labels)-{'fixed','replace'}):
            mask=labels==group
            data=subset(dict(p=pos,q=raw['q'],sm=raw['sm'],ids=raw['ids'],a=raw['a'],ao=1-baked['uv1'][:,1]),mask)
            key=name+'Rotor' if group=='rotor' else group
            assert key not in motion
            motion[key]=data
            np.savez(cache/('Working_'+key+'.npz'),**data)
            a['groups'][key]=int(mask.sum())
        assert sum(a['groups'].values())+a['fixed']+a['replaced']==len(raw['q'])
        print(name,a['fixed'],len(a['groups']),sum(a['groups'].values()),a['shift'],flush=True)
        units[name]=a
    old=m.end,l.end,f.end
    try:
        m.end=l.end=f.end=save
        m.machines()
        l.dispatch()
        for n,p in [('PressFan',(-470,297,164)),('SideFan',(607,-105,-18))]:
            g.begin(n,n)
            f.fan(*p);save()
    finally:
        m.end,l.end,f.end=old
    assert set(units)==set(targets)
    write(folder/'units.json',dict(version=rev,units=units))
    print('Matching bind vertices for',len(motion),'groups')
if __name__=='__main__':split(sys.argv[1] if len(sys.argv)>1 else 'D')

