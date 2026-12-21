"""Bake walkable cells for the connected campus and source districts from the very same collision
boxes, plant geometry and tagged equipment as the Windows game.

Only a single floor is selected per XY. On overlapping conveyors and upper
platforms, the surveyed pedestrian deck wins. Ramp intersections are blended
at their actual foot and head, never connected by straight air paths.
"""
from pathlib import Path
import json, math, struct
import numpy as np
import cv2

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'Content/FieldData'
ART=ROOT/'Saved/FlowData/Campus'
DEBUG=ROOT/'Saved/FieldReview/Routing'
DEBUG.mkdir(parents=True,exist_ok=True)
read=lambda p:json.loads(p.read_text('utf8'))
CELL=20
PAD=42.
cv2.setNumThreads(2)
def uv(a):
    return np.rint((np.asarray(a)[...,:2]-origin)/CELL).astype('i')
def frame(yaw):
    a=math.radians(yaw)
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,s],[-s,c]])
def box(x,y,w,h,yaw=0):
    return uv((np.array([[-1.,-1],[1,-1],[1,1],[-1,1]])*[w*.5,h*.5])@frame(yaw)+[x,y])
def wall(grid,x0,y0,x1,y1):
    cv2.rectangle(grid,uv((x0,y0)),uv((x1,y1)),1,-1)
def on_floor(r):
    x,y,z,w,d,h,yaw,pitch,roll=r[:9]
    roof=z+h*.5
    if pitch and h<40 and not r[-1]&2:
        return 2
    if z<0 and -2<=roof<=2:return 1
    if r[-1]&2:return 0
    if r[-1]&8:return 1
    if abs(roof-642)<1 and z>495 and min(abs(y+10850),abs(y+35650))<50:return 1
    if (x,y) in [(15110.,-4739.),(11009.,-1519.),(11710.,-4739.),(7609.,-1519.)]:return 1
    return 0
def campus(grid):
    # Apply the site rotations and nonuniform scaling before taking a horizontal
    # slice through the original campus. The opening leaves slide out of the way.
    site=read(ROOT/'SourceArt/Press/Campus/site.json')
    omit={k.removeprefix('Campus_') for k in district['disable']}
    for r in site['access'].values():omit.update((r['left'],r['right']))
    for k,r in site['objects'].items():
        # The park exports the ground pad and the tall planted hedges as
        # one blocking floor mesh. Test each triangle against the walker's
        # height, including raised obstacles embedded in walkable floors.
        if k in omit or r['physics'] not in ('solid','floor'):continue
        with np.load(ART/(r['mesh']+'.npz')) as m:
            p=m['p']*r['scale']
            p[:,:2]=p[:,:2]@frame(r['yaw'])
            p+=r['at']
            q=m['q']
        z=p[q,2]
        picked=q[(z.min(1)<177)&(z.max(1)>(26. if r['physics']=='floor' else 19.))]
        for poly in uv(p)[picked]:
            cv2.fillConvexPoly(grid,poly,1)
    # Include the interior presses, parts racks and fenced material feeders.
    press=read(ROOT/'Review/verification.json')
    for kind in ('objects','process'):
        for k,r in press[kind].items():
            if k=='Factory_Hall' or not isinstance(r,dict) or r.get('profile')!='BlockAll':continue
            (xa,ya,za),(xb,yb,zb)=r['bounds']
            if zb>20 and za<177:
                wall(grid,xa,ya,xb,yb)
    # The triage stand projects into the edge of the east approach.
    triage = press['shift']['fixtures']['Triage']
    (xa,ya,_),(xb,yb,_) = triage['bounds']
    wall(grid,xa,ya,xb,yb)
    # The actual shipping portal is offset 3 m east of the hall centre.
    # Protect its jambs and bollards, and stop the route at the pedestrian
    # gallery fence. See dock_hall.py and Review/dock-passage.json.
    wall(grid,-1215,-3515,1215,-2247)
    for a,b in ((-1215,124),(476,1215)):wall(grid,a,-2066,b,-1906)
    for x in (-1202,1202):wall(grid,x-14,-2320,x+14,-1960)
    # The safety gatehouse and entrance doors are swung/translated by E.
    # Keep jambs and door tracks. Remove only the clear aperture.
    for d in site['access'].values():
        if d['left'] in {k.removeprefix('Campus_') for k in district['disable']}:continue
        x,y,_=d['at']
        cv2.fillConvexPoly(grid,box(x,y,125.,d['clearance']*2-3,d['yaw']),0)
