"""Bounded path validation for the UE training game with the default FreePawn collision sphere."""
from flow_layout_check import *
import cv2
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import interp1d
import sys
def compute(readback=None):
    if readback is not None:
        d={k:dict(v,bounds=readback['objects'][v['title']]['bounds']) for k,v in existing(site).items()}
        d.update({k:dict(v,bounds=readback['process'][k]['bounds']) for k,v in read(out/'models.json').items()})
    else:
        d=existing(site);d.update(modules())
    result=active(d)
    if readback and 'shift' in readback:
        for k,row in readback['shift']['fixtures'].items():
            if row['physics']!='none':result['Station_'+k]=solid(row['bounds'])
    for j,y in enumerate(presses):
        # Service posts are included conservatively even when the original detail was visual-only.
        result['switch_'+str(j)]=box(-812,y+65,-755,y+126)
    cut=read(cache/'crossings.json')
    assert cut['Transfer Crown']==0
    hits=check_overlaps(d)
    assert all({a,b}=={'Crown','Transfer'} for a,b,area,q in hits),hits
    paths={}
    def straight(tag,p1,p2,r):
        from shapely.geometry import LineString
        strip=LineString([p1,p2])
        clearance=min((strip.distance(g),k) for k,g in result.items())
        assert clearance[0]>=r,(tag,clearance)
        paths[tag]=dict(points=[p1,p2],min_clearance=round(clearance[0],1),radius_cm=r)
    straight('logistics',[297,-1870],[297,1468],167)
    straight('cross',[-1050,1100],[1050,1100],83)
    straight('press_walk',[-321,1099],[-321,-1180],100)
    straight('die_access',[-906,933],[-906,-1100],74)
    straight('stock_access',[-531,1517],[736,1517],82)
    scale=5
    def cell(p):return (round((p[1]+2000)/scale),round((p[0]+1200)/scale))
    def world(p):return [int(p[1]*scale-1200),int(p[0]*scale-2000)]
    raster=np.zeros((801,481),'uint8')
    raster[17:-17,17:-17]=1
    for item in result.values():
        x0,y0,x1,y1=item.bounds
        i,j=cell([x0,y0]);a,b=cell([x1,y1])
        raster[max(0,i):min(a+1,801),max(0,j):min(b+1,481)]=0
    dist=distance_transform_edt(raster)*scale
    # Use a 40 cm exclusion around solid envelopes, including a margin for the 5 cm grid.
    open_area=dist>=40
    entry=cell(site['entry'])
    assert open_area[entry]
    queue=deque([entry]);prev={entry:None}
    targets={cell(p):k for k,p in site['checks'].items()}
    while queue:
        pos=queue.popleft();i,j=pos
        if pos in targets:
            k=targets[pos]
            route=[pos]
            while prev[route[-1]] is not None:route.append(prev[route[-1]])
            route.reverse()
            # Compress only axis-aligned straight sections, so no corners can be cut.
            pts=[world(route[0])]
            for a,b,c in zip(route,route[1:],route[2:]):
                if a[0]!=c[0] and a[1]!=c[1]:pts.append(world(b))
            pts.append(world(route[-1]))
            paths[k]=dict(points=pts,radius_cm=35,min_clearance=float(min(dist[p] for p in route)),length_m=round((len(route)-1)*scale/100,2))
        for q in ((i-1,j),(i,j-1),(i,j+1),(i+1,j)):
            if open_area[q] and q not in prev:
                prev[q]=pos;queue.append(q)
    missing=set(site['checks'])-paths.keys()
    assert not missing,missing
    assert paths['lesson']['length_m']<15.
    summary=dict(map_source='saved UE level' if readback else 'design',step_cm=scale,paths=paths,overlap_tests=hits,
      connected_mesh_crossings=cut['Transfer Crown'],objects=len(d),new_count=len(modules()),
      moved=sum(a!=b for a,b in zip(source['actors'],site['actors'])),sweep_profile='UE sphere 35 cm at three heights')
    write((root/'Review/routes.json') if readback else (out/'probes.json'),summary)
    print(len(paths),'routes',sum(len(r['points'])-1 for r in paths.values()),'segments')
    for k,p in paths.items():print(k,p.get('length_m','straight'),p['min_clearance'])
if __name__=='__main__':
    compute(read(root/'Review/verification.json') if '--live' in sys.argv else None)

