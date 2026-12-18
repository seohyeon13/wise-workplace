"""Small harbour service tugs. Development follows the gunwale, not a box."""
from field_house import *
def tug(x,y,yaw,scale=1.,paint='bay',moving=False):
    with local((x,y,WATER),yaw):
        g.basis=g.basis*scale
        n=37
        # A flared round bow, fendered stern and freeboard increasing forward.
        ang=np.linspace(0.,2.*pi,n)
        ca,sa=np.cos(ang),np.sin(ang)
        xs=np.sign(ca)*np.abs(ca)**.731*1137.
        ys=np.sign(sa)*np.abs(sa)**.708*(532.+38.*ca)
        rise=186.+34.*ca+14.*np.cos(ang*2)
        strips=[]
        for f,z in [(.88,rise*0.-65.),(.93,rise*.15),(.982,rise*.789),(1.,rise),(1.,rise+103.)]:
            strips.append(np.stack([f*xs,f*ys,z],axis=1))
        for i,m in enumerate(['oxide','keelSteel','darkSteel',paint]):
            skin(m,strips[i:i+2],True)
        skin('cladding',[strips[3],strips[3]*[.989,.989,1.]],True)
        top=strips[4]
        skin('rail',[top,top*[.976,.976,1.]],True)
        skin('cladding',[top*[.976,.976,1.],strips[3]*[.973,.973,1.]],True)
        deck=np.array([[p[0]*.0001,p[1]*.0001,191.] for p in top])
        skin('deckGreen',[strips[3],deck])
        hose('wire',strips[3]*[1.01,1.01,1.],51.,12)
        for z in [41.,97.]:
            hose('rubberBoat',strips[3]*[1.019,1.027,1.]-[0.,0.,z],24.,8)
        hose('keelSteel',top,12.,8)
        for i,v in enumerate(ang[:-1]):
            r=top[i];a=strips[3][i]
            B('deckOchre',*(r-[0.,0.,7.]),15.,17.,29.)
            tube('deckOchre',a*[1.052,1.105,1.]-[0.,0.,48.],r,6.,5)
            if i%2==0:tube_leg(r,[(r[0]*.902),(r[1]*.862),a[2]],11.,paint)
        # Low centre casing and gently splayed wheelhouse windows.
        B('shipIvory',-51.,0.,338.,836.,612.,324.,56.)
        B('cladding',-48.,0.,507.,901.,696.,46.,16.)
        B(paint,-48.,0.,541.,924.,713.,41.,12.)
        B('darkSteel',-58.,0.,571.,927.,718.,33.)
        for s in (-1,1):
            for u in [-337.,-191.,-43.,135.]:sill(u,304.*s,374.,73.,81.,90.*s,'nightGlass',True)
            ship_rail((-475.,346.*s),(381.,346.*s),584.,92.)
            Z('wire',-328.,s*204.,584.,508.,54.,14)
            Z(paint,-328.,s*204.,697.,182.,62.,10)
            Z('rail',-328.,s*204.,793.,33.,67.,10)
            with local((-328.,204.*s,831.),-23.,1):
                Z('rubberBoat',0.,0.,0.,123.,51.,11)
            B('pvcWhite',-318.,s*265.,705.,78.,16.,51.)
            tube_leg((-368.,204.*s,711.),(-507.,204.*s,412.),21.,'rail')
        for i,(zero,one,base,height,c) in enumerate([(224.,216.,566.,65.,'shipIvory'),(216.,263.,631.,206.,'marineGlass'),
                    (269.,282.,837.,36.,'pvcWhite'),(284.,275.,873.,31.,paint)]):
            def roof(r,level):
                return np.array([(41.+r*u,1.046*r*v,level) for u,v in [(1.,-.58),(1.,.58),(.53,1.),(-.53,1.),(-1.,.58),(-1.,-.58),(-.53,-1.),(.53,-1.),(1.,-.58)]])
            bottom,up=roof(zero,base),roof(one,base+height)
            skin(c,[bottom,up])
            if i==1:
                for k in range(8):
                    tube_leg(bottom[k],up[k],14.,'shipIvory')
                    if k%2==0:
                        for off in (1./3.,2./3.):
                            tube_leg(bottom[k]*(1.-off)+bottom[k+1]*off,up[k]*(1.-off)+up[k+1]*off,8.,'cladding')
        skin('cladding',[up,up*[.0003,.0003,1.]])
        for s in [-1,1]:
            for u in [-675.,691.]:bitt(u,s*293.,206.,True)
            tube('shipIvory',(-97.,s*129.,898.),(-97.,0.,1201.),10.,7)
            Z('shipIvory',+118.,s*146.,1014.,221.,5.,6)
            Z('day',118.,s*146.,1119.,31.,11.,8)
        Z('deckOchre',-97.,0.,1118.,466.,14.,10,r2=8.)
        for j in range(3):
            Y('deckOchre',-97.,0.,1048.+j*111.,403.-64.*j,8.,6)
            Z('ice',-97.,116.-18.*j,1069.+j*111.,49.,9.,6)
        Z('wire',-97.,0.,1395.,132.,4.,6)
        warping_drum(683.,0.,221.,0.,'washDeck',False)
        for dx in (-641.,778.):
            Z('wire',dx,0.,304.,247.,28.,10)
            Y('stripe',dx,0.,414.,178.,14.,9)
