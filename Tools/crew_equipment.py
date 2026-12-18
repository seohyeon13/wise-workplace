"""Mechanical staging for the demonstrated UB-2410 trace, in shop coordinates."""
from crew_ik import *
import copy
from PIL import Image,ImageDraw,ImageFont
# Local paper artwork is printed once, independent of the OS at runtime.
def atlas(ver,workwear=False):
    img=Image.new('RGB',(2048,3200),'#e8e8db')
    draw=ImageDraw.Draw(img)
    @functools.lru_cache(None)
    def font(sz):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',sz)
    navy='#112e44';paper='#f0eee4';light='#d4dddb';dark='#0f202c';orange='#d45825';mint='#58cca8';ochre='#e8ad42'
    for k in range(40):
        x=k%4*512;y=k//4*320
        def rect(a,b,c,d,col):draw.rectangle((x+a,y+b,x+c,y+d),fill=col)
        def txt(a,b,s,n=30,col=dark,align='mm'):draw.text((x+a,y+b),s,font=font(n),anchor=align,fill=col)
        def barcode(a,b,w,h):
            seed=48+k
            while a<w:
                e=2+seed%7
                rect(a,b,a+e,b+h,dark);a+=e+3+seed%3;seed=seed*13%53
        if workwear and k<4:
            rect(0,0,511,319,'#24594f' if k==0 else navy)
            if k==0:
                for row in [34,284]:
                    for col in (27,484):
                        draw.ellipse((x+col-9,y+row-13,x+col+9,y+row+13),fill=light)
                # The overhead plate has a 4.22:1 aspect. Compensate for
                # the atlas cell ratio when printing the Hangul glyphs.
                face=Image.new('RGB',(1140,270),'#24594f')
                ImageDraw.Draw(face).text((570,117),'가이드 롤러 조립',font=font(131),fill=paper,anchor='mm')
                img.paste(face.resize((450,283),Image.Resampling.LANCZOS),(x+31,y+19))
            elif k==1:
                face=Image.new('RGB',(1260,290),navy)
                dig=ImageDraw.Draw(face)
                dig.text((37,131),'AS-03',font=font(139),fill=ochre,anchor='lm')
                dig.text((1190,132),'가이드 롤러',font=font(130),fill=paper,anchor='rm')
                img.paste(face.resize((512,320),Image.Resampling.LANCZOS),(x,y))
            elif k==2:
                rect(0,0,511,88,'#255559')
                txt(24,43,'AS-03   /   롤러 체결',42,paper,'lm')
                txt(121,182,'01',59,ochre);txt(384,182,'02',59,ochre)
                rect(182,179,315,186,light)
                txt(256,268,'고정 나사   ·   2개',44,paper)
            else:
                txt(256,95,'외폭 기준',73,paper)
                txt(256,223,'160.0',104,mint)
        elif workwear and k in (4,16):
            rect(0,0,511,319,dark)
            rect(14,14,497,88,navy)
            txt(254,48,'LG-01   /   검사 입고' if k==16 else 'LG-02   /   포장 인계',38,light)
            txt(256,140,'UB-2410',76,mint)
            rect(39,204,472,295,paper)
            barcode(57,213,446,71)
        elif workwear and (8<=k<16 or k==37):
            # One sewn tab family across the company. Two lines at reading
            # size replace the tiny rights line and role-specific colours.
            st=getstyle(8 if k==37 else k-8)
            rect(0,0,511,319,'#101f2f')
            rect(12,10,499,309,'#253b4d')
            rect(16,15,495,304,'#10253b')
            txt(87,80,'SF',76,'#e8f0f4')
            rect(160,36,171,127,'#ff8a3b')
            txt(331,79,st.station,94,'#f4f8fb')
            rect(39,148,472,153,'#698398')
            txt(256,221,st.title,99 if len(st.title)>3 else 114,'#f6fbff')
        elif k in [32,33]:
            rect(0,0,511,319,paper)
            rect(0,0,511,73,navy)
            txt(28,35,'출하 검사 완료     /     '+('B–04' if k==32 else 'B–07'),34,paper,'lm')
            txt(32,124,'BR–0412',57,dark,'lm')
            txt(480,124,'48 EA',29,dark,'rm')
            txt(32,190,'LOT  126 P5–%s    /    SHIFT A'%(k-21),28,dark,'lm')
            barcode(36,221,466,71)
        elif k==38:
            rect(0,0,511,319,'#171c1d')
            rect(19,17,174,302,'#d89014')
            txt(95,122,'18',103,dark)
            txt(93,251,'V',49,dark)
            txt(339,93,'4.0 Ah',74,paper)
            txt(339,211,'LI–ION',55,light)
            rect(198,278,465,287,'#e0a126')
        elif k==39:
            rect(0,0,511,319,paper);rect(0,0,511,97,'#a5391a')
            txt(256,48,'위 험',58,paper)
            txt(256,200,'손 끼임 주의',63,dark)
            rect(23,274,486,288,'#a5391a')
        elif k in [36,37]:
            rect(0,0,511,319,navy if k==37 else paper)
            rect(0,0,511,80,'#134976')
            txt(29,41,'SF   /   CP–01',41,paper,'lm')
            txt(249,178,'성형',86,paper if k==37 else dark)
            rect(29,264,477,271,'#a9bbbb')
            txt(37,287,'SA F E   F A C T O R Y     ·     CP–01',18,light if k==37 else navy,'lm')
        elif k<16:
            st=getstyle(k%8)
            tint=['#15549a','#355341','#325049','#995031','#375876','#954328','#204c78','#385967'][k%8]
            label=['CP–03','LG–01','QC–01','LG–02','PK–01','MT–02','AS–03','CP–04'][k%8]
            rect(0,0,511,319,tint if k>7 else paper)
            rect(0,0,511,80,navy if k>7 else tint)
            txt(29,41,'SF   /   '+label,41,paper,'lm')
            txt(249,178,st.title,86,paper if k>7 else dark)
            rect(29,264,477,271,'#a9bbbb')
            txt(37,287,'SA F E   F A C T O R Y     ·     '+label,18,light if k>7 else tint,'lm')
        elif k in [16,17,18,34,35]:
            progress={17:0,34:1,35:2,18:3}.get(k,0)
            rect(0,0,511,319,dark)
            rect(19,20,492,72,navy)
            txt(32,45,'SHIFT     A    /    '+('LINE  03' if k==16 else 'MT   02'),29,light,'lm')
            if k==16:
                txt(256,140,'UB–2410',68,mint)
                rect(39,213,470,292,paper);barcode(57,225,440,54)
            else:
                txt(32,107,'CP–02   /   작업 기록',37,paper,'lm')
                for j,task in enumerate(['전원 차단','잠금 확인','표지 부착']):
                    y1=163+j*49
                    ready=j<progress
                    rect(34,y1-14,58,y1+11,mint if ready else '#365666')
                    txt(72,y1,task,26,paper,'lm')
                    if workwear:
                        rect(217,y1-1,301,y1+1,'#365666')
                        draw.ellipse((x+311,y+y1-16,x+339,y+y1+12),outline='#80bdca',width=2)
                        txt(325,y1-3,'i',21,light)
                    txt(470,y1,'확인' if ready else '대기',27,mint if ready else ochre,'rm')
        else:
            title,tag=[
             ('검사 대기','01   /   IN'),('검사 완료','02   /   OUT'),('제품 측정','QC   /   UB-2410'),
             ('검사품 인수','PK   /   01'),('초품 포장','PK   /   02'),('가공 중','CP   /   03'),
             ('이송대','UB-2410'),('끼임 주의','손 접근 금지'),('L126–3B','UB-2410   /   01'),
             ('160.0','mm   /   QC'),('공정 확인','UB   /   CP-03'),('검사표','QC   /   LOT'),
             ('조립 03','AS   /   03'),('UB–2410','CP–03   /   U')][k-19]
            col=orange if k in [19,24,26] else '#105e56' if k in [20,22,23,27] else navy
            rect(0,0,511,319,paper);rect(0,0,511,93,col)
            txt(30,47,tag,39,paper,'lm');txt(256,191,title,77,dark)
            if k in [27,29,30,31]:barcode(44,254,321,36)
            else:rect(32,278,477,284,col)
    name='T_Workwear'+ver
    img.save(folder/(name+'.png'))
    return name
