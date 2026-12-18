"""Fabrication layouts for the four single-operation presses; data in UE centimetres."""
from stock_ticket import *
import sys,random,time
from bake_cast import geom,query
from flow_logistics import skid
palette.update(case=(.072,.084,.088,.268,.442))
src=read(out/'site.json')
items={r['key']:r for r in src['actors']}
rows={}
def loc(k):return items['Prop_%03d'%k]
def caster(x,y):
    with local([x,y,0],11 if x*y<0 else -7):
        X('rubber',0,0,6,4.63,6,26)
        for side in (-1,1):
            X('case',side*2.44,0,6,.432,4.33,22)
            X('zinc',side*2.77,0,6,.33,3.16,22)
            B('steel',side*3.,1.,10,.442,5.53,10.7,.133)
            X('tool',side*3.47,0,6,.664,1.221,7)
        B('zinc',0,1,14.873,8.83,10.63,1.358,.29)
        Z('tool',0,1,16,1.1,3.99,17)
        if y>0:B('rust',0,5.71,9.1,5.01,6.722,.724,.26)
def id_plate(i,y,z,depth=4,w=27):
    for x in (-9,9):B('steel',x,y-depth*.5,z,1.56,depth,2.09,.154)
    holder(i,0,y,z,w)
def record(name,n,**extra):
    row=report[name]
    source=loc(n)
    rows[label_for(source)]=dict(row,place=source['xyz'],yaw=source['yaw'],key=name,**extra)
def label_for(s):return s['key']+'_'+s['asset']
def pick_stand(i,no):
    name='Pick0'+str(i)
    begin(name,'CP–0%d 절단 소재 공급대'%i,'box','press')
    tone=['','teal','slate','ocean','green'][i]
    for s in (-1,1):
        for t in (-1,1):
            x,y=46*s,35*t
            foot(x,y,r=4.92)
            B(tone,x,y,41.442,4.616,4.616,72.606,.264,9.3)
            for z in (17.,71.72):bolt(x,y+t*2.316,z,1.,1,t)
            B('frame',x,y,6.414,6.155,6.156,1.006,.187)
        B(tone,s*46,0,17.,4.22,66.2,5.04,.203)
        B(tone,s*46,0,73.42,4.44,66.2,7.01,.207)
        for j in [17.,73.44]:B(tone,0,s*35,j,87.74,4.187,6.32,.193)
    B('tool',0,0,20.367,91.,68.,.681,.12)
    for j in [-1,1]:
        B('slate',j*24,-2,21.94,36.7,49,2.673,.39)
        for t in (-1,1):B('poly',j*24+18.18*t,-2,24.032,.9,49.1,6.4,.14)
        B('poly',j*24,22.049,24.015,35.588,.81,6.3,.067)
    B('steel',0,0,77.88,101.89,80.84,2.352,.261,7.)
    B('rubber',0,0,79.361,100.,79.,.728,.185,3.1)
    # A shallow edge and removable dividers keep the blanks in short piles.
    for s in (-1,1):
        B(tone,s*50.25,0,80.286,1.01,81.14,4.725,.136)
        B(tone,0,s*40.33,80.31,100.,1.,4.759,.165)
        for x in (-41,-22,21,41):bolt(x,s*40.891,80.42,.72,1,s)
    for x in [-43.1,-14.5,14.5,43.1]:
        for y in [-21,22]:B('zinc',x,y,81.074,.774,30.909,3.38,.114)
    rng=random.Random(203+i)
    units=0;stacks=[]
    for j in range(5):
        y=-30+j*15.05
        for col in range(3):
            x=(col-1)*28.55
            if j==4 and col==1:continue # active stack is separate below
            if j==4 and col==0 and i in [2,4]:continue
            if j==3 and col==2 and i==3:continue
            count=rng.choice([7,8,12,13,15,18,20])
            x+=rng.uniform(-.51,.51);y1=y+rng.uniform(-.481,.481)
            with local([x,y1,79.725],rng.uniform(-1.7,1.7)):
                bundle(count,rng)
            units+=count
            stacks.append([x,y1,count])
    count=7
    with local([0,30.1,79.725]):bundle(count,rng,True)
    stacks.append([0,30.1,count]);units+=count
    id_plate(i*2-2,40.923,71.002,5.6,29.55)
    end()
    record(name,no,lot='L126-%dB'%i,line=i,quantity=units,stacks=stacks,
           top=[0.,30.1,round(79.725+count*T,4)],type='blank')
