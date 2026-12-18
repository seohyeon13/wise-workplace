"""Read actual game frames. Compare heading, compass, exits and the quiet/full HUD states."""
import json,math
from pathlib import Path
from PIL import Image
import numpy as np
base=Path(__file__).resolve().parents[1]
def data(f):return json.loads((base/f).read_text('utf8'))
def tile(path):
    with Image.open(path) as source:
        width,height=source.size
        diameter=min(344.,max(124.,min(width*.209,height*.286)))
        size=int(diameter+28)
        arr=np.asarray(source.convert('RGB').crop((width-size,height-size,width,height)),dtype='f')
    y,x=np.mgrid[:size,:size].astype('f')+.5-(size-13.-diameter/2)
    ui=np.clip(diameter/200.,.81,1.38)
    return diameter/2,x,y,ui,arr
def player_mask(path,entry):
    rad,x,y,ui,im=tile(path)
    cr,cg,cb=im.transpose(2,0,1)
    cyan=(cr<68)&(cb>177)&(cg>68)&(cg<218)&(np.hypot(x,y)<10.1*ui)
    total=cyan.sum()/(ui*ui)
    if entry is None:return total
    visible=entry['hud'] and not entry['map']
    if not visible:
        assert total<8.,(path.name,total)
        return dict(visible=False)
    assert total>=18.,(path.name,total)
    yaw=math.radians(entry['viewYaw'])
    c,s=math.cos(yaw),math.sin(yaw)
    white=(cr>164)&(cg>180)&(cb>180)
    north=(-c*.875,s*.875)
    nr=np.hypot(x-rad*north[0],y-rad*north[1])/ui
    assert (white&(nr<7.8)).sum()>=12*ui*ui,(path.name,nr.min())
    # Compare the shape of the inner blue triangle with the projected body yaw.
    a=math.radians(entry['bodyYaw']-entry['viewYaw'])
    nx,ny=math.sin(a),-math.cos(a)
    px,py=abs(x*ny-y*nx)/ui,(x*nx+y*ny)/ui
    err=np.maximum(.898*px+.425*py-4.63,-py-.467*px-3.6)
    arrow=(err<-1.17)
    overlap=(cyan&arrow).sum()/max((cyan|arrow).sum(),1)
    assert overlap>.57,(path.name,overlap)
    marker=(cr<100)&(cg>183)&(cb>95)&(cb<205)&(cg-cb>44)
    orange=(cr>180)&(cg>98)&(cg<210)&(cb<77)
    if entry['door']:
        assert (orange&(abs(np.hypot(x,y)/rad-.188)<.05)).sum()>9,(path.name,'no contact arc')
    checked=[]
    X,Y,_=entry['player']
    distance=max(2650.,min(4060.,2650.+.9*max(abs(X)-1200.,abs(Y+750)-2750.)))
    for k,d in data('SourceArt/Press/Campus/site.json')['access'].items():
        dx,dy=d['at'][0]-X,d['at'][1]-Y
        u=(dy*c-dx*s)/distance
        v=-(dx*c+dy*s)/distance
        if .24<math.hypot(u,v)<.76 and math.dist((u,v),north)>.208:
            hits=marker&(abs(x-u*rad)<ui*7.5)&(abs(y-v*rad)<ui*7.5)
            assert hits.sum()>=18*ui*ui,(path.name,k,hits.sum())
            checked.append(k)
    return dict(visible=True,arrowIoU=round(float(overlap),4),markers=checked,diameterPx=round(rad*2,2))
def validate(build=None):
    report={}
    root=base/'Review'/'Campus-Y01'
    views=data('Review/Campus-Radar.json')
    assert len(views)>=22
    for tag,row in views.items():report[tag]=player_mask(root/(tag+'.png'),row)
    north=tile(root/'radarNorth.png')
    pitch=tile(root/'radarTilt.png')
    valid=np.hypot(north[1],north[2])<north[0]*.765
    pitchErr=float(abs(north[-1][valid]-pitch[-1][valid]).mean())
    assert pitchErr<10.,pitchErr
    summary=dict(samples=len(report),pitchError=round(pitchErr,3),visible=sum(x['visible'] for x in report.values()),
             markers=sum(len(x.get('markers',[])) for x in report.values()),
             arrowIoU=min(x['arrowIoU'] for x in report.values() if x['visible']))
    if build:
        store=base/'Review'/('Operator-'+build)/'Campus'
        keys='start gate back gateEye ready front slide slideEye outside westReady westOutside occupied crossing assembly lobby hold5 hold6'.split()
        hidden='plan planShop campus garden'.split()
        for k in keys+hidden:
            amount=player_mask(store/(k+'.png'),None)
            assert amount>=17. if k in keys else amount<8.,(k,amount)
        summary.update(build=build,windowsVisible=len(keys),windowsHidden=len(hidden))
        (store.parent/'radar.json').write_text(json.dumps(dict(**summary,frames=report),indent=1),'utf8')
    print('Radar',summary)
    return summary
if __name__=='__main__':
    import sys
    validate(*(sys.argv[1:]))
