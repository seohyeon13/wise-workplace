"""AS-03 fixture indexing and QC-01 pen work, in the shift's common space."""
import numpy as np
from crew_timing import (ts, gate, ramp, mix, rot, mult, mat3, hands, zeros, arr,
                          series, trajectory)
from scipy.spatial.transform import Rotation

STARTS=(.33,16.245,31.43,46.71,61.23,77.126,92.18,107.106)
AXIS=arr(751.864,556.25,92.90)
SOCKETS=(-5.325,5.325)
TIGHT=98.96
TRAVEL=1.08
TURNS=4.
DRIVE=((3.934,5.302),(7.612,8.976))
DOCK=arr(735.,590.9,92.206)
BRACE=arr(724.66,534.8,109.28)
LOGS=((12.133,20.356),(67.747,78.584),(94.83,103.223))
PAGE_Z=96.71
PEN_HOME=arr(723.35,923.34,98.29)
COLUMNS=(902.48,906.58,910.68)
ROWS=(729.86,723.84,717.82)
PEN_GRIP=arr(-9.59958,6.71509,6.86930)
PEN_AXIS=arr(-.42384,-.09738,1.)
PEN_AXIS/=np.linalg.norm(PEN_AXIS)
RIGHT_PEN=rot(-12.40781)@rot(4.43607,1)@rot(54.64369,0)@rot(-90.,1)
tip_rotation=Rotation.align_vectors(PEN_AXIS[None,:],arr(0.,0.,1.)[None,:])[0].as_matrix()

def fixed_hand(c,v,s,xyz,frame,weight,pose):
    q=c.hand(v,s,xyz,weight,tag=pose)
    q.orient=v.rot.transpose(0,2,1)@frame
    return q

def hold_vertical(c,v,s,midpoint,amount,heading,key):
    # Mirror the closed grip about the shaft. The tool body and the hand turn
    # together. The chuck and socket keep their own independent spindle angle.
    twist=mat3(zeros(0)+heading)
    pos=midpoint+mult(twist,arr(-7.27,s*5.08,0.)*(v.style.height/.958))
    return fixed_hand(c,v,s,pos,twist@rot(-86.,1),amount,key)

def assemble(c,v):
    loc=series(DOCK)
    body=zeros(0);spindle=zeros(0);dial=zeros(0)
    screws={}
    for n in range(2):
        for k in range(2):
            screws[n,k]=[zeros(n),zeros(0)]
    for i,a in enumerate(STARTS):
        t=ts-a
        station=i%2
        grip=gate(t,.057,1.022,11.22,12.29)
        loaded=gate(t,3.66,4.12,5.18,5.63)+gate(t,7.35,7.81,8.86,9.31)
        lean=gate(t,.31,1.,1.54,2.47)+gate(t,9.49,10.73,11.34,12.17)
        across=gate(t,2.01,3.61,5.86,7.35)
        c.busy(v,grip,21.+3.2*across+1.83*loaded,2.72+1.6*loaded,
               22.+2.9*loaded,19.*lean-6.1*across,4.76*lean-5.61*across)
        # Rest the free hand on a fixed brace, clear of the moving nest.
        brace=gate(t,.54,1.94,9.373,10.64)
        hold_vertical(c,v,-1,BRACE,brace,13.9,'brace')
        points=[]
        for k,(b,e) in enumerate(DRIVE):
            turn=ramp(t,b,e)
            spindle+=turn*360.*TURNS
            screws[station,k][0]+=turn
            screws[station,k][1]+=turn
            # The previous unit reaches the covered, rear exchange station.
            screws[1-station,k][0]-=ramp(t,.78,1.69)
            points.append(arr(AXIS[0]-12.,AXIS[1]+SOCKETS[k],TIGHT+TRAVEL))
        p,q=points
        stored=DOCK+arr(0,0,13.7)
        high=arr(733.7,577.3,110.3)
        seated=arr(0.,0.,TRAVEL)
        knots=[(0,DOCK),(1.08,DOCK),(1.86,stored),(2.58,high),
            (3.26,p+arr(0,0,4.21)),(3.78,p),(DRIVE[0][0],p),
            (DRIVE[0][1],p-seated),(5.443,p-seated),
            (6.174,p+arr(0.,0.,6.34)),(6.984,q+arr(0,0,5.11)),
            (7.48,q),(DRIVE[1][0],q),(DRIVE[1][1],q-seated),
            (9.104,q-seated),(9.742,high),(10.356,stored),(11.11,DOCK)]
        track=trajectory([(a+stamp,pos) for stamp,pos in knots])
        loc[t>=0]=track[t>=0]
        yaw=(10.5*lean-8.65*across-5.8*grip-1.7*loaded+.45*loaded*np.sin(ts*17.))
        body+=yaw
        hold_vertical(c,v,1,track+arr(0,0,19.481),grip,yaw,'driver')
        dial+=180.*ramp(t,11.448,12.796)
    c.prop('driver',loc,body)
    c.prop('driverBit',loc,spindle)
    c.prop('dial',AXIS,dial)
    for n,ch in enumerate('AB'):
        angle=dial+n*180.
        turn=mat3(angle)
        center=AXIS+mult(turn,arr(-12.,0.,0.))
        c.prop('module'+ch,center,angle)
        for k,dy in enumerate(SOCKETS):
            sunk,turns=screws[n,k]
            assert sunk.min()>-.0001 and sunk.max()<1.0001
            pos=center+mult(turn,arr(0.,dy,0.))
            pos[:,2]=TIGHT+TRAVEL*(1.-sunk)
            c.prop('stud'+ch+str(k+1),pos,angle+turns*360.*TURNS)