def mark(i,x,y,z,w,h,sign=-1):
    with link('root',1):label_patch(i,[x,y,z],w,h,sign)
def bench(center,dims,level,hue,with_turn=False):
    x,y=center;w,d=dims
    with local([x,y,0]):
        with link('root'):
            B('zinc',0,0,level-1.717,w,d,3.39,.46)
            B('rubberized',0,0,level-.066,w-1.13,d-1.21,.132,.034)
            for s in [-1,1]:
                for t in [-1,1]:
                    u=(w/2-5.1)*s;v=(d/2-5.1)*t
                    foot(u,v,r=4.811)
                    B(hue,u,v,level*.5,4.506,4.533,level-7.36,.334)
                    B('frame',u,v,6.733,5.711,5.619,2.631,.224)
                B(hue,u,0,level-6.69,4.972,d-5.285,6.72,.225)
                B(hue,0,v,level-6.69,w-9.24,4.927,6.72,.214)
                B('slate',u,0,23.37,4.861,d-6.216,3.683,.196)
                for z in [23.37,level-6.631]:
                    for a in [-1,1]:bolt(u+a*2.3,v,z,.761,0,a)
            B('tool',0,0,25.923,w-13.6,d-12.48,1.469,.176)
            for j in range(2):
                B('slate',0,0,27.191+j*1.744,w-14.5,d-19.55,1.119,.306)
                for s in [-1,1]:B('poly',(w/2-7.487)*s,0,28.723+j*1.706,.591,d-19.541,2.335)
