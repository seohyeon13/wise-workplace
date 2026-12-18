"""CP-02 service cabinet, rotary lever, shackle and hanging inspection tag.
Mechanical props are built at scale in centimetres. No runtime mesh generation.
"""
from flow_geo import *
from lesson_print import ref,areas,paint
import sys
palette.update(
    cover=(.523,.529,.493,.109,.423),seal=(.029,.032,.032,.061,.654),
    phenolic=(.526,.018,.008,.032,.293),nose=(.725,.037,.009,.018,.317),
    carbide=(.305,.329,.319,.786,.316),case=(.092,.105,.098,.185,.411),
    plate=(.9,.572,.017,.021,.411),unlit=(.008,.094,.037,.021,.261),
    amber2=(.81,.375,.04,.03,.38),glasslit=(.017,1.123,.121,.014,.317),
    plastic=(.681,.63,.508,.027,.46),glassred=(.362,.028,.018,.017,.251))
addr=np.array([-584.24,-290.,128.])
def decal(key,x,y,z,w,h,back=False):
    s,t,a,b=areas[key]
    u0=s/1024;v0=1-(t+b)/1024;u1=(s+a)/1024;v1=1-t/1024
    t=-1 if back else 1
    p=np.array([x,y,z])
    q=np.array([0,.5*w*t,0]);d=np.array([0,0,.5*h])
    add('paper',[p+q-d,p+q+d,p-q+d,p-q-d],[[0,1,2,3]],
        uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
def screw(x,y,z,r,twist=33):
    with local([x,y,z],twist,0):
        X('frame',.04,0,0,.075,r*1.27,24)
        X('steel',.113,0,0,.14,r,28,r2=.85*r)
        X('zinc',.185,0,0,.076,r*.84,25,r2=r*.74)
        B('void',.227,0,0,.021,1.25*r,.201*r)
        B('void',.229,0,0,.021,.213*r,.817*r)
def dish(m,xs,rs,ctr=(0,0,0),n=48):
    # Smooth turned outer profile. End rings are capped separately.
    pts=np.linspace(0,2*pi,n+1)
    a=np.stack([pts*0,np.cos(pts),np.sin(pts)],1)
    skin(m,[a*r+np.array([x,0,0])+ctr for x,r in zip(xs,rs)],True)
    for i,order in [(0,-1),(-1,1)]:
        rim=a[::order]*rs[i]
        center=np.array([xs[i],0,0])+ctr
        skin(m,[rim+center,rim*.001+center])
def cabinet():
    begin('Cabinet','CP–02 주전원 제어함','none','lesson')
    # A dark gasket is trapped between the original post housing and a folded cover.
    B('case',-5.61,0,-.03,2.42,29.62,39.63,.284,2.5)
    B('seal',-4.28,0,-.03,.56,29.65,39.71,.119)
    B((.409,.431,.416,.17,.476),-2.05,0,-.03,4.13,29.89,39.68,.57,1.27)
    B('cover',-2.13,0,20.47,4.8,31.02,1.38,.217)
    B('case',-2.26,0,21.28,5.5,31.12,.28,.066)
    for i,(y,z) in enumerate(itertools.product((-12.71,12.71),(-17.38,17.38))):
        X('case',.04,y,z,.061,.922,27)
        ring('zinc',np.array([.071,y,z]),.64,.851,.09,n=26)
        screw(.11,y,z,.504,[11,43,-8,17][i])
    for z in (-10.7,9.56):
        B('steel',-4.7,-15.,z,.95,1.5,4.8,.098)
        for t in (-1.57,0,1.57):Z('zinc',-4.67,-15.59,z+t,1.49,.51,15)
        Z('tool',-4.67,-15.59,z,5.11,.305,15)
    # Safety lip and a folded closure with a hinge and two captive screws.
    with local([-.007,0,-17.76]):
        B('seal',.059,0,-.127,.123,5.291,1.94,.047)
        B('steel',.176,0,-.042,.231,4.82,1.782,.061)
        screw(.314,1.774,-.071,.218,24)
        screw(.314,-1.774,-.071,.218,3)
        X('wire',.411,0,-.069,.339,.679,22)
        X('zinc',.651,0,-.069,.27,.546,22,r2=.514)
        B('void',.794,.048,-.063,.029,.166,.723,.012)
    B('frame',.201,3.38,14.09,.417,17.09,4.91,.143)
    B('tool',.405,3.38,14.09,.07,16.7,4.47,.018)
    B('frame',.072,-8.35,9.76,.146,6.32,2.08,.053)
    decal('light',.165,-8.35,9.76,6.24,1.99)
    for y,z in [(0,-.28)]:
        with local([0,y,z]):
            B('void',.334,0,0,.665,14.48,14.48,.24,1.2)
            B('frame',.669,0,0,.49,14.19,14.19,.168)
            B('plate',.888,0,0,.206,13.54,13.54,.094)
            decal('dial',1.005,0,0,13.39,13.39)
            X('frame',1.118,0,0,.197,4.782,60)
            ring('tool',np.array([1.188,0,0]),4.467,4.682,.106,n=60)
            for i,(y1,z1) in enumerate(itertools.product((-5.834,5.834),(-4.777,5.834))):
                screw(1.011,y1,z1,.277,i*29)
    # Incoming circuit badge.
    B('tool',.094,3.835,-12.97,.184,14.74,4.71,.042)
    decal('asset',.212,3.835,-12.97,14.59,4.53)
    for y in (-2.74,10.4):screw(.206,y,-12.9,.22,27-y)
    # Chamfered triangular badge. Orientation is the same as the camera.
    p=np.array([.065,-8.33,-12.96])
    def tri(x,d,col):
        pts=np.array([[x,d,-d*.904],[x,0,d*.892],[x,-d,-d*.904],[x,-d*.5,-d*.904]])
        face(col,pts+p)
    tri(.02,3.22,'wire');tri(.042,2.911,'lemon')
    for points in [[(.123,1.5),(-.61,1.5),(-.013,-.11),(.66,-.23)],
                   [(.394,.258),(-.716,.33),(.42,-1.718),(.22,-.178)]]:
        pts=np.array([p+[.067,y,z] for y,z in points])
        n=np.cross(pts[1]-pts[0],pts[3]-pts[0])
        if n[0]<0:pts=pts[::-1]
        face('void',pts)
    # Lens housing, wiring marks and adhesive seal on the side.
    with local([0,-8.35,13.98]):
        X('wire',.242,0,0,.39,2.21,48)
        dish('zinc',[.34,.43,.644,.79,.88],[2.14,2.04,2.,1.91,1.73])
        X('seal',.914,0,0,.203,1.75,40)
        for a in range(0,360,12):
            with local([0,0,0],a,0):
                B('tool',.605,1.985,0,.286,.095,.076,.022)
    console()
    end()
def console():
    # A recessed six-digit indicator, metal bezels and silk-screened legends.
    # The press casing, cable glands and front door stay in the source casting.
    with local([-7.49,-44,-15]):
        B('rubber',.341,0,14.22,.99,16.97,14.5,.173)
        B('abs',.989,0,14.22,.914,16.65,14.18,.131,.811)
        B('void',1.423,0,15.11,.228,14.9,5.357,.123)
        B('glass',1.561,0,15.11,.193,14.036,4.387,.056)
        decal('count',1.486,0,19.12,11.91,1.831)
        for j in (-1.,1.):
            for n in (-1.,1.):screw(1.446,j*7.568,14.232+6.421*n,.241,j*21+n*2)
        for i in range(4):
            y=4.391-2.921*i
            B('seal',1.467,y,10.3,.245,2.147,1.699,.098)
            B('steel' if i<3 else 'cherry',1.718,y,10.304,.297,1.854,1.386,.147)
            if i<3:
                B('label',1.893,y,10.31,.043,.837,.121,.017)
                if i!=1:B('label',1.901,y,10.31,.043,.125,.794,.016)
            else:
                arc('pvc',[1.894,y,10.32],.342,.045,n=17,start=26,end=329)
        for i in range(9):
            y=6.-(i%3)*6;z=-1.-(i//3)*6.
            with local([0,y,z]):
                X('rubber',.443,0,0,.786,2.094,28)
                X('steel',.835,0,0,.578,1.997,28,r2=1.838)
                ring('nickel',np.array([1.236,0,0]),1.549,1.882,.292,n=34)
                X('wire',1.479,0,0,.187,1.719,32)
                dish(['emerald','ivory','glassred','pvc','pvc','amber2','unlit','emerald','red'][i],
                     [1.536,1.681,1.874,1.951,2.051,2.084],[1.46,1.458,1.423,1.345,1.142,.451],n=25)
                B('wire',.714,0,2.914,.302,4.91,1.695,.055)
                decal('button'+str(i),.886,0,2.914,4.757,1.537)
        # Round mushroom with a fixed yellow collar and rim highlights.
        with local([0,0,-23.]):
            X('rubber',.54,0,0,.57,5.121,48)
            X('plate',.804,0,0,.448,4.996,48,r2=4.862)
            X('case',1.414,0,0,1.956,3.011,34)
            X('wire',2.34,0,0,1.248,2.939,37)
            dish('nose',[2.759,2.918,3.541,3.845,4.569,4.826,4.997,5.109],
                        [2.817,2.942,3.396,3.588,3.616,3.557,3.185,.47],n=40)
            for a in np.linspace(0,360,32,endpoint=False):
                with local([0,0,0],a,0):B('phenolic',4.262,3.605,0,.621,.109,.144,.034)
            B('plate',1.116,0,5.061,.316,6.682,1.814,.043)
            decal('power',1.306,0,5.061,6.44,1.698)
def badge(num):
    begin('Badge'+str(num),'CP–0%d 설비 번호와 표시창'%num,'none','lesson')
    B('frame',.443,3.38,14.09,.072,16.63,4.37,.027)
    decal('id'+str(num),.497,3.38,14.09,16.462,4.292)
    chars=['abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg']
    green=(.075,.571,.173,.017,.492)
    digits=['','009372','001342','016829','002558'][num]
    with local([-7.49,-44,-15]):
        B('glass',1.681,0,15.11,.088,13.876,4.194,.036)
        for j,digit in enumerate(digits):
            y=5.04-j*2.016
            for key,y0,z,wide in [('a',0,1.39,1),('b',-.648,.695,0),('c',-.648,-.695,0),
                                  ('d',0,-1.39,1),('e',.648,-.695,0),('f',.648,.695,0),('g',0,0,1)]:
                mat=green if key in chars[int(digit)] else (.007,.014,.014,.01,.71)
                B(mat,1.764,y+y0,15.11+z,.096,1.132 if wide else .21,.184 if wide else 1.224,.034)
    end()
def grip(on):
    begin('Live' if on else 'Stop','전원 켬' if on else '전원 끔','none','lesson')
    with local([0,0,-.28],90 if on else 0,0):
        dish('phenolic',[1.14,1.24,1.51,1.695,1.86,2.34,2.89,3.45,4.18,4.77,5.19,5.4],
                         [4.34,4.52,4.53,4.37,4.35,4.31,4.22,4.08,3.76,3.26,2.22,.3],n=66)
        ring('cherry',np.array([1.941,0,0]),4.266,4.369,.102,n=62)
        # The grip is lofted from a curved saddle to a rounded fin with a mould seam.
        # Cross-sections use the same clockwise ordering as the turned hub.
        def profile(x,l,h,rad):
            points=[]
            for signy,signz,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
                for a in np.linspace(angle,angle+90,7):
                    points.append([x,signy*(l-rad)+rad*cos(a*pi/180),signz*(h-rad)+rad*sin(a*pi/180)])
            points.append(points[0])
            return np.array(points)
        profile_rows=[(2.21,4.20,2.12,.81),(3.71,4.22,1.713,.73),(4.65,4.26,1.365,.555),
                      (5.8,4.34,1.116,.4),(6.56,4.394,.975,.39),(7.19,4.48,.931,.39),
                      (7.68,4.61,1.041,.39),(7.98,4.594,1.011,.41),(8.15,4.524,.943,.4),
                      (8.237,4.356,.792,.35)]
        rows=np.stack([profile(*line) for line in profile_rows])
        skin('nose',rows,True)
        p=rows[-1];skin('phenolic',[p,p*[1,.0003,.0003]])
        # White pointer strip wraps round the movable end latch.
        B('cherry',8.231,-.011,0,.114,8.383,.882,.055)
        B('plastic',8.321,-.281,0,.144,7.524,.417,.065)
        B('plastic',8.288,3.18,0,.536,1.201,1.548,.197)
        for side in (-1,1):
            B('phenolic',6.658,-.044,side*1.101,1.576,6.091,.206,.081)
            for n in range(5):B('nose',6.214+.229*n,-.153,side*1.236,.091,5.843,.108,.029)
        for z in (-.487,0,.487):
            B('pvc',8.57,3.18,z,.031,.793,.066,.013)
        # Raised lock eye on the red wing.
        B('phenolic',6.924,3.753,0,2.022,1.641,1.46,.161)
        X('cherry',7.063,4.377,0,1.77,.657,24)
        ring('steel',np.array([7.39,4.58,0]),.412,.64,1.112,axis=2,n=28)
    if not on:
        B('glass',-5.42,-44,.11,.124,14.194,4.421,.045)
    dish('glasslit' if on else 'unlit',[.91,1.06,1.69,1.831,1.904,1.965],[1.644,1.6,1.567,1.41,.943,.43],(0,-8.35,13.98))
    end()
def padlock():
    begin('Lock','개인용 잠금장치','none','lesson')
    # A 38 mm wide moulded lock and a 6 mm polished U shackle.
    with local([7.39,4.58,-.27],-8,2):
        arc('chrome',[0,1.22,.13],1.22,.302,0,n=36,count=12,start=0,end=180)
        for y in (0,2.44):
            Z('chrome',0,y,-1.218,2.716,.302,16)
            Z('void',0,y,-2.519,.21,.472,18)
        with local([0,1.22,-5.134]):
            B('phenolic',0,0,0,1.91,3.8,5.17,.215,.79)
            B('nose',0,0,.034,1.979,3.784,4.899,.194,.93)
            for n in (-1,1):
                B('cherry',n*.991,0,.163,.093,2.681,3.859,.045)
                B('nose',n*1.017,0,.163,.077,2.522,3.764,.031)
                decal('lock',n*1.072,0,.152,2.406,3.581,n<0)
                for z in (-1.47,-1.036,-.6,-.15,.284,.713,1.149):
                    B('phenolic',.981,1.56*n,z,.111,.182,.307,.037)
                for z in [-2.2,-2.06,-1.92]:B('cherry',.996,0,z,.054,1.682,.056,.019)
            Z('frame',0,0,-2.571,.087,.699,29)
            Z('bronze',0,0,-2.623,.07,.573,29)
            B('void',0,0,-2.666,.107,.634,.053,.019)
    end()
def tag():
    begin('Tag','개인용 정비 표찰','none','lesson')
    arc('nickel',[7.39,5.407,.81],.641,.082,axis=1,n=26,count=7)
    cord('wire',[[7.43,5.475,1.34],[8.56,5.296,1.917],[10.21,3.36,-3.1],[10.02,-1.479,-4.91]],.075,9)
    cord('seal',[[7.717,5.502,1.32],[9.65,5.61,2.49],[9.78,2.27,-2.970],[9.98,-1.413,-4.96]],.093,9)
    B('abs',9.563,2.04,-2.552,.388,.381,.504,.06)
    arc('nickel',[10.025,-1.452,-4.919],.514,.066,axis=1,n=24,count=8)
    with local([10.014,-1.46,-4.938],6.2,0):
        with local([0,0,0],-12,2):
            B('paper',0,0,-6.293,.153,7.951,14.094,.068,1.2)
            for n in (-1,1):
                decal('paper',n*.096,0,-6.293,7.898,14.01,n<0)
                X('void',n*.113,0,0,.035,.301,23)
            ring('bronze',np.array([0.,0.,0.]),.278,.485,.32,n=25)
            ring('zinc',np.array([0.,0.,0.]),.283,.376,.33,n=25)
    end()
def bake(ver):
    from bake_cast import geom,query
    # Static cover has no state-dependent shadows. Movable parts see their own
    # visible neighbours only. Fine contact mattes are carried in UV channel 2.
    raw={k:dict(np.load(cache/(r['mesh']+'.npz'))) for k,r in report.items()}
    groups={'Cabinet':['Cabinet'],'Live':['Cabinet','Live'],'Stop':['Cabinet','Stop'],
            'Lock':['Cabinet','Stop','Lock'],'Tag':['Cabinet','Stop','Lock','Tag']}
    for i in range(1,5):groups['Badge'+str(i)]=['Cabinet','Badge'+str(i)]
    for k,row in report.items():
        data=raw[k];p,q,a,ids=(data[key] for key in ['p','q','a','ids'])
        def triangles(key):
            d=raw[key]
            faces=d['q'][d['ids']==0]
            return d['p'][np.concatenate([faces[:,[0,1,2]],faces[:,[0,2,3]]])]
        scene=geom(np.vstack([triangles(z) for z in groups[k]]))
        v=p[q]
        normals=np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0])
        normals/=np.maximum(1.e-9,np.linalg.norm(normals,axis=1,keepdims=True))
        vn=np.zeros_like(p)
        np.add.at(vn,q,normals[:,None,:])
        vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1.e-8)
        ctr=np.zeros_like(p);cnt=np.zeros(len(p),'f')
        np.add.at(ctr,q,v.mean(1)[:,None,:])
        np.add.at(cnt,q,1.)
        inward=ctr/np.maximum(cnt[:,None],1.)-p
        org=p+vn*.0122+inward*(.057/np.maximum(.14,np.linalg.norm(inward,axis=1,keepdims=True)))
        total=np.zeros(len(p),'f');occ=total.copy()
        for i in range(96):
            z=(i+.5)/48.-1;t=i*2.39996;r=math.sqrt(1-z*z)
            d=np.array([cos(t)*r,sin(t)*r,z],'f')
            wt=(vn@d).clip(0,1)*(.32+max(0,z+.26*d[0]))
            sel=np.flatnonzero(wt>.005)
            if not len(sel):continue
            result=query(scene,org[sel],np.broadcast_to(d,org[sel].shape))
            distance=np.where(result['primID']>=0,result['tfar'],1.e4).clip(0.,88.)
            occ[sel]+=(.64*np.exp(-distance/4.91)+.36*np.exp(-distance/.537))*wt[sel]
            total[sel]+=wt[sel]
        shade=(1-occ/np.maximum(.001,total)).clip(.11,1.)
        light=a[q[:,0],1]>1.1
        ids[light]=2
        uv0=a[:,:2]
        uv1=np.stack([a[:,2],1.-shade],1)
        uv2=np.stack([a[:,3],1.-a[:,4]],1)
        name='SM_Cabinet'+k+ver
        np.savez(cache/(name+'_ue.npz'),p=p,q=q[:,::-1],ids=ids,sm=data['sm'],uv0=uv0,uv1=uv1,uv2=uv2)
        row.update(pos=addr.tolist(),mesh=name,slots=[['PanelCoat','PanelInk','PanelGlow'][j] for j in sorted(set(ids))],
            bounds=(np.asarray(row['bounds'])+addr).round(3).tolist())
        print(k,name,row['slots'],int(np.sum(ids==2)),flush=True)
    write(ref/'panel.json',dict(version=ver,source='CP-02',meshes=report,atlas='T_Cabinet'+ver))
if __name__=='__main__':
    import re
    ver=sys.argv[1] if len(sys.argv)>1 else 'C'
    assert re.fullmatch('[A-Z][A-Za-z0-9]*',ver)
    paint(ver)
    cabinet();grip(True);grip(False);padlock();tag()
    for i in range(1,5):badge(i)
    bake(ver)
