"""Fit a woven role patch to the actual shirt panel, in vest-bone space."""
from functools import lru_cache
import numpy as np
from field_mesh import ROOT,world,patch,hit,surface,local,family

@lru_cache(None)
def panel(code):
    with np.load(ROOT/'Saved'/'FlowData'/('SK_Shift'+code+'U03.npz')) as src:
        corners=np.unique(src['q'][src['ids']==1])
        p=src['p'][corners]
        loc=p[(p[:,0]<0)&(np.abs(p[:,1])<13)&(p[:,2]>115)].reshape(9,15,3).astype(float)
        loc-=src['rest'][list(src['bones']).index('vest')]
    loc[:, :, 0]-=.233
    loc[:,:,1]*=1.066
    loc[:,:,2]+=(loc[:,:,2]-loc[4,7,2])*.079
    return loc

def badge(code,role,n):
    company='HJ' if n in (6,17,21,24) else 'SF'
    sew(code,role,company,str(n).zfill(2))

def sew(code,role,company,number):
    loc=panel(code)
    # Preserve the same local orientation as the back panel in crew_skin.
    left,top,right,bottom=world.signs.uv(role+'\n'+company+'  /  '+number,'navy' if company=='SF' else 'kelp',1.78)
    u=np.linspace(right,left,15)
    v=np.linspace(bottom,top,9)
    for j in range(8):
        for i in range(14):
            ids=[(j,i+1),(j+1,i+1),(j+1,i),(j,i)]
            patch('msg',[loc[c,d] for c,d in ids],[(u[d],v[c]) for c,d in ids])

# Visitors share the depot's workwear. The field assignment on a vest
# belongs to this district, not to the studio source of its animation.
DUTIES={
    '포장재 출고 담당':('출하','D2'),
    '원료 검사 담당':('검사','F1'),
    '협력사 셔틀 담당':('배차','G1'),
    '방문 안내':('안내','Y1'),
    '협력사 셔틀':('배차','Y1'),
    '운반 동선 연락':('운반','T1')}

def on_site(scene):
    scene['staffVests']=1
    for idx,p in enumerate(scene['crew']):
        job=p['job']
        code={'Lead':'Service','Tablet':'Service','Check':'Dispatch',
              'Patrol':'Dispatch','Clerk':'Runner','Scan':'Runner'}[job]
        if job=='Clerk':assert p['alt']==1
        company='HJ' if p['team']=='Dock' else 'SF'
        if job=='Lead':title,unit='반장',str(p['story']).zfill(2)
        elif job=='Patrol':title,unit='순회',str(p['alt']+1).zfill(2)
        else:
            title,unit=DUTIES[p['name']]
            hit(*p['at'][:2],p['at'][2]+84.,42.,40.,168.,p['yaw'],trace=3)
        key=company+' · vest '+str(idx)+' '+title
        # Owned by the skeletal component. Suppress free-standing geometry
        # in legacy readers, and prevent scenery LOD from spawning a copy.
        with surface(key,4900,False,family(p['story'] or 1,256,256),ao=False,pivot=p['at']):
            with local(p['at']):sew(code,title,company,unit)
        p.update(patch=len(scene['meshes'])-1,label=title,number=unit)