def receive():
    bench((682.5,977.5),(51,69),91.2,'teal')
    with link('root'):
        for j,y in enumerate([960,995]):
            for s in [-1,1]:
                B('tool',680.26,y+s*10.081,91.894,15.22,.698,1.382,.098)
                B('zinc',686.671,y+7.63*s,92.067,.977,3.206,1.738,.116)
            B('frame',656.711,y,84.393,.667,21.62,9.511,.242)
            for sg in [-1,1]:X('nickel',656.187,y+sg*9.589,84.393,.428,.474,7)
        Z('frame',691,977.5,97.011,11.598,1.371,10)
        Z('tool',691,977.5,102.138,2.531,3.636,14)
        Z('protector',691,977.5,106.221,6.35,3.11,14)
        Z('abs',691,977.5,110.611,1.536,3.518,14)
        for j in range(3):Z('slate',691,977.5,104.622+2.096*j,.18,3.24,14)
        B('frame',704.,977.5,91.86,4.,68.,1.311,.134)
    mark(19,656.352,960,84.393,17.281,8.876)
    mark(20,656.352,995,84.393,17.281,8.876)
def pack():
    bench((716.,-1133.),(54,113),88.2,'ocean')
    with link('root'):
        for s in [-1,1]:
            B('tool',706.,-1163.+s*10.721,88.959,15.63,.817,1.565,.137)
        for i in range(7):
            Y('zinc',694.1+7.271*i,-1102.,88.439,37.422,1.01,8)
        for s in [-1,1]:
            B('tool',716.,-1102.+s*20.813,89.213,52.23,2.053,2.252,.221)
        for y in [-1163,-1102]:
            B('case',688.68,y,81.225,.767,30.33,11.376,.303)
            for s in [-1,1]:X('steel',688.062,y+s*13.943,81.225,.535,.427,7)
    mark(22,688.264,-1163.,81.225,25.239,10.125)
    mark(23,688.264,-1102.,81.225,25.239,10.125)
