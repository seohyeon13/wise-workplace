"""QC-01 instrument graphics. Local station time, millimetres, centimetre paper."""
import numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from crew_skin import begin_rig,collect,link,g,folder
from steel_parts import spec
from workcell_motion import COLUMNS,ROWS,LOGS,check_points

@lru_cache(None)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
paper='#f9f7e9';green='#63edbb';amber='#ffc46c';ink='#182f3e';white='#f2f7f5';muted='#b3c9d0'
BG='#0d1b22'
def face(rev):
    img=Image.new('RGB',(2048,2048),BG)
    pen=ImageDraw.Draw(img)
    width,length,high=spec()['part_mm']
    cards=[
        ('영점 확인','0.00','mm','측정 준비',green),
        ('기준 외폭',f'{width:.1f}','mm','도면 기준',white),
        ('기준 길이',f'{length:.1f}','mm','도면 기준',white),
        ('기준 높이',f'{high:.2f}','mm','도면 기준',white),
        ('준비 기록','점검표','','준비 사항 확인',amber),
        ('공정 물류','이송 중','','성형 완료',amber),
        ('부품 도착','검사 대기','','입고 확인',amber),
        ('위치 확인','정반 배치','','시료 인수',amber),
        ('외폭 측정','','mm','측정 중',amber),
        ('측정 완료','160.0','mm','판정 중',amber),
        ('외폭 합격','160.0','mm','검사 완료',green),
        ('결과 기록','160.0','mm','검사표 작성',green),
        ('검사 완료','이송 중','','포장대로 이동',green),
        ('포장 인계','인수 완료','','이송 완료',green),
        ('인계 기록','확인 중','','점검표 작성',amber),
        ('대기','다음 부품','','초품 검사',muted)]
    for i,(status,value,units,detail,color) in enumerate(cards):
        x=i%4*512;y=i//4*320
        def rect(a,b,c,d,fg):pen.rectangle((x+a,y+b,x+c,y+d),fill=fg)
        def txt(a,b,text,n,fg,anchor='lm'):
            pen.text((x+a,y+b),text,font=font(n),anchor=anchor,fill=fg)
        rect(8,7,503,78,'#1c3b49')
        rect(8,7,18,78,color)
        txt(35,39,'QC-01',42,white)
        txt(478,38,status,40,color,'rm')
        if units:
            txt(34,148,value,104,white)
            txt(470,170,units,47,muted,'rm')
        else:txt(251,149,value,78,white,'mm')
        rect(22,225,488,227,'#406068')
        txt(29,254,'UB-2410',34,muted)
        txt(486,252,detail,31,color,'rm')
        rect(29,289,483,303,'#294654')
    # A separate display for the height stand.
    pen.rectangle((0,1280,511,1631),fill='#152329')
    pen.rectangle((18,1295,494,1374),fill='#26474e')
    pen.text((255,1331),'높이 기준',font=font(49),anchor='mm',fill=white)
    pen.text((32,1482),f'{high:.2f}',font=font(109),anchor='lm',fill=green)
    pen.text((474,1504),'mm',font=font(43),anchor='rm',fill=muted)
    pen.rectangle((24,1581,487,1595),fill='#42695d')
    # Millimetre readout with ten cells of equal width and a decimal point.
    for j in range(10):
        x=64*j+608
        pen.text((x+32,1343),str(j),font=font(104),fill=white,anchor='mm')
    pen.ellipse((1273,1378,1289,1394),fill=white)
    # Actual form dimensions are 200 x 260 mm. Each redrawn mark uses the
    # measured coordinates of the pen, with its own arrival and departure.
    ox=1472;oy=1280;w=576;h=756
    def page(x,y):return (ox+(y-893.)*w/20.,oy+(737.-x)*h/26.)
    pen.rectangle((ox,oy,2047,oy+h-1),fill=paper)
    pen.rectangle((ox+14,oy+18,ox+w-14,oy+115),fill=ink)
    pen.text((ox+w/2,oy+75),'초품 검사표',anchor='mm',font=font(51),fill=white)
    pen.text((ox+26,oy+150),'UB-2410',font=font(32),anchor='lm',fill=ink)
    pen.text((ox+w-26,oy+150),'QC-01',font=font(31),anchor='rm',fill=ink)
    for i,x in enumerate(ROWS):
        y0=page(x,903.)[1]
        pen.line((ox+22,y0-29,ox+w-22,y0-29),fill='#9badae',width=3)
        pen.text((ox+28,y0+10),('준비','측정','인계')[i],font=font(42),anchor='lm',fill=ink)
        for y in COLUMNS:
            u,v=page(x,y)
            pen.rectangle((u-42,v-26,u+42,v+39),outline='#52626c',width=3)
        pen.text((ox+27,y0+78),('게이지   /   영점   /   시료','외폭   160.0 mm     합격','이송   /   인수   /   기록')[i],
                 font=font(28),anchor='lm',fill='#4d6164')
    name='T_Inspection'+rev
    img.save(folder/(name+'.png'))
    return name

