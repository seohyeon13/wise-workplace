"""Check actual sleeve vertices through both opening and closing panel sweeps."""

from review_held_props import ROOT,walk_tracks,Rotation,np,json
from pathlib import Path
def posed(data,op,who):
    with np.load(ROOT.parents[1]/'Saved/FlowData/SK_Operator07.npz') as a:
        names=a['bones'].tolist()
        rest=a['rest']
        weights=a['weights']
        xyz=a['p']
    indices=np.where(weights[:,[names.index(x)for x in ['armR','sleeveR','armL','sleeveL']]].sum(1)>.5)[0]
    pos=xyz[indices];weights=weights[indices]
    v=op['frames']
    out=np.zeros((v,len(pos),3))
    rot=data[:v*len(who)*7].reshape((v,len(who),7))
    for j,name in enumerate(names):
        if name in who:
            m=rot[:,who.index(name)]
            ix=weights[:,j]>.00001
            if not ix.any():continue
            rr=Rotation.from_quat(m[:,3:]).as_matrix()
            out[:,ix]+=weights[ix,j][None,:,None]*(np.einsum('ijk,lk->ilj',rr,pos[ix]-rest[j])+m[:,None,:3]+np.asarray(op['stand']))
    return out
def test(op,data,db):
    pts=posed(data,op,db['operatorBones'])
    side=-1 if op['source']==0 else 1
    for door in op['rig']:
        name=db['meshes'][door['mesh']]['key']
        offset=door['data']
        tr=data[offset:offset+10*op['frames']].reshape(-1,10)
        p=np.einsum('fvi,fij->fvj',pts-tr[:,None,:3],Rotation.from_quat(tr[:,3:7]).as_matrix())
        mid=np.array([-19.5*side,0.,72.])
        bad=(np.abs(p-mid)-[19.315,2.16,63.5]).max(2)
        other=(np.abs(p-[-19.5*side,2.01,72.])-[16.875,1.155,58.]).max(2)
        margin=np.minimum(bad,other)
        f,i=np.unravel_index(margin.argmin(),margin.shape)
        print(name,len(pts),'frames, minimum clearance',round(float(10*margin.min()),1),'mm')
        assert margin.min()>.2,(name,f,p[f,i])
if __name__=='__main__':
    db=json.loads((ROOT/'Main.json').read_text('utf8'))
    ops=[o for j in db['stations']for o in j['objects']]
    count=0
    for op,data in walk_tracks(ROOT/'Main.hands',b'SFH1',ops):
        if op['style']=='store' and op['item']=='can':
            test(op,data,db)
            count+=1
    assert count==4