def station():
    # Guarded loading cassette outside CP–03. Hands stay on the aisle side.
    with link('root'):
        for s in [-1,1]:
            y=115+s*19.376
            B('tool',-570.66,y,92.543,53.64,4.621,4.576,.354)
            B('zinc',-574.1,y,95.464,60.71,3.541,1.168,.167)
            B('frame',-559.5,y,90.139,24.1,6.177,3.538,.364)
            B('amber',-546.63,115+s*28.448,89.762,16.872,18.,8.393,.852)
            B('slate',-546.63,115+s*28.448,93.63,13.407,14.17,1.414,.46)
            Z('wire',-546.63,115+s*28.448,94.77,1.931,3.575,16)
            for x in (-550.,-574.,-591.):Z('tool',x,y,96.269,.663,.839,6)
            # The side cheeks tie the shield to the existing press upright.
            y=115+s*34.248
            B('frame',-579.214,y,115.06,3.66,4.641,51.06,.439)
            B('amber',-578.41,y,116.187,3.676,4.011,50.297,.34)
            B('steel',-586.801,y,139.,15.502,3.85,3.84,.177)
            tube('steel',[-587.,115+s*24.,72.894],[-552.,115+s*23.,89.65],1.84,9)
            for z in (96.,136.):bolt(-576.46,y,z,.921,0,1)
            for j in range(4):
                B('frame',-593.76,y,101.37+9.991*j,28.615,1.361,1.335)
            for j in range(6):Z('slate',-606.1+4.517*j,y,118.6,40.1,.483,6)
        B('amber',-578.739,115.,140.582,4.5,70.859,4.797,.417)
        B('protector',-579.476,115.,105.266,3.884,66.526,2.421,.244)
        B('frame',-546.461,115.,89.053,11.21,42.811,6.167,.54)
        B('poly',-581.,115.,134.55,2.71,66.224,7.669,.286)
        for j in range(13):
            with local([-579.59,85.79+4.812*j,134.55],-26,0):B('amber',0,0,0,.228,2.566,7.5)
        Z('frame',-575.87,147.66,142.25,5.434,2.456,11)
        Z('protector',-575.87,147.66,147.54,6.81,2.44,12)
        Z('abs',-575.87,147.66,151.091,1.25,2.74,12)
    with link('root',3):
        B('lens',-579.719,115.,117.367,.48,64.586,23.71,.131)
    mark(25,-540.825,115,89.143,17.715,5.17,1)
    mark(26,-579.31,115,134.59,17.37,7.591,1)
