"""Plan the painted floor from the same centimetre datum as the machinery."""
from flow_layout import *
import numpy as np
def quad(color,p):
    faces.append((color,p))
def line(x,y,x2,y2,w=7,c=0):
    a=np.array([x,y]);b=np.array([x2,y2]);v=b-a
    side=np.array([v[1],-v[0]])*(.5*w/np.linalg.norm(v))
    quad(c,[a+side,b+side,b-side,a-side])
def border(x,y,w,d,lw=6,c=0,corner=0):
    for s in [-1,1]:
        a=x+s*w/2;b=y+s*d/2
        if not corner:
            line(x-w*.5-lw/2,b,x+w*.5+lw/2,b,lw,c)
            line(a,y-d*.5+lw/2,a,y+d*.5-lw/2,lw,c)
        else:
            for t in [-1,1]:
                g=x+t*w/2
                line(g+t*lw*.5,b,g-corner*t,b,lw,c)
                line(g,b-s*lw*.5,g,b-corner*s,lw,c)
def arrow(x,y,t=1):
    line(x,y-53*t,x,y+16*t,18,1)
    line(x-34,y+7*t,x+4,y+49*t,16,1)
    line(x+34,y+7*t,x-4,y+49*t,16,1)
def hatching(x,y,w,h):
    border(x,y,w,h,6,0)
    for off in range(-int(h/2+w/2)+26,int(h/2+w/2),38):
        a=max(-w/2+3,-h/2-off+3);b=min(w/2-3,h/2-off-3)
        if b-a>12:line(x+a,y+a+off,x+b,y+b+off,7,0)
def create():
    global faces
    faces=[]
    # Truck route runs directly up to the shutter. A west foot aisle serves the two press rows.
    for x in [117,475]:
        for a,b in [(-1910,-1230),(-1160,64),(205,973),(1220,1405)]:
            line(x,a,x,b,9)
    for y in [-1520,-597,608]:
        arrow(218,y,1);arrow(373,y,-1)
    for y in range(-1870,924,135):
        if -1240<y<-1150 or -25<y<218:continue
        line(296,y,296,y+59,4.82,1)
    for x in [-411,-184]:
        for a,b in [(-1137,61),(205,899)]:
            line(x,a,x,b,7.7)
    for x in [-392,-200]:
        for y in [-1124,884]:line(x,y,x+(20 if x<-310 else -20),y,7,0)
    # Crossings are broken out of both aisle edges.
    for y in [1098,135]:
        for s in [-1,1]:
            for x1,x2 in ([(-1124,107),(483,1124)] if y>500 else [(-411,104),(483,626)]):
                line(x1,y+s*(110 if y>500 else 67),x2,y+s*(110 if y>500 else 67),7)
        for x in range(143,469,47):line(x,y-(76 if y>500 else 51),x,y+(76 if y>500 else 51),20,1)
    for x in [-1070,1070]:hatching(x,1700,173,156)
    border(-675,1515,191,256,6)
    border(-850,-1470,125,219,6)
    border(578,-1538,119,214,6)
    border(-575,-1563,406,205,7)
    border(-232,-1612,220,310,7,0,57)
    border(849,-1620,283,293,7)
    line(848,-1764,848,-1478,4.2,1)
    border(784,-1280,156,147,5,1,42)
    border(-44,-31,86,104,5,1,22)
    border(-38,771,89,112,5,1,22)
    for y in presses:
        border(-610,y+28,336,444,6,1,57)
    for y in benches:border(758,y,257,438,5.6,1,44)
    line(-729,1736,729,1736,7)
    for x in range(-3,3):
        a=145.5+x*291;line(a,1733,a,1637,6)
    line(-961,-1141,-961,624,7)
    line(967,-561,967,611,6)
    # Use two sections only. Weld same-height overlaps geometrically before export.
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    import shapely
    groups=[]
    for key in (0,1):
        merged=unary_union([Polygon(q) for mat,q in faces if mat==key])
        assert merged.is_valid
        groups.append(merged)
    groups[1]=groups[1].difference(groups[0])
    from shapely.geometry.polygon import orient
    tr=[];ids=[]
    for k,m in enumerate(groups):
        for shape in m.geoms:
            for triangle in shapely.constrained_delaunay_triangles(shape).geoms:
                tr.append(list(orient(triangle,sign=-1).exterior.coords)[:3]);ids.append(k)
    p=np.dstack((np.array(tr,'f'),np.full((len(tr),3),.19,'f')))
    np.savez(cache/'SM_FlowMark.npz',p=p.reshape(-1,3),q=np.arange(len(tr)*3,dtype='i').reshape(-1,3),ids=np.array(ids,'i'))
    write(out/'marks.json',dict(name='SM_FlowMark',bounds=[p.min((0,1)).tolist(),p.max((0,1)).tolist()],new_slots=['Line_Amber','Line_White']))
    print('Road paint',len(tr),'triangles')
if __name__=='__main__':create()

