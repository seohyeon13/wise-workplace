"""Returnable steel packaging and sewn deformations in filled bulk bags."""
from field_kit import *
import math

def closed_drum():
    # Position is also used by the cutter and the gas measurement line.
    with local((-54.,23.,95.)):
        blue=(.016,.089,.239,.346,.34)
        roll=(.019,.112,.293,.38,.274)
        rim=(.027,.113,.257,.479,.303)
        top=(.033,.082,.156,.421,.384)
        heights=[(.19,53.),(.35,54.),(.73,55.),(1.68,55.13),(2.3,54.73),(2.96,54.06),
                 (4.5,54.),(6.7,54.),(7.12,53.66),(7.61,54.),(8.,54.)]
        for z in [43.5,87.5]:
            heights.extend([(z-5.6,54.),(z-4.,54.08),(z-2.71,54.58),
                            (z-1.64,55.51),(z-.67,55.93),(z+.67,55.92),
                            (z+1.49,55.6),(z+3.,54.39),(z+4.67,54.)])
        heights.extend([(122.,54.),(122.5,53.65),(123.,54.),(129.,54.),(129.87,54.13),
                        (130.6,55.),(131.34,55.19),(132.33,55.),(132.84,54.42),
                        (133.,53.57),(132.76,52.56),(131.92,51.94),(129.,51.09),
                        (128.68,50.),(128.32,48.44),(128.53,47.69),(129.,47.02),(129.42,46.11)])
        angle=np.linspace(0.,2.*math.pi,73)[None,:]
        h,r=np.array(heights).T
        def skin_section(i,j,m):
            cs,sn=np.cos(angle),np.sin(angle)
            p=np.stack([cs*r[i:j,None],sn*r[i:j,None],np.zeros_like(cs)+h[i:j,None]],axis=-1)
            g.skin(m,p,True)
        last=0
        for k,mat in ((6,rim),(10,blue),(17,roll),(19,blue),(26,roll),(32,blue),(39,rim),(len(h),top)):
            skin_section(last,k,mat)
            last=k-1
        Z(top,0.,0.,128.95,.947,46.16,72)
        Z('iron',0.,0.,.12,.31,53.,48)
        # Raised double seam and the two hoops, with a bare-steel rub line.
        for z,r in [(1.8,55.18),(43.7,56.01),(87.31,55.991),(131.96,55.14)]:
            Z('steel',0.,0.,z,.187,r,72,cap=False)
        for i in (-1,1):
            with local((0,0,0),41.*i):
                Z(roll,53.67,0,65.6,122.,.57,6)
        # A spent bung beside a recessed fill port. A second cap is still
        # seated. The cavity below the observation opening receives the probe.
        for x,y,r,sealed in [(3.,1.,6.31,False),(-22.,-28.,4.618,True)]:
            Z('ocean',x,y,129.81,.92,r*1.273,20)
            Z('steel',x,y,130.51,1.63,r*1.087,8)
            ring('nickel',(x,y,131.33),r*.82,r*1.03,1.18,2,32)
            if sealed:
                Z('alu',x,y,132.34,1.42,r*.799,20)
                B('slat',x,y,133.11,r*1.32,1.94,.76,.16)
                B('zinc',x,y,133.57,r*1.12,.45,.21)
            else:
                Z('shadow',x,y,131.296,.362,r*.811,28)
                for j in range(3):
                    ring('darkSteel' if j%2 else 'rail',(x,y,131.49+j*.245),r*(.651+j*.047),r*(.727+j*.05),.39,2,32)
                Z('wetSkin',x,y,131.47,.12,r*.697,27)
        Z('zinc',26.,-1.,130.53,2.14,6.03,13)
        ring('dark',(26.,-1.,131.67),4.78,5.03,.43,2,29)
        B('slat',26.,-1.,131.77,8.02,1.32,.86,.18)
        # Original label is offset from the exposed work area. Follow the
        # cylinder so the two ends do not hover or clip through its wall.
        def panel(theta,w,h,z,c,r):
            angles=np.linspace(theta-w/108.,theta+w/108.,max(3,int(w/2.3))+1)
            a=np.stack([r*np.sin(angles),r*np.cos(angles),np.full_like(angles,z)],axis=-1)
            g.skin(c,np.stack([a+[0.,0.,h/2],a-[0.,0.,h/2]]),False)
        panel(-.734,37.6,26.,65.7,'paper',54.19)
        panel(-.734,36.9,5.81,74.27,'slate',54.32)
        panel(-.811,26.4,2.,67.82,'slat',54.41)
        for j in range(21):
            panel(-.98+.0231*j,.293+.198*(j%4),5.41,60.78,'dark',54.49)
        panel(1.074,16.,8.,62.51,'paper',54.14)
        panel(1.074,11.1,1.6,63.46,'rail',54.32)