def bundle(count,rng,active=False):
    # All layer edges are modelled. Internal faces hidden between tightly
    # stacked sheets share a punched core rather than redundant coplanar polygons.
    with local([0,0,0]):blank('darkgalv',3,(count-1)*T)
    for j in range(1,count):
        jitter=.03*rng.random()
        for s in (-1,1):
            B('tool',0,s*(5+jitter),j*T-.029,24.,.037,.041)
            B('linecut',s*(12+jitter),0,j*T-.029,.034,10,.041)
    with local([0,0,(count-1)*T],0. if active else rng.uniform(-1.,1.)):
        blank(rng.choice(['galv','roll','sheet']),4)
def formed(i,no):
    name='Bins0'+str(i)
    begin(name,'CP–0%d 성형품 이송 대차'%i,'box','press')
    tone=['','ocean','blue','teal','ocean'][i]
    for s,t in itertools.product((-1,1),repeat=2):
        caster(s*32.11,t*22.15)
        B(tone,s*36.72,t*26.35,46.96,4.227,4.227,61.012,.314,7.)
        Z('tool',s*36.72,t*26.35,16.683,1.,2.361,18)
    for z in [18.81,70.07]:
        B(tone,0,0,z,78.22,57.89,4.19,.33,8.)
        B('slate',0,0,z+2.11,75.199,54.336,.8,.12)
        for s in (-1,1):
            B('tool',s*35.16,0,z,2.161,59.19,3.51,.286)
            B('frame',0,28.88*s,z+.11,70.228,.56,1.535,.109)
        for x in (-29,29):bolt(x,29.02,z+.768,.801,1,1)
    for s in (-1,1):
        B('frame',s*38.765,0,48.,1.01,52.,2.,.148)
        B(tone,0,-26.384,44.63,72.96,2.044,5.224,.213)
    for x in (-15,15):
        for j in range(3):
            z=22.4+j*2.756
            B('poly',x,-1,z,25.,43.09,2.282,.273)
            for s in (-1,1):B('rubber',x+s*12.325,-1,z+1.07,.43,43.,.771)
    B('zinc',0,0,73.306,80.,58.116,2.225,.281,4.)
    B('poly',0,0,74.938,78.89,57.192,1.082,.122,2.1)
    for s in (-1,1):
        B(tone,0,29.*s,76.,79.8,1.614,8.41,.182)
        B(tone,39.44*s,0,76.,1.734,57.4,8.426,.24)
        B('case',0,29.*s,80.251,80.98,1.817,.719,.141)
        for x in (-35,35):bolt(x,29.876*s,76.66,.771,1,s)
    for y in (-12.91,0,12.91):B('fold',0,y,76.939,76.34,.381,3.017,.079)
    for x in (-18.71,0,18.71):
        for y in [-19.42,-6.386,6.386,19.42]:B('fold',x,y,76.939,.372,12.28,3.016,.061)
    # Side push handle and rubber grip. The target pocket is on the accessible edge.
    for y in [-21.1,21.1]:
        Z('steel',-39.226,y,83.61,14.968,1.224,13)
        arc('steel',[-39.226,y*.872,91.02],2.716,1.22,n=8,count=10,start=0 if y>0 else 90,end=90 if y>0 else 180)
    Y('steel',-39.226,0,93.716,36.88,1.222,16)
    Y('rubber',-39.226,0,93.716,27.172,1.644,16)
    rng=random.Random(38+i)
    cnt=0
    for j,y in enumerate([-19.42,-6.386,6.386,19.42]):
        for k,x in enumerate([-28.065,-9.355,9.355,28.065]):
            if (j==3 and k==2) or (j==3 and k==3 and i in [1,2,3]) or (j==3 and k==0 and i==2):continue
            if j==2 and k==3 and i==1:continue
            with local([x+rng.uniform(-.31,.31),y+rng.uniform(-.179,.179),75.479],rng.uniform(-1.92,1.92)):
                bracket(rng.choice(['galv','roll','sheet']),4)
            cnt+=1
    id_plate(i*2-1,30.723,68.331,5.6,26.4)
    end()
    record(name,no,lot='L126-%dB'%i,line=i,quantity=cnt,top=[9.355,19.42,75.479],type='formed')
