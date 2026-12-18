"""Original articulated workwear, personal equipment and short-range contact shading.
All geometry is in centimetres. Head topology from the CC0 MakeHuman basemesh.
"""
from steel_parts import *
import flow_geo as g
import crew_hands as hands
import json,math
from pathlib import Path
from contextlib import contextmanager
from types import SimpleNamespace
folder=art/'Crew'
refs=read(folder/'hm08-head.json')
palette.update(
    denim=(.028,.056,.103,.005,.802), midnight=(.012,.026,.048,.004,.832),
    inkblue=(.018,.062,.147,.006,.77),royal=(.029,.095,.213,.005,.783),
    cotton=(.304,.349,.352,.001,.756), thread=(.206,.27,.294,.01,.734),
    hi=(.791,.858,.071,.015,.673),hi2=(.445,.512,.037,.001,.655),
    safety=(.917,.174,.011,.005,.725), reflective=(.503,.561,.551,.167,.42),
    hem=(.012,.02,.032,.006,.816),stitch=(.133,.173,.178,.017,.798),
    rubberized=(.019,.021,.022,.007,.722),shoetop=(.039,.043,.047,.007,.504),
    sole=(.012,.015,.017,.01,.627), gum=(.093,.061,.044,.011,.73),
    lining=(.148,.16,.157,.05,.697),gloveknit=(.419,.447,.453,.002,.87),
    dipped=(.046,.06,.069,.002,.64),hat=(.697,.703,.675,.006,.301),
    hatgold=(.859,.442,.019,.006,.292),hatblue=(.034,.173,.371,.012,.28),
    hatorange=(.843,.105,.012,.007,.298),protector=(.022,.029,.034,.022,.39),
    lens=(.173,.271,.286,.294,.107), hair=(.016,.012,.011,.018,.588),
    sclera=(.457,.428,.391,.0,.32),iris=(.04,.018,.011,.018,.261),
    pupil=(.003,.003,.004,.003,.182),glint=(.731,.734,.698,.047,.133),
    mask=(.511,.563,.569,.003,.81),maskband=(.708,.722,.697,.007,.566),
    maskdark=(.042,.057,.069,.0,.788),maskedge=(.125,.133,.15,.003,.666),
    skinA=(.43,.225,.139,.0,.548),skinB=(.526,.311,.201,.0,.51),
    skinC=(.323,.161,.093,.0,.541),skinD=(.384,.196,.123,.0,.62),
    gasket=(.019,.024,.036,.002,.681),leather=(.078,.046,.028,.019,.62))
Zhip=93.8
Zank=8.35
Zknee=51.05
Zback=100.
Zhead=153.
Zshoulder=143.
Zelbow=111.6
Zwrist=85.
Arm=22.42
Leg=9.92
def side(s):return 'R' if s>0 else 'L'
def avatar():
    d={'root':[0,0,0],'belt':[0,0,Zhip],'vest':[0,0,Zback],'head':[.85,0,Zhead]}
    for s in [-1,1]:
        def joint(unit,x,y,z):d[unit+side(s)]=[x,y*s,z]
        for key,height in [('thigh',Zhip),('shin',Zknee),('boot',Zank)]:joint(key,0,Leg,height)
        for key,height in [('arm',Zshoulder),('sleeve',Zelbow),('glove',Zwrist)]:joint(key,0,Arm,height)
        joint('shade',0,Leg,0)
        d.update(hands.rest([0.,Arm*s,Zwrist],s))
    d['ground']=[0,0,0]
    return d
def tint(m,mul,add=0):
    t=np.array(palette[m] if isinstance(m,str) else m)
    t[:3]=np.clip(t[:3]*mul+add,.002,.91)
    return t
@contextmanager
def link(key,slot=0):
    i=len(g.parts)
    yield
    for row in g.parts[i:]:
        p=row[0]
        keys=key(p) if callable(key) else {key:1.}
        ws=np.zeros((len(p),len(names)),'f')
        for k,v in keys.items():ws[:,names.index(k)]=v
        assert np.max(abs(ws.sum(1)-1))<.00001
        skinning.append(ws)
        sections.append(slot)
def begin_rig(rest):
    global rig,names,skinning,sections
    rig=rest;names=list(rest)
    assert not g.parts
    sections=[];skinning=[]