def rigged(cycle):
    joints={'root':[0.,0.,0.]}
    # Parts on several stations are one small rig, keeping the material physically unique.
    for name,obj in cycle.props.items():
        visible=np.flatnonzero(obj.scale[:,0]>.5)
        joints[name]=obj.xyz[visible[0]].copy()
    begin_rig(joints)
    def bone(key):
        @contextmanager
        def sub():
            with link(key):
                with local(joints[key]):yield
        return sub()
    for suffix in ['','01','04']:
        with bone('blank'+suffix):blank('galv',5)
        with bone('formed'+suffix):bracket('galv',5)
        for s in [-1,1]:
            with bone('cap'+side(s)+suffix):
                Z('emerald',0,0,0,1.892,2.6,18)
                ring('nickel',[0,0,-.677],2.523,2.781,.341,2,18)
        with bone('lamp'+suffix):Z('amber',0,0,0,5.986,2.574,16)
        with bone('shoe'+suffix):
            # At bottom dead centre the punch fits inside the two folded flanges.
            B('nickel',0.,0.,2.576,11.2,14.776,5.151,.341)
            B('steel',0.,0.,6.711,26.,36.,3.118,.378)
            B('tool',.87,0.,10.427,31.85,42.314,4.361,.414)
            B('wire',.726,0.,12.771,30.98,41.941,.57)
            B('rust',6.261,0.,15.68,21.279,42.697,5.41,.688)
            B('slate',0.,0.,20.84,30.728,36.699,8.493,.916)
            for y in [-16.8,-10.,10.,16.8]:
                bolt(16.887,y,10.272,1.092,0,1)
                bolt(16.952,y,15.663,.907,0,1)
            Z('tool',0.,0.,28.183,13.81,12.382,20)
            for s in [-1,1]:
                Z('nickel',7.93,15.16*s,26.118,18.62,2.38,12)
                Z('wire',7.93,15.16*s,20.542,1.272,2.947,12)
                B('nickel',16.731,11.32*s,9.366,.208,15.842,.491,.067)
        with bone('nest'+suffix):
            B('tool',0,0,-.384,14.82,31.472,.768,.089)
            for s in [-1,1]:
                B('slate',0,s*15.699,-.911,16.,3.121,1.821,.18)
                B('zinc',0,s*15.699,.033,11.8,2.533,.296,.079)
                B('steel',-5.692,s*3.16,.432,1.242,2.669,.864,.082)
                Z('nickel',1.27,s*15.66,.216,.263,.662,7)
            B('case',0,0,-1.353,15.41,25.63,1.345,.125)
        with bone('door'+suffix):
            B('frame',0,0,3.829,1.213,39.869,7.458,.173)
            for i in range(7):
                with local([.618,-16.54+i*5.52,3.77],-18,0):B('amber',0,0,0,.126,2.481,6.734)
    if 'marker' in cycle.props:
        from workcell_parts import moving
        moving(bone)
        from shift_duties import reader_geometry
        reader_geometry(bone)
    for k,r,col in [('accepted',3.275,'emerald'),('inspection',3.265,'amber')]:
        with bone(k):Z(col,0,0,0,5.986,r,16)
    def tub():
        B('stock2',0,0,-.142,22.33,27.622,.283,.067)
        B('paper',0,0,-.027,20.77,26.831,.054)
        for s in [-1,1]:
            B('fold',10.978*s,0,4.111,.411,27.627,8.547,.081)
            B('stock',0,13.621*s,4.083,21.949,.386,8.48,.091)
            B('paper',0,10.837*s,.491,19.343,4.741,.978,.161)
        B('stock',0.,0.,-.761,22.863,28.027,1.11,.198)
    def cover(s):
        B('stock2',0,-6.812*s,0,22.246,13.639,.546,.127)
        B('fold',0,-12.557*s,.024,22.24,1.674,.588,.073)
    with bone('box'):tub()
    with bone('newBox'):
        tub()
        for s in (-1,1):
            with local([0.,s*13.79,8.291],-s*101.,0):cover(s)
    for s in [-1,1]:
        with bone('lid'+side(s)):cover(s)
    with bone('seal'):
        B('tape',6.,0.,-.043,22.381,4.611,.127,.043)
    with link('seal',1):
        with local(joints['seal']):label_patch(27,[6.,4.663,.023],8.949,5.044,axis=2)
    with bone('driverBit'):
        Z('steel',0,0,.472,1.077,.316,6)
        Z('nickel',0,0,3.872,5.886,.406,6)
        Z('slate',0,0,6.663,1.12,.637,8)
        Z('zinc',0,0,7.986,1.862,1.141,14)
        for j in range(10):
            with local([0.,0.,7.916],36.*j,2):
                B('amber' if j==1 else 'tool',1.122,0.,0.,.073,.205,1.373,.034)
    with bone('driver'):
        # Inline tool with a two-part rubber overmould and a rotating chuck.
        Z('rubber',0,0,9.44,1.37,1.532,16)
        Z('frame',0,0,12.064,4.351,2.27,18)
        for j in range(4):Z('zinc',0,0,10.127+.781*j,.124,2.302,18)
        for j in range(18):
            with local([0.,0.,13.329],20.*j,2):
                B('wire',2.249,0.,0.,.144,.416,1.247,.047)
        Z('teal',0.,0.,19.225,10.171,2.124,20)
        Z('rubber',0.,0.,19.457,8.719,2.168,20)
        for j in range(20):Z('slate',0.,0.,15.357+.421*j,.078,2.208,20)
        for j in (-1,1):
            B('teal',0.,j*2.133,19.413,.933,.165,9.75,.072)
        Z('frame',0.,0.,24.582,.96,2.274,18)
        Z('teal',0.,0.,26.471,3.366,2.522,18)
        for j in range(12):
            with local([0.,0.,26.863],30.*j,2):
                B('slate',2.491,0.,0.,.141,.424,1.84,.061)
        Z('wire',0,0,28.61,1.27,2.536,18)
        Z('tool',0,0,29.477,.677,2.382,18)
        Z('rubber',0,0,29.865,.251,1.977,18)
        Z('emerald',0,0,29.996,.161,.636,12)
    b=collect(False)
    report={k:(q.xyz,q.mat,q.scale) for k,q in cycle.props.items()}
    return fmt(b,report,np.zeros(3))