def receiving():
    begin('Infeed','다단 강판 입고 스키드','box','inbound')
    for j,(y,packs) in enumerate([(74,2),(-74,3)]):
        for k in range(packs):
            lift=18.62*k
            skid(0,y,lift,175,118)
            # Each bundle has 24 sheets. Small gaps are only used at the visible sheared edge.
            z=lift+13.645
            B('sheet',0,y,z+2.4,166,110,4.8,.032,9.)
            for t in [-1,1]:
                for edge_n in range(1,24):
                    tint='linecut' if edge_n%4 else 'tool'
                    B(tint,t*83.012,y,z+.2*edge_n,.059,110,.048)
                    B(tint,0,y+t*55.011,z+.2*edge_n,166,.064,.048)
                B('frame',t*47,y,z+4.889,2.96,110.62,.172,.035)
                for s in [-1,1]:
                    B('case',t*47,y+s*55.183,z+2.33,2.96,.366,4.853,.056)
            if k==packs-1:holder(8+j,0,y+55.619,z-1.61,25.11)
    end()
    rows['Flow_Blanks']=dict(report['Infeed'],place=[-231,-1612,0],yaw=0,key='Infeed',type='inbound',quantity=120,lot='R126')
def bake(version):
    # Keep one packed file per station and one instanced material for every ticket.
    from flow_bake import trs,triq,pieces
    start=time.time()
    tri={}
    for label,rec in rows.items():
        d=np.load(cache/(rec['mesh']+'.npz'))
        tri[label]=triq(d['p'],d['q'][d['ids']==0])
    updated=[]
    for k,t in pieces():
        if k=='Blanks' or k in {r.split('_SM_')[0] for r in rows}:continue
        if version!='A':
            if k=='Parts':t=t[t[:,:,2].max(1)<5]
            if k=='PressFan':t=t+np.asarray([-208,42,0],'f')
        updated.append(t)
    for label,t in tri.items():
        data=rows[label]
        updated.append(trs(t,dict(yaw=data['yaw'],xyz=data['place'])))
    np.save(cache/'stock-world.npy',np.vstack(updated))
    for label,row in rows.items():
        d=np.load(cache/(row['mesh']+'.npz'));p=d['p'];q=d['q'];a=d['a'];ids=d['ids']
        scene=geom(tri[label])
        v=p[q]
        face=np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0])
        face/=np.maximum(1.e-8,np.linalg.norm(face,axis=1,keepdims=True))
        n=np.zeros_like(p)
        np.add.at(n,q,face[:,None,:])
        n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1,keepdims=True))
        ctr=np.zeros_like(p);counts=np.zeros(len(p),'f')
        np.add.at(ctr,q,v.mean(1)[:,None,:])
        np.add.at(counts,q,1.)
        dr=ctr/np.maximum(counts[:,None],1.)-p
        startpts=p+.021*n+dr*.108/np.maximum(.321,np.linalg.norm(dr,axis=1,keepdims=True))
        total=np.zeros(len(p),'f');occ=total.copy()
        for j in range(48):
            z=(j+.5)/24.-1;theta=2.39996*j;r=math.sqrt(1-z*z)
            ray=np.array([cos(theta)*r,sin(theta)*r,z],'f')
            w=(n@ray).clip(0,1)*(.47+max(0,z+.18*ray[1]))
            sel=np.flatnonzero(w>.007)
            if not len(sel):continue
            org=startpts[sel]
            res=query(scene,org,np.broadcast_to(ray,org.shape))
            td=np.where(res['primID']>=0,res['tfar'],1.e4)
            if z<0:td=np.minimum(td,-org[:,2]/z)
            wt=.53*np.exp(-td.clip(0,450)/48.)+.47*np.exp(-td.clip(0,50)/3.1)
            occ[sel]+=wt*w[sel];total[sel]+=w[sel]
        shade=(1.-occ/np.maximum(.001,total)).clip(.062,1.)
        uv0=a[:,:2];uv1=np.stack([a[:,2],1.-shade],1);uv2=np.stack([a[:,3],1.-a[:,4]],1)
        name='SM_UB'+row['key']+version
        np.savez(cache/(name+'_ue.npz'),p=p,q=q[:,::-1],ids=ids,sm=d['sm'],uv0=uv0,uv1=uv1,uv2=uv2)
        row.update(name=name,new_slots=['StockCoat','StockInk'])
        row['bounds']=np.asarray(row['bounds']).round(3).tolist()
        print(label,name,len(q),'t',round(time.time()-start,2),flush=True)
    data=dict(version=version,plate='T_UBTicket'+version,ground='T_UBGround'+version,profile=spec(),sets=rows)
    if version!='A':
        # Recover the floor mats from the combined, shaded first-generation
        # mesh. Old loose totes sat below the added upper shelf on three carts.
        import shutil
        prior=root/'Saved/FlowBackup/stockA'
        prior.mkdir(parents=True,exist_ok=True)
        for path in (out/'models.json',out/'revisions.json',where/'sets.json',root/'Review/verification.json'):
            if not (prior/path.name).exists():shutil.copyfile(path,prior/path.name)
        mods=read(prior/'models.json')
        revisions=read(prior/'revisions.json')
        orig=mods['Parts']['mesh']
        src=np.load(cache/(orig+'_ue.npz'))
        mask=src['p'][src['q']][:,:,2].max(1)<5
        used,indices=np.unique(src['q'][mask],return_inverse=True)
        pack={key:src[key][mask if key in ('sm','ids') else used] for key in src if key!='q'}
        pack['q']=indices.reshape(-1,4).astype('i')
        vert=pack['p']+np.asarray(mods['Parts']['pos'])
        assert len(vert)>0 and 0.<vert[:,2].max()<5.
        np.savez(cache/'SM_WorkMatsD_ue.npz',**pack)
        mods['Parts'].update(title='프레스 작업 매트',bounds=[vert.min(0).tolist(),vert.max(0).tolist()],quads=int(mask.sum()))
        revisions[orig]='SM_WorkMatsD'
        fan=mods['PressFan']
        for fld in ['bounds','pos']:fan[fld]=(np.asarray(fan[fld])+[-208,42,0]).tolist()
        data['aisle']=dict(fan=fan['pos'],mats=revisions[orig])
        write(out/'models.json',mods)
        write(out/'revisions.json',revisions)
    write(where/'sets.json',data)
    print('Wrote',len(rows),'stations',spec(),flush=True)
if __name__=='__main__':
    ver=sys.argv[1] if len(sys.argv)>1 else 'A'
    assert ver.isalnum()
    plates(ver)
    for i,(a,b) in enumerate(zip((23,25,28,31),(24,26,29,32)),1):
        pick_stand(i,a)
        formed(i,b)
    receiving()
    bake(ver)

