"""Fixtures and moving components for the AS-03 and QC-01 stations."""
import numpy as np
from crew_skin import (link,local,B,X,Y,Z,ring,tube,web,skin,label_patch,rot)
from workcell_motion import AXIS,BRACE,DOCK,SOCKETS,PEN_HOME
satin=(.395,.437,.447,.62,.273)
indigo=(.027,.075,.134,.24,.453)
amber=(.94,.335,.026,.042,.436)
steel=(.222,.271,.298,.679,.363)
grip=(.024,.036,.038,.01,.721)
mark=(.065,.247,.311,.088,.35)
rim=(.602,.658,.634,.81,.264)

def handle(x,y,z,r=2.208):
    Z(grip,x,y,z,10.12,r,24)
    for s in (-1,1):
        Z(steel,x,y,z+s*5.24,.56,r+.19,24)
        Z(amber,x,y,z+s*4.63,.29,r+.016,24)
    for k in range(11):
        Z('tool',x,y,z+(k-5)*.767,.049,r+.019,24)
    Z('frame',x,y,z+5.56,.178,r-.226,20)
    Z('wire',x,y,z+5.686,.113,.613,6)

def fixture():
    with link('root'):
        # Tool holster with a through hole for the bit.
        x,y,z=DOCK
        B('tool',x,y,91.215,14.72,15.24,1.983,.266)
        ring('gasket',[x,y,92.63],.92,4.333,.87,2,24)
        ring('slate',[x,y,97.369],2.071,2.689,8.453,2,24)
        ring('teal',[x,y,101.717],2.04,2.876,.458,2,24)
        ring('rubber',[x,y,101.951],2.033,2.665,.245,2,24)
        # Fixed brace on the operator side of the dial.
        x,y,z=BRACE
        B(indigo,x,y,91.52,12.64,12.4,2.04,.57)
        for i in (-1,1):
            for j in (-1,1):Z(satin,x+i*4.32,y+j*4.27,92.74,.52,.73,6)
        Z('frame',x,y,94.16,3.28,3.185,18)
        Z(satin,x,y,99.94,8.45,1.447,18)
        handle(x,y,z)
        # Fixed base. The rear half is an enclosed exchange bay.
        a,b,c=AXIS
        Z(indigo,a,b,91.08,1.62,21.72,48)
        ring(steel,[a,b,91.96],20.66,21.31,.316,2,48)
        B(indigo,a+13.12,b,108.326,23.06,44.2,2.15,.618)
        B('teal',a+12.88,b,109.338,21.92,42.832,.556,.185)
        B('wire',a+24.13,b,99.475,1.369,44.2,17.938,.624)
        for s in (-1,1):
            B(indigo,a+13.12,b+21.628*s,99.442,22.448,1.077,17.852,.292)
            B(amber,a+2.054,b+21.628*s,101.67,.553,1.094,13.678,.091)
        B('wire',a+1.59,b,107.924,.316,41.844,1.544,.169)
        for j in range(15):
            with local([a+1.402,b-19.07+j*2.716,107.895],-24.,0):
                B('amber',0,0,0,.063,1.421,1.411)
        B('frame',716.96,b,85.84,1.189,42.8,8.79,.508)
        for s in (-1,1):X('zinc',716.24,b+20.14*s,85.84,.46,.693,6)
    with link('root',1):
        # The hanger belongs to the third bench only.
        label_patch(0,[742.75,553.,239.],76.,18.,-1)
        label_patch(1,[716.305,AXIS[1],85.84],37.96,7.31,-1)
        label_patch(2,[AXIS[0]+12.88,AXIS[1],109.66],28.63,14.535,axis=2)

def gauge():
    with link('root'):
        # Faces of the two sliding gauge jaws are at 850 and 866 on contact.
        B('tool',720.89,860.63,96.32,2.813,51.38,1.973,.163)
        B('steel',714.364,849.45,97.63,12.79,1.10,4.43,.15)
        for k in range(48):B('wire',720.071,837.17+k,97.355,1.179 if k%5==0 else .581,.095,.092)
        B('denim',720.38,887.27,96.664,6.18,8.54,2.651,.26)
        for s in (-1,1):Z('zinc',720.423,887.27+s*3.37,98.046,.16,.368,8)
        # Magnetic holder by the right edge of the form. The pen is docked
        # at its writing angle, clear of the sheet.
        x,y,z=PEN_HOME
        B(indigo,x,y,95.991,8.818,5.623,1.347,.524)
        B('rubber',x,y,97.436,4.28,3.51,1.764,.452)
        for s in (-1,1):
            X(steel,x-1.13,y+s*1.386,98.514,4.343,.477,14)
        tube(mark,[x-1.66,y-1.56,98.433],[x-1.69,y+1.56,98.433],.366,10)
        # Binder clip at the top of the form.
        B('wire',736.272,903.,96.933,1.673,6.758,.64,.211)
        Y('nickel',735.519,903.,97.247,6.54,.184,12)
    with link('root',1):
        label_patch(3,[720.38,887.26,98.035],5.63,4.615,axis=2)