def surface_levels(grid,levels):
    # Floors and real ship geometry. No route crosses a drydock or open water.
    slabs=[r for r in district['boxes'] if on_floor(r)==1]
    ramps=[r for r in district['boxes'] if on_floor(r)==2]
    for r in slabs:
        x,y,z,w,d,h,yaw=r[:7]
        cv2.fillConvexPoly(levels,box(x,y,w,d,yaw),int(round(max(z+.5*h,0.))))
    for r in ramps:
        x,y,z,w,d,h,yaw,pitch=r[:8]
        pitch=math.radians(pitch)
        m=box(x,y,w*math.cos(pitch)+CELL,d,yaw)
        edge=np.zeros_like(grid);cv2.fillConvexPoly(edge,m,1)
        v,u=np.nonzero(edge)
        dx=np.stack([origin[0]+CELL*u-x,origin[1]+CELL*v-y],1)@frame(yaw)[0]
        top=z+h*.5/math.cos(pitch)+dx*math.tan(pitch)
        levels[v,u]=np.maximum(np.rint(top),levels[v,u])
    for r in district['boxes']:
        if on_floor(r) or r[-1]&4:continue
        # Temporary workers occupy their station only until the conversation.
        # Keep UE collision for the approach. Do not permanently seal the floor
        # under the operator after a verified evacuation.
        if r[10:12]==[256,128] and r[3:6]==[40,36,164]:continue
        x,y,z,w,d,h,yaw,pitch,roll=r[:9]
        # Top and bottom of a sloping guardrail vary along the pitch axis.
        a=math.radians(pitch)
        # Include the ends of inclined railings, not just their centreline.
        m=box(x,y,w*math.cos(a)+h*abs(math.sin(a)),d,yaw)
        u,v,dx,dy=cv2.boundingRect(m)
        lo,hi=max(0,u),min(u+dx,width)
        bot,top=max(0,v),min(v+dy,height)
        if lo>=hi or bot>=top:continue
        patch=levels[bot:top,lo:hi]
        zref=z
        if a:
            forward=frame(yaw)[0]
            zref=z+((origin[0]+CELL*np.arange(lo,hi)-x)*forward[0]+(origin[1]+CELL*np.arange(bot,top)[:,None]-y)*forward[1])*math.tan(a)
        use=(patch+177.>zref-h*.5)&(patch+(11. if r[-1]&2 else 26.)<zref+h*.5)
        if not np.any(use):continue
        cov=np.zeros_like(patch,dtype='uint8')
        cv2.fillConvexPoly(cov,(m-[lo,bot]).astype('i'),1)
        grid[bot:top,lo:hi][use]=np.maximum(grid[bot:top,lo:hi][use],cov[use])
    grid[levels<-9]=1
    grid[[0,-1],:]=1;grid[:,[0,-1]]=1
    # Hard drops do not connect at the edges. The gangway and all stairs
    # already have a continuous, sloped collision surface.
    for axis in [0,1]:
        diff=np.abs(np.diff(levels,axis=axis))>26
        if not axis:
            grid[1:][diff]=1;grid[:-1][diff]=1
        else:
            grid[:,1:][diff]=1;grid[:,:-1][diff]=1