def fade(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def stack(m,slices,n=24,power=1.,crinkle=0.,seed=0.,cap=True,start=0.,stop=360.):
    # Rings are (height, front radius, side radius, optional fore/aft and side offsets).
    theta=np.linspace(start*pi/180,stop*pi/180,n+1)
    cs=np.cos(theta);sn=np.sin(theta)
    x=np.sign(cs)*np.abs(cs)**power;y=np.sign(sn)*np.abs(sn)**power
    pts=[]
    for j,data in enumerate(slices):
        h,a,b,u,v=tuple(data)+(0.,)*(5-len(data))
        d=crinkle*(.32*np.cos(5*theta+.36*h+seed)+.39*np.sin(3*theta-.91*h+seed)+.31*np.sin(2*theta+1.52*h+3*sn))
        dz=crinkle*(.83*np.cos(4*theta+.12*h)+.85*np.sin(3*theta-.21*h+seed)+.23*np.sin(h+theta))
        pts.append(np.stack([(a+d)*x+u,(b+d*.84)*y+v,h+dz],1))
    skin(m,pts,True)
    if cap:
        for ix in [0,-1]:
            a=pts[ix];c=np.mean(a[:-1],axis=0)
            b=c+(a-c)*.00035
            skin(m,[b,a] if not ix else [a,b])
    return np.array(pts)
def bulb(m,center,rad,n=12,h=7):
    x,y,z=center;a,b,c=rad
    t=np.linspace(-pi*.4999,pi*.4999,h+1)
    stack(m,[(z+c*sin(q),a*cos(q),b*cos(q),x,y) for q in t],n,cap=False)
def web(m,pts,w=.12,n=5):
    hose(m,pts,w,n)
def label_patch(i,loc,w,h,sign=1,axis=0):
    # 4 x 4 atlas, seams inset. +X faces look toward the front of the uniform.
    right=np.eye(3)[(axis+1)%3]*w*.5
    up=np.eye(3)[(axis+2)%3]*h*.5
    if axis==0:right=-right
    if axis==2:right=np.array([0.,w*.5,0]);up=np.array([h*.5,0.,0.])
    right*=sign
    c=np.asarray(loc)
    u0=(i%4+.011)/4;u1=(i%4+.989)/4
    v0=1-(i//4+.988)/4;v1=1-(i//4+.012)/4
    add('label',[c-right-up,c-right+up,c+right+up,c+right-up],[[0,1,2,3]],uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
def natural_neck(points,faces):
    # Extend the actual cut loop in the open base mesh through the collar.
    # Reuse vertices at the join for a single normal field during head turns.
    from collections import Counter
    edges=[(int(a),int(b)) for q in faces for a,b in zip(q,list(q[1:])+[q[0]])]
    mult=Counter(tuple(sorted(e)) for e in edges)
    border=[(a,b) for a,b in edges if mult[tuple(sorted((a,b)))]==1]
    original=sorted(set(a for a,b in border))
    assert set(original)==set(b for a,b in border) and len(border)==46
    last={i:i for i in original}
    top=points[original]
    rows=[points];quads=[np.asarray(faces)]
    assert np.all(top[:,2]<-.4)
    t=top[:,:2]-[-2.924,0.]
    norm=t/np.maximum(.001,np.linalg.norm(t,axis=1)[:,None])
    for alpha,z,width,length,x in [(.18,-3.11,5.631,5.582,-2.36),(.42,-4.41,5.854,5.663,-1.78),
                                      (.77,-6.344,6.145,6.64,-1.03),(1.,-9.711,7.341,7.919,-.51)]:
        xy=norm*[length,width]+[x,0.]
        loc=(1.-alpha)*top[:,:2]+alpha*xy
        index={v:sum(len(r) for r in rows)+i for i,v in enumerate(original)}
        rows.append(np.column_stack((loc,z+(1.-alpha)*.45*(top[:,2]+1.433))))
        quads.append(np.array([[last[b],last[a],index[a],index[b]] for a,b in border]))
        last=index
    return np.vstack(rows),np.vstack(quads)
def eye_surface(style,s):
    # The socket opening spans 11.24..12.10 cm in the local scan. All eye
    # colours share the curved corneal surface. The lids are the scan itself.
    y=s*3.17*style.face
    size=1.+(1.-style.face)*.44
    # A few degrees of convergence, looking past the lower rim of the lenses.
    u=np.linspace(0,2*pi,25)
    iris=tint('iris',1.+.072*(style.id%5))
    def curve(rad):
        v=np.cos(u)*rad
        z=np.sin(u)*rad
        front=np.sqrt(max(.001,1.-(rad/1.543)**2))
        x=7.326+1.280*front-.075*s*v
        return np.stack((x*size,y+(v-.069*s*front)*style.face,11.664+.904*z-.106*front),1)
    for lo,hi,m in [(1.513,1.242,tint('sclera',.53)),(1.242,.944,tint('sclera',.685)),
                    (.944,.615,tint('sclera',.85)),(.615,.551,'pupil'),(.551,.421,iris),
                    (.421,.243,tint(iris,1.46)),(.243,.003,'pupil')]:
        skin(m,[curve(lo),curve(hi)],True)
    bulb('glint',[8.604*size,y+.067-s*.072,11.736],[.021,.053,.048],7,4)
    brow=tint('hair',1.03+style.id*.041)
    ridge=np.array([[9.461,1.315,12.982],[9.362,2.172,13.188],[9.132,3.178,13.318],
                    [8.814,4.057,13.409],[8.243,4.884,13.237],[7.775,5.336,12.928]])*[size,style.face*s,1.]
    web(brow,ridge,.153,6)
    web(tint(brow,.64),ridge+(.049,0.,.115),.079,5)
    lid=np.array([[8.633,1.925,11.516],[8.768,2.248,11.816],[8.861,2.755,12.055],
                  [8.836,3.254,12.127],[8.776,3.689,12.051],[8.603,4.01,11.983],[8.331,4.335,11.761]])*[size,style.face*s,1.]
    web(tint('hair',2.381),lid,.046,5)
def ppe(style):
    skinmat=style.skin
    p=np.array(refs['points'])[:,[2,0,1]]*10.-[5.26,0,61.2]
    p[:,1]*=style.face
    p[:,0]*=1.+(1-style.face)*.44
    # Slight shifts to cheek and jaw are separate from proportions and helmet fit.
    p[:,1]*=1+(style.face-1)*.6*fade(p[:,0],4,8)*(1-fade(p[:,2],2,7))
    p,facial=natural_neck(p,refs['faces'])
    def neck_bind(v):
        t=fade(v[:,2],145.79,154.038)
        return {'head':t,'vest':1.-t}
    with local([.85,0,Zhead]):
        with link(neck_bind):
            add(skinmat,p,facial,True)
            # Face colour variation and natural shadow at the eye sockets and ears.
            _,_,shade,_,_=g.parts[-1]
            eye=np.exp(-((abs(p[:,1])-3.18)/2.)**2-((p[:,2]-11.58)/1.46)**2)*fade(p[:,0],2,7)
            blush=np.exp(-((abs(p[:,1])-5.1)/2.3)**2-((p[:,2]-7.15)/2.4)**2)
            shade[:,:3]*=(1.-.246*eye-.135*(1.-fade(p[:,2],1.,6.)))[:,None]
            shade[:,1:3]*=(1.-.117*blush)[:,None]
            # A tapered nape follows the scanned head. Leave the ears, temples
            # and cheek unobstructed. The fade is interpolated in vertex colour.
            nape=3.661+.417*(style.id%3)+.131*np.abs(p[:,1])**1.6
            hair=fade(p[:,2]-nape,0.,2.731)*(1.-fade(p[:,0],-3.617,-.622))
            shade[:]=shade+(np.asarray(palette['hair'])-shade)*hair[:,None]
            strands=tint('hair',.83+style.id*.071)
            strands[4]=.795
            back=stack(strands,[(5.22,5.42,4.912,-.855),(6.75,6.327,5.569,-.958),
              (8.43,7.389,6.072,-1.081),(10.2,8.087,6.804,-1.098),
              (12.91,8.814,7.561,-.962),(15.73,8.918,7.741,-.923)],
              26,.996,.133,style.id,False,99,261)
            for k in range(2,25,2):
                line=back[:5,k,:].copy()
                line[:,0]-=.028
                line[:,1]+=.063*np.sin(k+np.arange(5))
                web(tint(strands,1.23 if k%3 else .731),line,.079,4)
            for s in [-1,1]:
                eye_surface(style,s)
                # Retention strap, low-profile ear cups and ear cushion.
                web('protector',[[-4.76,s*8.19,15.02],[-3.15,s*8.55,8.65],
                   [1.23,7.455*s,2.38],[6.71,4.07*s,-.62],[6.41,.08*s,-1.02]],.502,7)
                if style.muffs:
                    with local([-.07,s*8.67,9.65],-14,1):
                        bulb('rubber',[-.03,0,0],[3.92,1.59,5.13],14,9)
                        bulb('protector',[.24,1.09*s,.15],[3.57,1.701,4.79],14,9)
                        bulb('hatgold' if style.id%2 else 'hatorange',[.234,2.04*s,.16],[3.07,1.285,4.18],14,9)
                        Y('abs',0,3.152*s,.16,.502,1.44,12)
                        for j in [-1,1]:
                            web('protector',[[j*2.71,2.425*s,.01],[j*2.21,2.421*s,3.81],[1.04*j,1.732*s,6.53]],.315)
                else:
                    bulb('amber',[1.28,s*7.469,9.01],[.89,1.33,.83],10)
                web('protector',[[8.097,s*7.144,11.83],[6.37,s*7.51,11.87],[3.88,s*7.617,12.06],[-.65,s*8.55,12.42]],.314,6)
                web('protector',[[11.06,.91*s,12.31],[10.93,3.19*s,12.611],[10.195,5.71*s,12.43],[8.035,s*7.244,11.88]],.251,8)
                web('gasket',[[11.64,.631*s,10.58],[11.23,1.54*s,9.43],[10.8,3.72*s,9.332],[9.23,6.108*s,9.709],[8.035,s*7.244,11.88]],.107,6)
                web('abs',[[.15,10.18*s,19.14],[.65,10.4*s,17.077],[.651,10.62*s,15.324]],.63)
            web('protector',[[11.47,-1.24,11.95],[11.74,0,12.51],[11.47,1.24,11.95]],.279,7)
        with link('head',3):
            # Wraparound transparent eye protection with a curved silhouette.
            for s in [-1,1]:
                grid=[]
                for z in np.linspace(0,1,5):
                    ts=np.linspace(0.,1.,13)
                    yy=(.39+ts*6.93)*s
                    xx=11.8-.35*z-3.39*ts**2
                    zz=9.41+3.148*z+1.402*np.maximum(0.,1.-4.717*ts)+.51*ts**2
                    grid.append(np.stack((xx,yy,zz),1)[::s])
                skin('lens',grid,True)
        with link('head'):
            # Pleated mask curves from the bridge of the nose to the chin, with elastic.
            fabric='mask' if style.mask else 'maskdark'
            binding='maskband' if style.mask else 'maskedge'
            def strip(z,mid,edge,ycap=7.285):
                y=np.linspace(-1,1,21)
                x=mid*(1-.865*abs(y)**1.64)+edge*(.865*abs(y)**1.64)
                return np.stack((x,y*ycap,z+(5.35-z)*.577*y*y),1)
            curves=[strip(*r) for r in [(-.82,7.49,1.46,5.62),(-.75,9.59,1.56,5.86),
                (1.88,11.13,2.634),(2.16,11.08,2.618),(2.35,11.42,2.841),
                (4.209,12.038,2.51),(4.345,11.75,2.51),(4.53,12.19,2.51),(6.112,12.46,2.451),
                (6.412,12.21,2.369),(6.631,12.56,2.43),(8.42,12.487,2.771),(9.506,12.177,3.396)]]
            skin(fabric,curves,True)
            for row in [curves[0],curves[-1]]:web(binding,row,.13,5)
            for s in [-1,1]:
                web(binding,[[5.7,6.573*s,7.525],[2.331,8.252*s,9.946],[-.96,8.68*s,11.36],
                   [-1.25,8.968*s,7.281],[4.89,6.708*s,2.539]],.146)
                web(binding,[r[-1 if s>0 else 0] for r in curves],.161)
        helmet(style)
def helmet(style):
    hat=style.hat
    with link('head'):
        dome=stack(hat,[(14.09,10.66,9.47,.19),(14.36,11.26,9.87,.19),(15.04,11.26,9.88,.19),
            (15.22,10.712,9.671,.19),(17.23,10.848,9.526,.153),(19.69,10.511,9.193,.109),
            (21.77,9.866,8.754,.055),(23.72,8.48,7.607,.01),(25.105,6.991,6.114,.082),
            (26.11,4.362,4.162,.152),(26.323,2.893,2.942,.16),(26.51,.091,.14,.18)],32,.94)
        stack(hat,[(13.81,13.426,10.112,2.42),(14.05,13.564,10.168,2.42),
             (14.338,13.345,9.995,2.42),(14.527,10.669,9.775,.12)],38,.932)
        stack('protector',[(13.433,9.324,9.044,.1),(14.10,9.71,9.17,.16)],26)
        # Pressed stiffener ribs and oblong side slots.
        for s in [-1,1]:
            for x in [-4.3,-2.6,-.9,.8]:
                with local([x,s*(9.42-.035*x*x),18.5],-s*15,0):
                    B('protector',0,0,0,1.28,.197,.615,.082)
            for x in [-5.,5.61]:
                with local([x,s*(8.51 if x>0 else 8.63),15.88],s*(-31. if x>0 else 27.)):
                    B('reflective',0,0,0,3.96,.17,.79,.061)
        for s in (-1,0,1):
            r=2.934*s
            path=[[x,r,h-.392*s*s] for x,h in [(-9.87,20.),(-8.21,23.33),(-6.79,25.),(-4.42,26.),(0,26.47),(4.73,26.),(7.35,24.91),(9.26,23.14)]]
            web(hat,path,.73 if s==0 else .533,7)
        profile=(dome,np.array([14.09,14.36,15.04,15.22,17.23,19.69,21.77,23.72,25.105,26.11,26.323,26.51]))
        skin('hat',panel_grid(profile,15.728,20.32,-1.801,1.801,.048),True)
    with link('head',1):
        embroidered(36 if style.id==8 else style.id,panel_grid(profile,15.81,20.235,-1.754,1.754,.091))
def boots(s,style):
    sidekey=side(s)
    with local([0,s*Leg,0]):
        with link('boot'+sidekey):
            # Mid-height composite toe work shoe. The heel and forefoot share a flexible welt.
            stack('rubberized',[(.52,14.11,5.687,5.),(.88,14.421,6.2,5.),(2.24,14.609,6.373,5.),
                (2.48,14.471,6.441,5.),(3.376,14.358,6.388,5.)],18,.714)
            stack('lining',[(2.7,14.439,6.419,5.),(3.077,14.475,6.444,5.)],18,.714)
            for x in (-6.44,-3.58,-.93,6.196,8.836,11.52,14.196,16.801):
                B('sole',x,0,.517,1.946,9.175 if x<15 else 7.385,1.03)
            stack('shoetop',[(3.04,14.28,6.182,4.93),(4.325,14.105,6.188,4.96),(5.89,13.81,6.032,4.93),
                (6.965,13.241,5.722,4.81),(7.72,11.337,5.612,3.474),(8.37,9.032,5.536,1.23),
                (10.6,7.96,5.676,.393),(13.262,6.841,5.328,.122),(14.72,6.562,5.185,-.394)],22,.796)
            stack('sole',[(12.97,7.25,5.791,-.381),(14.111,7.356,5.892,-.381),
                (15.341,6.965,5.663,-.383),(16.051,5.852,5.197,-.383)],17,.814)
            stack('rubberized',[(3.41,4.924,5.831,14.43),(5.063,4.765,5.906,14.4),
                (6.541,4.335,5.544,14.18),(7.171,3.927,5.188,13.87),(7.824,2.556,4.751,13.52)],16,.758)
            for j in [-1,1]:
                web('lining',[[-6.434,j*4.71,7.74],[-3.931,j*5.55,5.74],[3.01,j*6.068,5.14],
                    [7.415,j*6.081,5.67],[11.862,j*5.791,6.93]],.117,5)
                web('sole',[[-3.542,j*5.733,10.16],[1.341,j*5.825,8.049],[4.263,j*5.621,8.503],
                    [6.373,j*4.96,10.333]],.708,5)
                B('amber',-.744,j*5.979,8.401,2.432,.32,.768)
            for k in range(4):
                x=10.46-k*1.198;z=8.298+k*1.397
                for j in [-1,1]:
                    web('wire',[[x,j*3.42,z-.554],[x-.321,j*1.472,z+.038],[x-.621,-j*3.42,z+.831]],.226,5)
                    Z('tool',x,j*3.266,z-.302,.58,.443,6)
                web('stitch',[[x,-3,z],[x+.2,0.,z+.178],[x,3,z]],.098,4)
def pants(s,style):
    sk=side(s)
    def leg_mix(p):
        z=p[:,2]
        knee=fade(z,43.8,58.1)
        hip=fade(z,79.4,98.5)
        return {'thigh'+sk:knee-hip,'shin'+sk:1-knee,'belt':hip}
    with local([0,s*Leg,0]):
        with link(leg_mix):
            main=style.pant
            stack(main,[(11.74,7.032,6.319,-.72),(12.066,7.413,6.62,-.45),(13.131,7.562,6.634,-.46),
              (15.12,8.091,7.034,-.92),(16.814,8.762,7.370,-.47),(18.146,7.171,6.998,-.48),
              (20.61,8.146,7.363,-.38),(23.07,7.861,7.256,-.38),(25.12,7.984,7.294,-.32),
              (29.2,8.546,7.441,-.97),(34.98,8.95,7.497,-1.1),(40.47,8.532,7.439,-1.3),
              (43.3,8.32,7.702,-.77),(45.94,7.814,7.261,-.1),(47.29,8.539,7.661,.16),
              (49.26,8.294,7.47,.41),(51.94,9.088,8.13,.11),(54.22,8.711,7.968,.11),
              (56.335,9.126,8.476,-.11),(61.,9.56,8.544,-.25),(66.319,10.231,8.734,-.22),
              (72.47,11.21,9.386,-.44),(76.159,11.51,9.555,-.44),(82.521,11.723,9.833,-.58),
              (85.92,12.007,10.147,-.712),(90.23,12.761,10.434,-.924),(94.81,12.28,10.008,-.794),(99.,11.572,9.174,-.206)],
                22,.938,.661,s+style.id*.554)
            # Reinforced knee, pressed outer seam and double stitch.
            stack(tint(main,1.213),[(44.116,8.612,7.714,-.522),(47.29,8.781,7.775,.266),
              (49.935,8.855,7.972,.341),(51.98,9.342,8.311,.23),(54.167,9.168,8.021,.037),
              (57.238,9.432,8.539,.007),(59.817,9.8,8.71,-.102)],12,.928,.549,s+style.id*.554,False,-66,66)
            web('denim',[[-1.083,s*y*.945,z] for y,z in [(7.297,17),(7.39,24),(7.65,36),(7.751,43.),
               (7.864,49.68),(8.329,55.75),(8.45,61.),(9.038,69.),(9.444,75),(9.814,81),(10.177,88)]],.152,5)
            stack('hem',[(12.46,7.538,6.779,-.438),(13.116,7.553,6.763,-.45)],16,.94,.356,s,False)
        with link('thigh'+sk):
            # Cargo pockets, bellows and snap fasteners.
            with local([.811,s*8.654,73.49],s*6.,0):
                B(tint(main,1.18),0,0,0,13.869,2.341,15.317,1.123)
                B(main,0,s*1.038,4.96,13.377,1.169,5.243,.52)
                for i in [-1,1]:
                    Y('tool',i*4.032,s*1.702,3.939,.191,.351,7)
                    B('hem',i*5.67,s*1.177,-1.751,.168,.203,9.627)
                B('reflective',-.11,s*1.729,6.431,6.522,.159,.426)
    boots(s,style)
def tailored(m,keys,spec,n,power,crinkle,seed,reflect=False):
    # One continuous garment with shared edge positions at the thread, cuff and yoke.
    # Strip boundaries use the very same deformed ring on both sides.
    k=np.asarray([tuple(x)+(0.,)*(5-len(x)) for x in keys])
    h=np.unique(np.r_[k[:,0],[v[0] for v in spec]])
    rings=np.column_stack([np.interp(h,k[:,0],a) for a in k.T])
    start=len(g.parts)
    verts=stack(m,rings,n,power,crinkle,seed,False)
    g.parts.pop()
    h0=0
    for z,tint_ in spec:
        h1=np.where(h==z)[0][0]
        if h1>h0:
            if reflect and h[h0]>=117.88:
                mid=n//2
                boundaries=[0,3,5,mid-5,mid-3,mid+3,mid+5,n-5,n-3,n]
                for ix,(a,b) in enumerate(zip(boundaries,boundaries[1:])):
                    skin('reflective' if ix%2 else tint_,verts[h0:h1+1,a:b+1],True)
            else:skin(tint_,verts[h0:h1+1],True)
        h0=h1
    for j in [0,-1]:
        edge=verts[j];ctr=edge[:-1].mean(0);other=ctr+(edge-ctr)*.001
        skin(spec[j][1],[edge,other] if j else [other,edge])
    return verts,h
def embroidered(i,v):
    # The badge uses the very same vertices as the surface below it.
    uvs=np.meshgrid((i%4+np.linspace(.986,.014,v.shape[1]))/4,
                    1.-(i//4+np.linspace(.984,.016,v.shape[0]))/4)
    skin('label',v,True,np.stack(uvs,-1))
def panel_grid(surface,low,high,first,last,lift):
    """Drape a pattern over actual rings. Retain all internal angular seams."""
    p,h=surface
    def between(a,b):
        return np.unique(np.r_[a,np.arange(np.floor(a)+1,b),b])
    cols=between(first,last)
    rows=np.r_[low,h[(h>low)&(h<high)],high]
    out=np.empty((len(rows),len(cols),3))
    for i,z in enumerate(rows):
        k=np.clip(np.searchsorted(h,z),1,len(h)-1)
        f=(z-h[k-1])/(h[k]-h[k-1])
        ring=p[k-1]*(1.-f)+p[k]*f
        for j,ix in enumerate(cols):
            a=math.floor(ix);g_=ix-a
            out[i,j]=ring[a%(len(ring)-1)]*(1.-g_)+ring[(a+1)%(len(ring)-1)]*g_
    out[:,:,0]+=lift
    return out
def chest(surface,s,style):
    # Pocket body, pleat, folded flap and bartacks. Preserve a modest fabric thickness.
    m=style.hivis or style.coat
    if s<0 and style.hivis:return
    a,b=(.98,5.661) if s>0 else (-5.661,-.98)
    cloth=panel_grid(surface,120.538,132.689,a,b,.327)
    skin(tint(m,1.046),cloth,True)
    for edge in [cloth[:,0],cloth[:,-1],cloth[0]]:
        fold=np.stack([edge,edge-[.525,0.,0.]],axis=1)
        skin(tint(m,.621),fold,True)
        skin(tint(m,.621),fold[:,::-1],True)
        web(tint(m,.658),edge,.073,4)
    cap=panel_grid(surface,129.51,133.269,a-.063,b+.063,.59)
    skin(tint(m,.87),cap,True)
    for edge in (cap[0],cap[-1],cap[:,0],cap[:,-1]):
        web(tint(m,.674),edge,.109,5)
    tab=panel_grid(surface,130.27,130.89,s*2.217-.476,s*2.217+.476,.642)
    skin('reflective',tab,True)
    snap=panel_grid(surface,130.196,130.957,s*3.7-.066,s*3.7+.066,.726).mean((0,1))
    X('slate',*snap,.299,.363,9)
    X('nickel',*(snap+[.159,0,0]),.101,.212,9)
    if s>0:
        pleat=panel_grid(surface,120.876,129.493,2.963,3.76,.477)
        skin(tint(m,.91),pleat,True)
        for ix in (0,-1):web(tint(m,.664),pleat[:,ix],.078,4)
        pen=panel_grid(surface,130.,131.,4.426,4.532,.79).mean((0,1))
        with local(pen,-4.,1):
            Z('inkblue',0.,0.,1.761,6.418,.361,8)
            Z('nickel',0.,0.,4.376,.749,.343,8)
            B('steel',.321,0.,2.834,.21,.299,3.655,.095)
    else:
        backing=panel_grid(surface,122.2,128.591,-4.615,-1.436,.507)
        skin('midnight',backing,True)
def stamp_back(design,points,slot):
    # Stitched back panel follows the jacket's actual curved surface, including knots.
    # Vectors run upwards in z and from the wearer's right to left on the back.
    a,b=points
    center=(a.shape[1]-1)//2
    sel=np.flatnonzero((b>=122)&(b<=134))
    if len(sel)<2: return
    v=a[sel,center-2:center+3].copy()
    v[:,:,0]-=.122
    if slot!='vest':v[:,:,0]-=.226
    uvx=np.linspace((design%4+.013)/4,(design%4+.987)/4,v.shape[1])
    uvy=1.-(design//4+np.linspace(.98,.02,v.shape[0]))/4
    u,w=np.meshgrid(uvx[::-1],uvy)
    with link('vest',1):skin('label',v,True,np.stack([u,w],-1))
def jacket(style):
    m=style.coat;panel=style.yoke;shade=style.pant
    def core(p):
        v=fade(p[:,2],91.,108.)
        return {'belt':1.-v,'vest':v}
    with link('belt'):
        stack(shade,[(81.87,9.487,15.853,-1.159),(85.84,12.08,19.448,-1.368),
            (89.69,13.62,20.063,-1.269),(96.134,13.557,19.765,-.976),
            (101.07,12.28,18.794,-.661),(105.32,12.11,17.62,-.238)],22,.886,.392)
        stack('midnight',[(95.414,12.734,18.52,-.571),(100.33,12.12,18.67,-.324)],24,.866)
        B('tool',12.032,.0,96.99,.751,5.872,2.867,.351)
        if style.id in [1,3,4,5,6]:
            # Belt radio and push-to-talk button on the rear quarter.
            with local([-7.71,-17.583,94.427],-114.):
                B('protector',0,0,0,6.071,7.747,16.535,.671)
                Z('wire',-.29,-2.34,11.913,10.673,.625,6)
                Z('rubber',1.03,1.906,8.441,2.511,1.,8)
                B('amber',-.121,-4.02,2.657,2.768,.613,4.131)
                for j in range(5):B('rubber',3.147,0,5.786-j*1.044,.451,5.22,.446)
    with link(core):
        # Tailored jacket with relaxed waist, shoulder yoke and banded hem.
        if style.hivis:
            cloth=style.hivis
            stripes=[(97.06,tint(m,.776)),(97.53,tint(m,.52)),(98.14,'hem'),
                (98.817,tint(cloth,.767)),(105.63,cloth),(109.724,'reflective'),
                (113.82,cloth),(117.88,'reflective'),(149.233,cloth),(150.384,panel)]
        else:
            stripes=[(97.06,tint(m,.776)),(97.53,tint(m,.52)),(134.6,m),
                  (135.2,style.trim),(137.43,'reflective'),(150.384,panel)]
        profile=[(92.754,14.591,21.866,-.574),(94.184,14.937,21.933,-.393),(96.07,14.826,21.554,-.307),(98.91,14.581,20.856,-.242),
           (100.73,14.861,20.636,.125),(102.44,15.307,20.585,-.101),(104.34,15.55,20.149,-.431),
           (107.73,14.892,19.63,-.092),(109.18,14.106,18.849,.246),(111.46,14.543,18.936,.338),
           (114.16,14.102,18.758,.154),(117.61,14.934,19.262,-.126),(122.23,15.24,19.779,-.253),
           (127.66,15.72,20.848,-.401),(133.18,16.04,21.538,-.389),(136.554,15.593,22.319,-.203),
           (140.089,14.603,23.419,-.158),(143.49,13.172,23.144,-.241),
           (146.07,11.477,21.715,-.468),(148.184,9.711,17.218,-.278),(150.384,7.763,9.268,.11)]
        if style.hivis:
            profile=[(z,a+.697*(z>=98.91),b+.669*(z>=98.91),u) for z,a,b,u in profile]
        back=tailored(m,profile,stripes,44,.881,.361,style.id*.3,reflect=bool(style.hivis))
        # Flattened topstitching follows each yoke and the bottom seam.
        shell,h=back
        for z in [97.06,109.724 if style.hivis else 134.6,117.88 if style.hivis else 137.43]:
            edge=shell[np.argmin(abs(h-z))]
            web(tint(style.hivis or m,.713),edge,.076,4)
        # Work shirt and collar stand above a dark rib-knit inner collar.
        stack('midnight',[(146.69,9.552,9.493),(151.462,7.544,8.974),(153.748,6.752,7.455)],22,.896)
        stack(panel,[(148.996,10.732,11.146),(151.312,9.626,10.854),(154.435,8.617,9.652)],24,.97,.387,style.id*.17,False,30.,330.)
        for s in [-1,1]:
            p=[[11.821,1.489*s,145.886],[11.394,7.949*s,142.67],[7.294,9.268*s,150.487],[8.305,4.334*s,153.074]]
            face(tint(panel,1.23),p)
            face(panel,p[::-1]);web('hem',[p[0],p[1],p[2]],.221)
            chest(back,s,style)
            # Side slash pocket welts set into the fabric.
            pa=panel_grid(back,99.016,110.214,4.463*s-.272,4.463*s+.272,.138)
            skin(tint(m,.731),pa,True)
            web('hem',pa[:,1],.176,5)
            web('stitch',pa[:,0],.068,4)
        zstrip=panel_grid(back,94.184,146.07,-.327,.327,.129)
        skin('hem',zstrip,True)
        line=zstrip[:,1]+np.array([.094,0.,0.])
        web('tool',line,.132,5)
        for col in [0,-1]:web(tint(m,.761),zstrip[:,col],.124,5)
        knob=line[-3]
        with local(knob,4.,1):
            B('tool',.35,0,0,.83,1.17,1.766,.179)
            with local([.966,.104,-1.561],-19.,1):B('steel',0,0,0,.313,.724,2.334,.118)
    if not style.hivis:
        with link('vest',1):
            embroidered(36 if style.id==8 else style.id,
                panel_grid(back,122.449,128.345,-4.519,-1.531,.592))
        stamp_back(37 if style.id==8 else 8+style.id%8,back,'vest')
def arms(s,style):
    sk=side(s)
    def bend(p):
        t=fade(p[:,2],104.1,119.2)
        join=fade(p[:,2],131.6,150.47)*(.233+.74*(1.-fade(s*p[:,1],16.384,27.118)))
        return {'arm'+sk:t-join,'sleeve'+sk:1.-t,'vest':join}
    with local([0,s*Arm,0]):
        with link(bend):
            m=style.coat
            outer,h=tailored(m,[(83.438,4.316,4.203),(84.523,4.524,4.511),(87.658,4.242,4.266),(90.369,4.786,4.767),
              (90.842,5.376,5.219),(91.328,5.759,5.47),(92.783,5.091,5.114),(94.417,5.953,5.858),
              (95.47,6.185,5.925,.118),(96.912,5.774,5.564,-.234),
              (98.838,6.101,5.956),(101.169,6.263,6.046,-.163),(105.411,6.601,6.312,-.611),
              (108.634,6.367,6.152,-.702),(110.22,6.999,6.699,-.894),(113.15,6.727,6.319,-.916),
              (114.51,6.042,6.382,-.445),(115.945,6.966,6.744,-.273),(118.119,6.459,6.29),
              (123.113,7.107,6.755),(127.144,7.717,7.282),(131.707,7.884,7.622),
              (135.624,8.344,8.016),(140.386,8.847,8.156),(143.513,8.924,7.573,.016,-s*.477),
              (146.222,7.342,6.212,-.47,-s*1.642),(148.586,5.686,5.684,-.41,-s*3.213),(149.55,3.037,3.91,-.476,-s*5.392)],
              [(84.14,tint('hem',1.48)),(87.294,'hem'),(87.776,'stitch'),(90.437,'hem'),
                (129.292,m),(130.158,style.trim),(132.622,'reflective'),(149.55,style.yoke)],
                24,.934,.407,s+style.id*.794)
            # Two flat-felled seams run along the cloth and follow the bend.
            for ix,base,high in ((6*s,91.328,146.222),(12,92.783,143.513)):
                t=(h>=base)&(h<=high)
                seam=outer[t,ix%24,:].copy()
                web(tint(m,.687),seam,.092,5)
                edge=(outer[t,(ix+1)%24,:]-seam)*.145
                web(tint(m,1.127),seam+edge,.045,4)
            for z in (90.369,129.292,132.622):
                web(tint(m,.85),outer[np.argmin(abs(h-z))],.062,4)
            # Shoulder line follows the inset and underarm turn.
            inset=outer[np.argmin(abs(h-140.386)):,-6 if s>0 else 6,:]
            web(tint(style.yoke,.624),inset,.095,4)
        hands.glove(s,style)
def discs():
    def shape(k,x,y,sx,sy):
        with link(k,2):
            add('rubber',[[x-sx,y-sy,0],[x+sx,y-sy,0],[x+sx,y+sy,0],[x-sx,y+sy,0]],
              [[0,1,2,3]],False,uv=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)])
    shape('ground',0,0,53.,55.)
    for s in [-1,1]:shape('shade'+side(s),5.,s*Leg,24.,13.81)
def collect(ao=True):
    assert len(g.parts)==len(skinning)==len(sections),(len(g.parts),len(skinning))
    p=np.vstack([v[0] for v in g.parts])
    st=np.cumsum([0]+[len(v[0]) for v in g.parts[:-1]])
    q=np.vstack([v[1]+i for i,v in zip(st,g.parts)]).astype('i')
    a=np.vstack([v[2] for v in g.parts])
    ids=np.repeat(sections,[len(v[1]) for v in g.parts]).astype('i')
    sm=np.repeat([v[4] for v in g.parts],[len(v[1]) for v in g.parts])
    g.parts.clear()
    shade=np.ones(len(p),'f')
    if ao:
        # Static visibility in bind pose. Cap the radius so the opposite limb
        # does not carry a dark patch away when the person turns or reaches.
        from bake_cast import geom,query
        idx=q[ids==0]
        tri=p[np.vstack([idx[:,[0,1,2]],idx[:,[0,2,3]]])]
        scene=geom(tri)
        v=p[q]
        face=np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0])
        face/=np.maximum(1.e-8,np.linalg.norm(face,axis=1,keepdims=True))
        normals=np.zeros_like(p)
        np.add.at(normals,q,face[:,None,:])
        normals/=np.maximum(1.e-8,np.linalg.norm(normals,axis=1,keepdims=True))
        startpts=p+.029*normals
        total=np.zeros(len(p),'f');occ=total.copy()
        for j in range(28):
            z=(j+.5)/14.-1;theta=2.39996*j;r=math.sqrt(1-z*z)
            ray=np.array([cos(theta)*r,sin(theta)*r,z],'f')
            w=(normals@ray).clip(0,1)*(.688+max(0,z))
            sel=np.flatnonzero(w>.004)
            if not len(sel):continue
            org=startpts[sel]
            res=query(scene,org,np.broadcast_to(ray,org.shape))
            td=np.where(res['primID']>=0,res['tfar'],1.e4)
            wt=.536*np.exp(-td.clip(0,63)/5.4)+.464*np.exp(-td.clip(0,33)/1.24)
            occ[sel]+=wt*w[sel];total[sel]+=w[sel]
        shade=(1.-occ/np.maximum(.001,total)).clip(.13,1.)
    attrs=np.column_stack((a[:,:3],shade,a[:,3:])).astype('f')
    assert np.isfinite(attrs).all()
    slots=np.array(['SFCloth','SFTrace','SFShadow','SFLens'][:ids.max()+1])
    return dict(p=p,q=q,ids=ids,sm=sm,a=attrs,bones=np.array(names),rest=np.array(list(rig.values()),'f'),
      weights=np.vstack(skinning).astype('f'),slots=slots,uv=a[:,:2].copy())
# Clothing belongs to the site. Identity, build and station belong to the worker.
uniform=dict(hat='hat',coat='denim',yoke='midnight',pant='midnight',
             trim='reflective',hivis='safety',muffs=1)
styles=[
   ('Press',   'CP-03','성형',    1.003,'skinA',1.,1),
   ('Runner',  'LG-01','공정 물류',.979,'skinB',.949,0),
   ('Quality', 'QC-01','품질 검사',.946,'skinB',.924,1),
   ('Dispatch','LG-02','이송',    1.032,'skinC',1.062,1),
   ('Packing', 'PK-01','포장',     .965,'skinA',.947,0),
   ('Service', 'MT-02','정비',    1.014,'skinD',1.044,0),
   ('Assembly','AS-03','조립',     .958,'skinB',.958,1),
   ('Line',    'CP-04','성형',    1.022,'skinA',1.019,0),
   ('First',   'CP-01','성형',     .995,'skinC',.977,1)]
def getstyle(num):
    fields='code station title height skin face mask'.split()
    return SimpleNamespace(id=num,**uniform,**dict(zip(fields,styles[num])))
def person(style,tools=None,ao=True):
    begin_rig(avatar())
    pants(-1,style);pants(1,style)
    jacket(style)
    arms(-1,style);arms(1,style)
    ppe(style)
    discs()
    if tools:tools(style)
    body=collect(ao)
    body['p']*=style.height;body['rest']*=style.height
    return body
if __name__=='__main__':
    import time,sys
    # crew_hands.glove uses the active geometry registry. Running the generator
    # as a script must not create a second, uninitialised registry on import.
    sys.modules.setdefault('crew_skin',sys.modules[__name__])
    ids=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else list(range(len(styles)))
    for num in ids:
        st=getstyle(num)
        start=time.monotonic()
        b=person(st)
        print(st.code,len(b['p']),len(b['q']),b['p'].min(0),b['p'].max(0),b['rest'].shape,'weights',b['weights'].shape,'seconds',round(time.monotonic()-start,2),flush=True)
        np.savez(cache/('face'+st.code+'.npz'),**b)