def sack(x,y,z,tilt=0,c='pvcWhite',full=True):
    # Draw the main panels as a superellipse. Keep the pressure and seam
    # pattern on a bag consistent when the hoist picks up that same bag.
    seed=.179*tilt+.386*len(c)+.231*int(full)
    blue=(.012,.108,.307,.007,.656)
    seam=(.522,.504,.442,.007,.828)
    tag=(.816,.796,.704,.012,.674)
    strip=(.044,.224,.487,.022,.636)
    with local((x,y,z),tilt,1):
        outer=[(0.,4.),(.1,44.3),(.54,49.75),(1.82,52.2),(4.3,54.),
            (7.6,55.1),(12.6,55.6),(16.2,56.),(21.3,56.8),(27.3,57.5),(32.,57.6),
            (43.,58.5),(53.,58.7),(67.,58.8),(74.,58.3),(85.,57.6),(92.8,56.9),(96.,56.4),
            (99.7,55.9),(102.4,55.2),(107.,54.2),(110.1,52.8),(113.2,48.4),(115.4,40.7),
            (117.,32.),(117.63,19.),(118.1,10.),(118.9,1.)]
        h,r=np.array(outer).T
        def panel(a,z,r):
            u,v=np.cos(a),np.sin(a)
            def curve(k):return np.sign(k)*abs(k)**.418
            shape=np.maximum(0.,np.minimum(1.,(z-4.)*.08))*np.clip((118.-z)/15.,0.,1.)
            side=(np.cos(4.*a)**2)
            fold=np.clip(abs(z-52.)/59.,.0,1.)**2
            phase=.483*z+seed+3.1*np.sin(3.*a+.041*z)+.37*np.cos(11.*a)
            ripple=(.8*np.cos(phase)+.49*np.cos(.713*z-seed+6.*a)+.22*np.sin(.17*z+19.*a))
            face=(.61*np.cos(4.*a+.33+seed)+.49*np.sin(9.*a+.014*z)+.286*np.cos(.133*z+7.*a))*shape
            rho=r+face+(.21+.81*fold)*ripple*(.621+.338*side)*np.clip((r-25.)*.061,0.,1.)
            soft=np.clip((z-91.)/18.,0.,1.)*np.clip((r-3.)/26.,0.,1.)
            return np.stack([curve(u)*rho,curve(v)*rho,z+soft*(1.43*np.cos(a*4.+.37)+1.21*np.sin(7.*a+seed))+.43*shape*np.sin(.22*z+a*3.)],axis=-1)
        ring=np.linspace(0.,math.pi*2.,41 if full else 29)[None,:]
        hull=panel(ring,h[:,None],r[:,None])
        surf=palette[c]
        natural=np.array([.763,.726,.624]) if c in ('ivory','sand') else np.array([.777,.785,.763])
        m=tuple(.217*np.array(surf[:3])+.783*natural)+(.006,.814)
        g.skin(m,hull,True)
        f=g.parts[-1][2]
        wash=np.clip(.919+.045*np.sin(3.*ring+.132*h[:,None]+seed)+.028*np.cos(11.*ring-.081*h[:,None]),.81,1.)
        f[:,:3]*=wash.ravel()[:,None]
        Z(seam,0.,0.,117.8,2.11,11.5,20)
        Z(m,0.,0.,120.26,4.2,9.62,17,r2=6.51)
        Z('skyblue',0.,0.,120.43,.72,8.86,21,cap=False)
        Z(m,0.,0.,122.53,1.74,6.51,16,r2=9.23)
        # Flat webbing sewn to two adjacent faces, turning into a smooth
        # inverted U at each lifting eye. Centre matches the four hooks.
        for i in range(4):
            a=(2*i+1)*math.pi*.25
            xdir,ydir=np.sign(math.cos(a)),np.sign(math.sin(a))
            zz=np.array([3.,24.,47.,75.,95.,109.])
            path=panel(a,zz,np.interp(zz,h,r)+.24)
            hose(seam,path,.281,4)
            if not full and ydir<0:continue
            heights=np.array([71.,84.,95.,101.,105.,109.,112.])
            sides=[]
            for sign in (-1,1):
                theta=a+sign*.476
                side=panel(theta,heights,np.interp(heights,h,r)+.561)
                sides.append(side)
            t=np.linspace(0.,np.pi,11)
            centre=np.array([39.*xdir,39.*ydir,125.76])
            arch=(sides[0][-1:]+sides[1][-1:])*.5+np.cos(t[:,None])*(sides[0][-1:]-sides[1][-1:])*.5
            arch+=np.sin(t[:,None])*(centre-(sides[0][-1:]+sides[1][-1:])*.5)
            track=np.vstack([sides[0][:-1],arch,sides[1][-2::-1]])
            axis=np.gradient(track,axis=0)
            outward=np.array([xdir,ydir,0.])[None,:]
            cross=np.cross(outward,axis)
            cross/=np.maximum(1e-9,np.linalg.norm(cross,axis=1,keepdims=True))
            wide=np.cross(axis,cross)
            wide/=np.maximum(1e-9,np.linalg.norm(wide,axis=1,keepdims=True))
            # Width across the strap on top, centred in the pickup hook.
            rr=np.linspace(0.,1.,len(track))
            right=np.cross(axis,np.where((rr<.5)[:,None],sides[0][0]*[1.,1.,0.],-sides[1][0]*[1.,1.,0.]))
            right/=np.maximum(1e-9,np.linalg.norm(right,axis=1,keepdims=True))
            wide=wide*np.sin(rr[:,None]*np.pi)**2+right*np.cos(rr[:,None]*np.pi)**2
            wide/=np.maximum(1e-9,np.linalg.norm(wide,axis=1,keepdims=True))
            normal=np.cross(axis,wide)
            normal/=np.maximum(1e-9,np.linalg.norm(normal,axis=1,keepdims=True))
            pp=track[:,None,:]+wide[:,None,:]*np.array([-3.34,3.34,3.34,-3.34,-3.34])[None,:,None]+normal[:,None,:]*np.array([.22,.22,-.22,-.22,.22])[None,:,None]
            g.skin(blue,pp,False)
            if full:hose(strip,track+wide*2.91+normal*.23,.097,4)
        # Sewn lot tag, colour strip and individually printed bars.
        with local((1.,59.57,60.1),-1.34,1):
            B(tag,0,0,0,38.1,.66,27.,.21)
            B('enzyme',0,.48,9.1,36.1,.31,5.3)
            for k in range(4):B('slat',-3.1+k,.52,2.9-1.81*k,25-1.15*k,.29,.71)
            for i in range(24):
                B('iron',-12.1+i*1.017,.51,-7.63,.237+.108*((i*7+4)%5),.29,5.19)
