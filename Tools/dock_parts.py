"""Modelling helpers for the dock, including keyed rigid bodies and plate stock."""
from contextlib import contextmanager
import numpy as np
import flow_geo as g
from flow_geo import (local,box,B,X,Y,Z,tube,arc,cord,hose,ring,skin,face,bolt,rot,palette)
from crew_skin import begin_rig,link,collect,stack,bulb,label_patch
from crew_ik import fmt
from dock_motion import BASE,ts,mat3,series,mult,vec,cache,art
palette.update(
    sun=(.866,.383,.008,.097,.333),capGold=(.934,.538,.041,.08,.291),
    heat=(.69,.238,.013,.12,.322), stripe=(.031,.044,.063,.18,.382),
    tire=(.014,.016,.018,.006,.662),tread=(.025,.026,.028,.017,.673),
    darkRim=(.037,.051,.062,.42,.351),gun=(.108,.126,.134,.53,.401),
    hub=(.491,.513,.501,.48,.384), pad=(.017,.022,.031,.009,.725),
    link=(.086,.101,.105,.56,.415),pole=(.026,.065,.085,.237,.425),
    belt=(.034,.046,.061,.012,.761),pillar=(.089,.146,.183,.298,.414),
    charcoal=(.04,.054,.061,.028,.645),seam=(.019,.038,.047,.035,.614),
    dock=(.026,.188,.169,.111,.448),oyster=(.57,.605,.577,.05,.515),
    lightBlue=(.126,.372,.408,.143,.408),cobalt=(.038,.093,.184,.193,.372),
    cartonA=(.432,.251,.131,.018,.716),cartonB=(.541,.349,.189,.013,.711),
    kraft=(.593,.443,.276,.002,.789),foil=(.042,.219,.209,.12,.301),
    pile=(.367,.207,.109,.017,.711),marker=(.833,.566,.064,.012,.547),
    cold=(.49,.554,.612,.1,.41),rubrail=(.053,.065,.073,.067,.562),
    lamp=(.887,.944,.985,.02,.882),rotor=(1.,.28,.002,.1,.882),
    stoplight=(.963,.031,.008,.07,.882),dot=(.096,.927,.53,.09,.882),
    panelTint=(.088,.251,.27,.02,.617))
lightCodes=[palette[k] for k in ('lamp','rotor','stoplight','dot')]


def shadow(x,y,z,rx,ry):
    p=[[x-rx,y-ry,z],[x+rx,y-ry,z],[x+rx,y+ry,z],[x-rx,y+ry,z]]
    g.add('void',p,[[0,1,2,3]],uv=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)])


def sign(i,x,y,z,w,h,yaw=90.):
    with local([x,y,z],yaw):
        label_patch(i,[0.,0.,0.],w,h)


def placard(i,x,y,z,w,h,yaw=90.,rim='frame',depth=3.0):
    with local([x,y,z],yaw):
        B(rim,0,0,0,depth,w,h,min(.64,depth*.14))
        label_patch(i,[depth*.5+.103,0.,0.],w-1.4,h-1.28)
        for j in (-1,1):
            for k in (-1,1):
                X('zinc',depth*.5+.16,j*(w/2-1.23),k*(h/2-1.23),.24,.42,6)


class Rig:
    def __init__(self):
        self.rest={'root':np.zeros(3)}
        self.poses={}
        self.geometry=[]
        assert not g.parts
    @contextmanager
    def body(self,key='root',pos=None,rotation=None,rest=None):
        if key!='root':
            assert key not in self.rest,key
            m=np.broadcast_to(rotation if rotation is not None else np.eye(3),(len(ts),3,3)).copy()
            assert pos is not None
            p=series(pos)
            self.poses[key]=(p,m)
            self.rest[key]=np.asarray(rest if rest is not None else p[0])
        assert not g.parts
        with local(self.rest[key]):
            yield
        assert g.parts,key
        self.geometry.append((key,g.parts[:]))
        g.parts.clear()
    def assemble(self,ao=True):
        begin_rig(self.rest)
        for k,parts in self.geometry:
            for row in parts:
                a=row[2][0]
                slot=0
                if row[3]:
                    slot=2 if len(row[0])==4 and np.array_equal(a[:2],[0.,0.]) else 1
                elif a[-1]>.881 and a[-1]<.883:
                    slot=3
                with link(k,slot):g.parts.append(row)
        data=collect(ao)
        if len(data['slots'])==4:
            data['slots']=np.array(['SFCloth','SFTrace','SFShadow','DockGlow'])
        assert np.array_equal(np.unique(data['ids']),np.arange(len(data['slots']))),data['slots']
        assert np.isfinite(data['a']).all()
        return data
    def save(self,asset,ao=True):
        data=self.assemble(ao)
        low,high=data['p'].min(0),data['p'].max(0)
        props=dict(mesh=asset,origin=BASE.tolist(),slots=data['slots'].tolist(),
            vertices=len(data['p']),faces=len(data['q']),rest=[low.tolist(),high.tolist()])
        if self.poses:
            data=fmt(data,self.poses,np.zeros(3))
            file=cache/(asset+'.npz')
            props.update(bones=data['bones'].tolist(),frames=len(ts))
        else:
            file=cache/(asset+'_ue.npz')
        print('dock',asset,props['slots'],len(self.rest),'joints',len(data['p']),'vertices',flush=True)
        np.savez(file,**data)
        return props
