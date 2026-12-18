"""Inspect both bearing faces of a carried part across the entire route, in millimetres.
Evaluate the weighted positions, not just the bone origins. The stock edges are
designed to lie slightly inside the finger pads (compressed knit).
"""
from verify_drive import data,component,db,review,write,hand_points,stats
import numpy as np
def compare(role,t,at,until,half,part,suffix=''):
    origin,rot,scale=component(t,part+suffix)
    frames=np.arange(int(np.ceil(at*db['fps'])),int(np.floor(until*db['fps']))+1)
    assert np.min(scale[frames])>.95
    d=data(role)
    results={}
    for s,side in [(-1,'L'),(1,'R')]:
        gaps=[]
        other=[]
        separate=[]
        for j in range(0,len(frames),66):
            ix=frames[j:j+66]
            hand,names=hand_points(d,side,ix)
            local=(hand-origin[ix,None,:])@rot[ix]
            y=-s*local[:,:,0]-half
            x=local[:,:,1]
            z=local[:,:,2]
            thumb=np.char.startswith(names,'Thumb')
            digit=~thumb&~np.char.startswith(names,'glove')
            high=.2 if part=='blank' else 4.397
            edge=(abs(x)<4.998)&(z<=high)&(z>=0.)
            top=(abs(x)<4.998)&(y<0)&(y>-5.)
            # Shortest distance to the upper rim or vertical face of the end.
            dside=np.hypot(np.maximum(0,abs(x)-5.),np.maximum(0,np.maximum(-z,z-high)))
            diff=np.hypot(y,dside)
            gaps.extend(np.min(diff[:,digit],axis=1))
            inner=np.hypot(y+.2,dside) if part=='formed' else np.hypot(z-.2,np.maximum(0.,y))
            other.extend(np.min(inner[:,thumb],axis=1))
            penetration=np.where(edge&digit[None,:],np.maximum(0,-y),0.)
            separate.extend(penetration.max(axis=1))
        results[side]=dict(outside_mm=stats(10*np.array(gaps)),thumb_mm=stats(10*np.array(other)),
            compression_mm=stats(10*np.array(separate)))
    return dict(role=role,part=part+suffix,seconds=[at,until],frames=len(frames),hands=results)
def report():
    tr=data('Trace')
    rows=[]
    for r in db['handoffs']:
        half=r['half_cm']
        rows.append(compare(r['taker'],tr,r['start'],r['end'],half,'blank' if half>10 else 'formed'))
    for role,suffix,a,b,c,d in [('First','01',1.149,6.573,13.442,18.472),('Line','04',11.521,16.924,23.467,28.291)]:
        rows.append(compare(role,tr,a,b,12.,'blank',suffix))
        rows.append(compare(role,tr,c,d,8.,'formed',suffix))
    out=dict(version=db['version'],units='mm',metrics=['mean','95th percentile','maximum'],records=rows)
    for r in rows:
        f=r['hands']
        print(r['role'],r['part'],r['frames'],*[max(f[s][k][-1] for s in f) for k in ('outside_mm','thumb_mm','compression_mm')])
    out['frames_checked']=sum(r['frames'] for r in rows)
    out['worst']={k:max(r['hands'][s][k][-1] for r in rows for s in r['hands']) for k in ('outside_mm','thumb_mm','compression_mm')}
    print(out['frames_checked'],out['worst'])
    write(review/'hand-fit.json',out)
    assert max(out['worst'].values())<2.25,out['worst']
if __name__=='__main__':report()