def check_points(row,col):
    a,b=LOGS[row]
    # Each form row has three cells. The same landmarks are passed to the
    # material that reveals ink behind the moving point.
    duration=(b-a-3.62)/3.
    t=a+1.94+col*duration
    x,y=ROWS[row],COLUMNS[col]
    return [(t,x+.11,y-.911),(t+.229*duration,x-.649,y-.254),
            (t+.69*duration,x+.749,y+.923)]

def flat_hand(c,v,location,amount,yaw=0.):
    angle=rot(yaw)@rot(5.,1)@rot(-90.,0)@rot(-90.,1)
    # Put the pads on the same plane as the writing surface.
    tips=hands.hand_frames(-1,[('steady',1.)],1)
    rel=min((angle@tips[f[0]+'Tip'][0][0])[2]-.94*f[4] for f in hands.fingers)
    target=series(location)
    target[:,2]+=-rel*v.style.height+.035
    fixed_hand(c,v,-1,target,angle,amount,'steady')

def inspect(c,v):
    pen=series(PEN_HOME)
    twist=zeros(0)
    for row,(a,b) in enumerate(LOGS):
        grip=gate(ts,a,a+.926,b-.92,b)
        steady=gate(ts,a+.29,a+1.56,b-1.40,b-.368)
        flat_hand(c,v,[706.18,892.24,PAGE_Z],steady,9.)
        way=[(a,PEN_HOME),(a+1.,PEN_HOME),(a+1.36,PEN_HOME+arr(0,0,4.67))]
        for j in range(3):
            pts=check_points(row,j)
            t,x,y=pts[0]
            way.append((t-.162,arr(x,y,PAGE_Z+1.26)))
            for t,x,y in pts:way.append((t,arr(x,y,PAGE_Z+.007)))
            way.append((t+.126,arr(x,y,PAGE_Z+.946)))
        way+=[(b-1.405,PEN_HOME+arr(0.,0.,4.67)),(b-.992,PEN_HOME)]
        assert all(r[0]<s[0] for r,s in zip(way,way[1:])),way
        path=trajectory(way)
        pen[ts>=a]=path[ts>=a]
        contact=gate(ts,a+1.,a+1.882,b-1.76,b-.99)
        yaw=contact*(2.63*np.sin(ts*4.1)+.418*(path[:,1]-904.))
        twist+=yaw
        # Rotate the tripod grasp around the nib, keeping thumb and index
        # on opposite sides of the marker while the little finger trails.
        r=mat3(yaw)
        wrist=path+mult(r,PEN_GRIP)
        fixed_hand(c,v,1,wrist,r@RIGHT_PEN,grip,'write')
        c.busy(v,grip,21.7+2.46*contact,3.25,24.56,10.-contact*11.,3.24-5.188*contact)
    c.prop('marker',pen).mat=mat3(twist)@tip_rotation
    # Look between the gauge and the terminal, with both hands relaxed
    # until there is an actual object to handle.
    for a,b in [(1.2,7.95),(24.7,33.2),(40.1,43.63),(82.6,89.75),(109.15,115.87)]:
        read=gate(ts,a,a+.942,b-1.128,b)
        screen=gate(ts,a+1.245,a+2.536,b-1.925,b-.58)
        c.busy(v,read,10.5-screen*5.,.637,16.-15.*screen,26.4*screen-3.,4.35*screen)
    # Caliper contact is measured at both sides of the 160 mm channel.
    close=gate(ts,54.614,55.473,56.113,56.857)
    grip=gate(ts,53.973,54.556,56.971,57.619)
    jaw=c.props['caliper']
    jaw.xyz[:,1]=878.7-12.15*close
    hold_vertical(c,v,1,jaw.xyz+arr(-3.42,0.,9.46),grip,-18.*close,'caliper')
    flat_hand(c,v,[704.54,833.64,95.31],gate(ts,53.825,54.61,56.98,57.7),-16.)
    c.busy(v,grip,21.83,2.7,23.3,15.-12.7*close,3.6-2.71*close)
    c.busy(v,gate(ts,57.216,57.631,57.888,58.21),8.4,.235,2.44,28.37,7.)