# Map the measured QC clock into the corresponding page. The three drawing
# checks share one time base with workcell_motion.check_points.
phase="""
float t=fmod(max(Clock,0.),120.);
float id=0.;
float reference=1.+fmod(floor(t/3.5),3.);
if(t<10.8) id=t<3.2?0.:reference;
else if(t<20.36) id=4.;
else if(t<43.908) id=fmod(t,8.)<4.?5.:reference;
else if(t<49.087) id=6.;
else if(t<53.33) id=7.;
else if(t<55.48) id=8.;
else if(t<57.63) id=9.;
else if(t<67.75) id=10.;
else if(t<78.59) id=11.;
else if(t<95.261) id=fmod(t,7.)<3.5?12.:10.;
else if(t<98.27) id=13.;
else if(t<103.23) id=14.;
else if(t<116.68) id=fmod(t,6.)<3.?13.:10.;
else id=15.;
"""
read_uv=phase+"""
float2 p=float2(Chart.x,1.-Chart.y);
if(p.x>3.5)return (float2(1474.,1282.)+saturate(p-float2(4.,0.))*float2(572.,752.))/2048.;
if(p.x>1.5)return (float2(3.,1283.)+saturate(p-float2(2.,0.))*float2(506.,346.))/2048.;
float2 px=clamp(p*float2(512.,320.),float2(3.,3.),float2(509.,317.));
float2 source=px+float2(fmod(id,4.)*512.,floor(id*.25)*320.);
if(id==8. && px.y>86. && px.y<214. && px.x>34. && px.x<325.){
    float opening=round(2815.-1215.*smoothstep(54.614,55.473,t));
    float q=px.x-34.;
    float digit=q<192.?floor(q/64.):3.;
    float value=fmod(floor(opening/pow(10.,3.-digit)),10.);
    float dx=digit==3.?q-223.:fmod(q,64.);
    source=float2(608.+value*64.+clamp(dx,1.,63.),1280.+px.y-86.);
    if(q>=192. && q<223.)source.x=1266.+q-192.;
}
return source/2048.;
"""
def ink_shader():
    # Work in paper coordinates for a submillimetre pen stroke. Conservative
    # filtering keeps small ink marks visible at gameplay distance.
    code=phase+"""
float3 rgb=Sheet.rgb;
if(Chart.x>3.5) {
    float2 xy=float2(737.-26.*(1.-Chart.y),893.+20.*(Chart.x-4.));
    float lineDist=100.;
"""
    for row in range(3):
        for col in range(3):
            stroke=check_points(row,col)
            for (a,x,y),(b,xx,yy) in zip(stroke,stroke[1:]):
                code+=f"""
    if(t>{a:.6f}){{
        float2 v=float2({xx-x:.6f},{yy-y:.6f});
        float2 q=xy-float2({x:.6f},{y:.6f});
        float progress=smoothstep({a:.6f},{b:.6f},t);
        lineDist=min(lineDist,length(q-v*clamp(dot(q,v)/dot(v,v),0.,progress)));
    }}"""
    return code+"""
    float f=clamp(.47*length(fwidth(xy)),.012,.122);
    rgb=lerp(float3(.007,.046,.145),rgb,smoothstep(.093-f,.093+f,lineDist));
} else if(Chart.x<1.5) {
    float progress=fmod(t/3.5,1.);
    if(id==5.)progress=saturate((t-22.326)/21.582);
    if(id==6.)progress=saturate((t-43.908)/5.179);
    if(id==7.)progress=saturate((t-49.087)/4.251);
    if(id==8.)progress=smoothstep(54.614,55.473,t);
    if(id==9.)progress=saturate((t-55.473)/2.157);
    if(id==10.||id==13.)progress=1.;
    if(id==12.)progress=saturate((t-68.722)/26.539);
    if(id==4.)progress=saturate((t-12.133)/8.223);
    if(id==11.)progress=saturate((t-67.747)/10.837);
    if(id==14.)progress=saturate((t-94.83)/8.393);
    float u=(Chart.x*512.-29.)/454.;
    if(u>0.&&u<progress&&Chart.y>.053&&Chart.y<.097)
        rgb=(id==10.||id==11.||id==13.)?float3(.156,.809,.501):float3(.94,.547,.135);
}
return rgb;
"""
def display(rev,cache):
    begin_rig({'root':[0.,0.,0.]})
    # Signed outward faces, one material, three UV coordinate regions.
    with link('root'):
        for n,(o,a,b) in enumerate([([751.08,909,136],[0,22.,0],[0,0,13.]),
            ([735.93,846.,120.],[0,8.,0],[0,0,5.5]),
            ([724.,903.,96.71],[0.,10.,0.],[13.,0.,0.])]):
            o,a,b=map(np.array,(o,a,b))
            g.add('label',[o-a-b,o-a+b,o+a+b,o+a-b],[[0,1,2,3]],False,
                    uv=np.array([(0.,0.),(0.,1.),(1.,1.),(1.,0.)])+[n*2,0])
    d=collect(False)
    mn=d['p'].min(0);mx=d['p'].max(0)
    o=np.rint(.5*(mn+mx));o[2]=0.
    d['p']-=o
    d['slots']=np.array(['QCRead'])
    mesh='SM_StationReadQC'+rev
    np.savez(cache/(mesh+'_ue.npz'),**d)
    return dict(mesh=mesh,origin=o.tolist(),bounds=[mn.tolist(),mx.tolist()],collision='none',slots=['QCRead'])
def build(rev,cache):
    return display(rev,cache),dict(atlas=face(rev),uv=read_uv,ink=ink_shader())