def bench_end():
    pack()
    with link('root'):
        for i in range(5):Y('zinc',745.+7.271*i,-1102.,88.439,33.333,1.01,8)
        for s in [-1,1]:
            B('gray',761.641,-1102.+s*17.113,96.841,39.765,1.564,16.914,.213)
            B('ocean',761.187,-1102.+s*18.026,86.84,39.876,3.175,5.469,.378)
        B('ivory',762.111,-1102.,105.867,41.457,36.659,2.426,.375)
        for i in range(3):Y('zinc',779.+6.126*i,-1102.,88.438,33.333,1.01,8)
        for i in range(7):
            B('rubberized',743.12,-1116.1+4.692*i,96.496,.216,4.364,15.214,.047)
        for i in range(9):B('amber',741.272,-1117.2+3.744*i,105.441,.273,1.931,1.514)
def make_fixture(key,gen,ver,collision):
    begin_rig({'root':[0,0,0]})
    gen()
    data=collect()
    mn=data['p'].min(0);mx=data['p'].max(0);origin=np.rint(.5*(mn+mx));origin[2]=0.
    data['p']-=origin
    mesh='SM_Station'+key+ver
    # Static export uses the same four channels as the skinned garments.
    np.savez(cache/(mesh+'_ue.npz'),**data)
    return dict(mesh=mesh,origin=origin.tolist(),bounds=[mn.tolist(),mx.tolist()],collision=collision,slots=data['slots'].tolist())
def scene(ver='A',people=True):
    meta,report,cycle=run_people(ver,people)
    job='SK_ShiftTrace'+ver
    d=rigged(cycle)
    np.savez(cache/(job+'.npz'),**d)
    meta['Trace']=dict(mesh=job,origin=[0.,0.,0.],title='초품 이동과 공정 장치',slots=d['slots'].tolist())
    from workcell_parts import gauge as qc_gauge,fixture as fixture3
    fixtures={}
    for key,job,coll in [('Index',station,'box'),('Triage',receive,'box'),('Carton',bench_end,'complex'),('Gauge',qc_gauge,'none'),('Jig',fixture3,'none')]:
        fixtures[key]=make_fixture(key,job,ver,coll)
    for key,y in [('Index01',-910.),('Index04',621.)]:
        def neighbour():
            with local([0.,y-115.,0.]):station()
        fixtures[key]=make_fixture(key,neighbour,ver,'box')
    if ver>='D':
        import workshop_tools
        fixtures.update(workshop_tools.build(ver,make_fixture))
        import line_display
        instruments,graphics=line_display.build(ver,cache)
        fixtures.update(instruments)
    plate=atlas(ver,workwear=True)
    stages=[dict(start=a,end=b,taker=getstyle(k).code,source=s.tolist(),destination=p.tolist(),half_cm=half) for s,p,a,b,k,half in logistics]
    doc=dict(version=ver,period_s=SECONDS,fps=FPS,roles=meta,fixtures=fixtures,atlas=plate,handoffs=stages,ik=report)
    if ver>='D':doc['display']=graphics
    write(folder/'shift.json',doc)
    print('Saved',len(meta),'sequences and',len(fixtures),'stations')
if __name__=='__main__':
    import sys
    palette['case']=(.072,.084,.088,.268,.442)
    scene(sys.argv[1] if len(sys.argv)>1 else 'A')

