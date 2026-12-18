"""Check clearances on the exported quadrilaterals at shop-floor height."""
import numpy as np,cv2,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'Saved/FieldReview/Planning'
OUTPUT.mkdir(exist_ok=True)
cv2.setNumThreads(1)
def read(p):return json.loads(p.read_text('utf-8'))
fmt=np.dtype([('p','<f4',3),('n','i1',4),('uv','<f4',2),('a','<f2',6)])
def plan(label,site,limits,res=.155,floor=0):
    X,Y,U,V=limits
    w,h=round((U-X)*res),round((V-Y)*res)
    buf=np.full((h,w,3),224,np.uint8)
    title=ROOT/'Content/FieldData'/site
    db=read(title.with_suffix('.json'))
    def uv(p):return np.rint((np.asarray(p)[...,:2]-[X,Y])*res).astype('i')
    pp=[]
    with title.with_suffix('.sfmesh').open('rb') as stream:
        for e in db['meshes']:
            x,y,z=e['center'];a,b,c=e['extent']
            if x+a<X or x-a>U or y+b<Y or y-b>V or z-c>floor+226 or z+c<floor:continue
            if 'HMI ' in e['key']:continue
            stream.seek(e['offset'])
            for i in range(struct.unpack('<i',stream.read(4))[0]):
                k,n=struct.unpack('<ii',stream.read(8));p=np.fromfile(stream,dtype=fmt,count=n).reshape(-1,4)
                q=p['p']+e['at']
                lo=q[:,:,2].min(1);hi=q[:,:,2].max(1)
                vals=(lo<=floor+226)&(hi>=floor-1)&(q[:,:,0].max(1)>=X)&(q[:,:,0].min(1)<U)&(q[:,:,1].max(1)>=Y)&(q[:,:,1].min(1)<V)
                if not any(vals):continue
                color=(np.clip(p[vals,0]['a'][:,:3].astype('f'),0,1)**.5*237).astype(int)[:,::-1]
                pp.extend(zip(hi[vals].clip(0,227+floor),uv(q[vals]),color.tolist()))
    pp.sort(key=lambda v:v[0])
    for _,poly,c in pp:cv2.fillConvexPoly(buf,poly,c)
    def cross(x,y,c):
        cv2.drawMarker(buf,uv([x,y]),c,cv2.MARKER_CROSS,14,2)
    def txt(s,x,y):
        for r,c in [(3,(27,25,16)),(1,(237,237,239))]:
            cv2.putText(buf,str(s),(int(x),int(y)),cv2.FONT_HERSHEY_DUPLEX,.36,c,r,cv2.LINE_AA)
    cp=buf.copy()
    step=250 if res>=.197 else 500
    for x in np.arange(X,U,step):
        u,v=uv([x,Y])
        cv2.line(cp,(u,0),(u,h),(186,206,218),1)
    for y in np.arange(Y,V,step):
        u,v=uv([X,y])
        cv2.line(cp,(0,v),(w,v),(186,206,218),1)
    buf=cv2.addWeighted(buf,.59,cp,.41,0)
    for x in np.arange(X,U,step):
        u,v=uv([x,Y]);txt(x,u-8,15);txt(x,u-8,h-8)
    for y in np.arange(Y,V,step):
        u,v=uv([X,y]);txt(y,4,v+4);txt(y,w-52,v+4)
    for j in db['stations']:
        n=j['number']
        for q,color in [('lead',(215,225,95)),('worker',(31,61,239)),('talk',(14,209,177))]:
            x,y=j[q][:2]
            cross(x,y,color)
        for loc in j.get('muster',[]):cross(*loc[:2],(91,220,83))
        x,y=uv(j['worker'])
        txt('S%02d'%n,x+7,y-8)
    for c in db.get('cells',[]):
        x,y=uv(c['at'])
        txt(c['code'],x+4,y+13)
    for a in db.get('crew',[]):
        if not a.get('story'):cross(*a['at'][:2],(215,155,12))
    cv2.imwrite(str(OUTPUT/(label+'.png')),buf)
def draw(label):
    scope={'A1':(-6000,-12500,5500,-8500),'B2':(-16500,-4000,-9000,2300),'F1':(-16500,-12000,-9000,-4500),
           'F2':(9000,-12000,16500,-4200),'F3':(9000,-4000,16500,2100),
           'P1':(-6500,5500,-1500,10000),'P2':(10000,6000,15000,11000),
           'S1':(-6500,-2000,0,2500),'S2':(2000,-2000,9000,3000),'Q1':(0,-12000,5000,-8500)}
    port=label in ('P1','P2','S1','S2','Q1')
    plan(label,'Port' if port else 'Main',scope[label],.21 if port else .145 if label=='A1' else .156,642 if label=='Q1' else 0)
if __name__=='__main__':
    for k in sys.argv[1:]:draw(k)