def moving(bone):
    with bone('dial'):
        Z('tool',0.,0.,-.029,1.524,20.96,56)
        ring(satin,[0.,0.,.683],19.96,21.014,.322,2,56)
        Z('frame',0.,0.,.899,1.71,3.4,24)
        Z('zinc',0.,0.,1.935,.374,2.692,24)
        Z('wire',0.,0.,2.132,.477,1.12,6)
        for j in range(12):
            with local([0,0,.807],j*30):
                Z('wire',0.,19.07,0.,.18,.637,6)
                if j%3: B('amber',0.,17.674,.023,1.385,2.723,.071)
    for ch in 'AB':
        with bone('module'+ch):
            # One roller carrier with a visible flange, a keyed mounting
            # plate and two clear counterbores, at each index position.
            B('frame',0.,0.,1.452,12.466,17.52,1.436,.34)
            B('teal',0.,0.,2.663,11.041,15.6,1.032,.364)
            B('tool',0.,0.,3.473,9.237,14.87,.619,.184)
            B(satin,1.394,0.,4.384,8.19,14.344,1.255,.284)
            B('slate',.084,0.,5.068,5.053,14.394,.315,.117)
            for yy in SOCKETS:
                ring('linecut',[0.,yy,5.224],.724,1.538,.223,2,24)
                ring('nickel',[0.,yy,5.339],.729,1.327,.065,2,24)
            for s in (-1,1):
                B(steel,4.159,s*4.113,6.995,2.629,.946,4.722,.253)
                Y('zinc',4.159,s*4.113,9.223,1.203,1.378,20)
                Y('wire',4.159,s*4.793,9.223,.47,.764,6)
                B('wire',-4.829,s*4.658,3.312,2.311,3.623,2.145,.226)
                Z('zinc',-4.884,s*4.635,4.45,.25,.638,6)
            Y(satin,4.159,0.,9.223,9.016,.896,18)
            Y(amber,4.159,0.,9.223,6.967,2.888,32)
            for s in (-1,1):
                Y('orange',4.159,3.357*s,9.223,.523,3.037,32)
                Y('wire',4.159,3.593*s,9.223,.167,1.998,24)
                Y(satin,4.159,3.702*s,9.223,.174,1.321,24)
                Y('rubber',4.159,1.916*s,9.223,.172,2.897,24)
        for k in (1,2):
            with bone('stud'+ch+str(k)):
                # The head, witness stripe, socket and helical crest share
                # the spindle's rotation and axial travel while engaged.
                Z('tool',0.,0.,-1.633,2.02,.54,16)
                angle=np.linspace(0,14.*np.pi,112)
                web(satin,np.column_stack([.563*np.cos(angle),.563*np.sin(angle),-.762-.27*angle/(2*np.pi)]),.06,5)
                Z('steel',0.,0.,-.596,.198,1.151,24)
                Z('nickel',0.,0.,-.31,.609,1.17,6)
                Z('wire',0.,0.,-.002,.083,.541,6)
                B('wire',.818,0.,.012,.535,.477,.037)
                B('amber',.807,0.,.041,.56,.315,.045)
                B('amber',1.116,0.,-.271,.119,.342,.633)
                B('wire',-.793,0.,.018,.5,.18,.047)
    with bone('marker'):
        tube('wire',(0.,0.,0.),(0.,0.,.58),.079,10,.169)
        tube(satin,(0.,0.,.53),(0.,0.,1.934),.16,14,.738)
        Z(grip,0.,0.,4.383,4.91,.738,16)
        for z in (2.12,6.68,7.15):Z(amber,0.,0.,z,.255,.746,16)
        Z(mark,0.,0.,10.83,7.914,.647,16)
        Z(satin,0.,0.,14.187,.521,.69,16)
        Z('wire',0.,0.,14.839,.853,.665,16)
        Z('teal',0.,0.,15.401,.333,.573,16)
        B('zinc',.74,0.,12.767,.203,.416,3.18,.084)
    with bone('caliper'):
        B('steel',-2.295,0.,.874,13.84,1.1,4.384,.133)
        B('abs',4.292,0.,1.337,6.839,6.653,3.803,.558)
        Z('nickel',5.369,0.,3.56,.862,1.384,12)
        Z('signal',4.48,2.419,3.254,.22,.515,10)
        Z('wire',-3.42,0.,3.383,2.263,1.298,12)
        handle(-3.42,0.,9.46,2.208*.946/.958)