def connected_paint(site, walkable):
    """Mark only the gate-connected, walkable interior of actual floor paint."""
    from field_walkways import footprint
    surface = np.zeros_like(walkable, dtype='uint8')
    mill = site['zones'][1]['at']
    repair = [mill[0]-11602, mill[1]+653]
    for a, b, width in site['paths']:
        if a == repair or (a[0] != b[0] and a[1] != b[1]):
            continue  # S03 movable stripe and the sloping ship gangway
        x, y, u, v = footprint((a, b, width))
        left, top = np.ceil((np.array([x,y])-origin)/CELL).astype(int)
        right, bottom = np.floor((np.array([u,v])-origin)/CELL).astype(int)
        surface[max(0,top):bottom+1, max(0,left):right+1] = 1
    # Inset the union, not each strip, so adjoining ends stay connected.
    inner = cv2.erode(surface, np.ones((3,3),'uint8'))
    # A grid cell straddling a jamb is wider than the usable opening.
    # Preserve a straight path down the middle of each sliding door.
    for door in site['doors']+site['entryNames']:
        x, y = uv(door['at'])
        yy, xx = np.mgrid[-5:6,-5:6]
        angle = math.radians(door['yaw'])
        sideways = xx*math.sin(angle)-yy*math.cos(angle)
        width = .5 if door['index'] in (1,2) else 1.5
        inner[y-5:y+6,x-5:x+6][np.abs(sideways)>width] = 0
    _, labels = cv2.connectedComponents(inner & walkable, connectivity=4)
    x, y = uv(site['gate'])
    assert labels[y,x], 'The gate must be on the walkway'
    return labels == labels[y,x]


def bake(name):
    global district,origin,width,height
    district=read(FOLDER/(name+'.json'))
    l,t,r,b=district['extent']
    origin=np.asarray([l,t])
    width=math.ceil((r-l)/CELL)+1;height=math.ceil((b-t)/CELL)+1
    walls=np.zeros((height,width),'uint8')
    levels=np.full_like(walls,-1000 if name!='Main' else 0,dtype='int16')
    if name!='Port':campus(walls)
    surface_levels(walls,levels)
    lane=np.full_like(walls,1)
    for a,b,w in district['paths']:
        cv2.line(lane,uv(a),uv(b),0,max(1,round((min(w,202)-58)/CELL)))
    for d in district['doors']+district.get('entryNames',[]):
        x,y,_=d['at']
        cv2.fillConvexPoly(lane,box(x,y,331.,31.,d['yaw']),0)
    clearance=cv2.distanceTransform(1-walls,cv2.DIST_L2,5)*CELL
    preference=cv2.distanceTransform(lane,cv2.DIST_L2,5)*CELL
    cost=np.rint(10.+np.clip(preference/36.,0.,3.3)+np.clip((119.-clearance)/14.,0.,6.)).astype('uint8')
    # On the connected site the long outdoor corridors have a faster pace.
    # Moving through a workshop is slower, even if it cuts a corner on the map.
    if district.get('travelLanes'):
        outdoor=np.zeros_like(walls)
        for x0,y0,x1,y1 in district['travelLanes']:
            # Same half-open edges as TravelRect::Contains in Sprint.inl.
            lo=np.ceil((np.array([x0,y0])-origin)/CELL).astype(int)
            hi=np.ceil((np.array([x1,y1])-origin)/CELL).astype(int)
            outdoor[lo[1]:hi[1],lo[0]:hi[0]]=1
        cost[outdoor==0]+=3
        # A sliding door takes about 1.4 s to open. Spread that delay over
        # its threshold so a through route prefers the outdoor walkway.
        # Doorways still provide access to their own rooms. Open bays and
        # the two new pedestrian passages have no door actor or surcharge.
        for door in district['doors']+district.get('entryNames',[]):
            x,y,_=door['at']
            u,v=uv((x,y))
            x1,x2=max(0,u-8),min(width,u+9)
            y1,y2=max(0,v-8),min(height,v+9)
            yy,xx=np.mgrid[y1:y2,x1:x2]
            dx=xx*CELL+origin[0]-x
            dy=yy*CELL+origin[1]-y
            a=math.radians(door['yaw'])
            forward=dx*math.cos(a)+dy*math.sin(a)
            sideways=dx*math.sin(a)-dy*math.cos(a)
            threshold=(np.abs(forward)<46)&(np.abs(sideways)<132)
            cost[y1:y2,x1:x2][threshold]+=38
    cost[clearance<PAD]=0
    # Discard surfaces isolated from the district spawn. Four-connectivity
    # forbids grazing a column through touching diagonal corners.
    n,regions=cv2.connectedComponents((cost>0).astype('uint8'),connectivity=4)
    x,y=uv(district['gate'])
    start=regions[y,x]
    assert start>0,(name,'gate',x,y)
    attached=(regions==start)
    cost[~attached]=0
    levels8=(np.clip(levels,0,763)/3.).round().astype('uint8')
    picture=np.zeros((*walls.shape,3),'uint8')
    picture[~attached]=(39,64,100)
    picture[walls>0]=(19,26,32)
    shades=np.minimum(cost,22)
    for i in range(10,23):picture[shades==i]=(203-(i-10)*10,200-(i-10)*8,192-(i-10)*7)
    picture[(cost>0)&(levels>10)]=(207,167,74)
    picture[(cost>0)&(lane==0)]=(121,201,154)
    # Validate the three physical interaction positions, the two public gates,
    # every quick-travel anchor and navigation inside the press hall.
    def point(tag,q,reach=89,critical=True):
        u,v=uv(q)
        span=max(1,math.ceil(reach/CELL))
        b,t=max(0,v-span),min(height,v+span+1)
        a,h=max(0,u-span),min(width,u+span+1)
        allowed=attached[b:t,a:h]&(abs(levels[b:t,a:h]-q[2])<39)
        ys,xs=np.nonzero(allowed)
        d=np.hypot((xs+a)*CELL+origin[0]-q[0],(ys+b)*CELL+origin[1]-q[1])
        closest=int(d.min()) if len(d) else 999
        ok=closest<=reach
        if not ok:print('miss',tag,q,regions[v,u],levels[v,u],round(float(clearance[v,u])),closest)
        if tag.startswith(('talk','entrance','door')):
            good=(57,56,250) if not ok else (240,150,16) if tag.startswith('door') else (100,43,30)
            cv2.circle(picture,(u,v),6,good,-1)
            cv2.putText(picture,tag.removeprefix('talk'),(u-10,v-9),cv2.FONT_HERSHEY_SIMPLEX,.44,good,1,cv2.LINE_AA)
        return ok or not critical
    checks=[]
    for k,r in district['anchors'].items():checks.append(point(k,r['at'],132))
    for code,r in district['entries'].items():checks.append(point('entrance'+code,r['at'],71))
    for s in district['stations']:
        if 'arrival' in s:
            checks.append(point('arrival'+str(s['number']),s['arrival']['at'],54))
            checks.append(point('approach'+str(s['number']),s['arrival']['approach']['at'],55))
        for k in ['talk','report']:checks.append(point(k+str(s['number']),s[k],48))
        for extra in s.get('also',[]):checks.append(point('talk'+str(s['number'])+'b',extra['talk'],44))
        for slot in s.get('objects',[]):
            checks.append(point('use '+str(s['number'])+' '+slot['label'],slot['stand'],34))
    for d in district['doors']+district.get('entryNames',[]):
        name2='door'+str(d['index'])
        if d['caption'].startswith('CO₂'):
            # S24: do not guide a trainee into the restricted CO2 space.
            u,v=uv(d['at'])
            x,y,z=d['at']
            checks.append(not attached[v,u] and point('door10-outside',[x,y+168,z],81))
        else:checks.append(point(name2,d['at'],81))
    cv2.imwrite(str(DEBUG/(name+'.png')),picture)
    np.savez(DEBUG/(name+'.npz'),walls=walls,cost=cost,level=levels,regions=regions,origin=origin)
    print(name,width,height,'components',n,'walkable',int(attached.sum()),'reachability',sum(checks),'/',len(checks))
    if not all(checks):return False
    if name == 'Campus':
        # A zero cell remains a wall. Bits 0–6 retain the clearance/door cost.
        assert cost.max() < 128
        cost[connected_paint(district, cost > 0)] |= 128
    with (FOLDER/(name+'.walk')).open('wb') as f:
        f.write(struct.pack('<4siiiii',b'WALK',width,height,*origin,CELL))
        f.write(cost.tobytes())
        f.write(levels8.tobytes())
    # The inset map needs the new collision mask, not the previous bake.
    if name != 'Campus':
        from field_plan import draw_chart
        draw_chart(district)
    return True
if __name__=='__main__':
    import sys
    ok=[bake(name) for name in (sys.argv[1:] or ('Main','Port'))]
    if not all(ok):raise SystemExit(1)
