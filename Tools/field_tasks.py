"""Per-part contacts for all field activities. World coordinates and distances
are centimetres. Pickups, deposits and fitting steps have independent state
from the legal training mask. A box of universal controls is never created."""
from field_items import *
from action_pose import mount,rot2,show,path
from contextlib import contextmanager
from functools import lru_cache
import os
def specialist(n):
    """Choose the uniformed assistant before solving the arms and stance.
    Press and Line are the underlying mesh names. The actual trade is sewn
    on the vest by actions_team independently of the imported mesh name.
    """
    return 'Press' if n in (8,10,13,15,17,21,23) else 'Line'

def right(yaw=-90):return rot2(yaw)[:,1]
def face_unit(yaw=-90):return rot2(yaw)[:,0]
def offset(at,off,angle=0):return show(np.array(at)+rot2(angle)@off)
def by_side(at,forward,across=0,yaw=-90):return show(np.array(at)+face_unit(yaw)*forward+right(yaw)*across)
def mid(k,a):return [a[0],a[1],a[2]+mount(k)[2]]
def lowpost(x,y,z=0,w=74,h=94,tone='slat'):
    # The tools sit on an open trestle or are clipped to the machine frame.
    B(tone,x,y,z+h-2,w,33,4.,.64)
    for j in (-1,1):
        xx=x+j*(w/2-9.)
        B('rail',xx,y,z+h*.5,4.,6.4,h)
        B('iron',xx,y,z+2.8,9.,34.,5.6,.81)
        for s in (-1,1):Z('zinc',xx,y+s*12,z+6.12,1.28,1.47,6)
    B('saffron',x,y,z+h-25.,w-15.,5.,4.)
    hit(x,y,z+h/2,w,33,h,trace=3)
def table(x,y,z,h=87,w=143,d=58,yaw=0,base='rail',top='sand',role='bench'):
    with local((x,y,z),yaw):
        if role=='bench':workbench(0,0,0,w,d,h,base,top)
        elif role=='trestle':lowpost(0,0,0,w,h,base)
        elif role=='caddy':
            cart(0,0,0,w,d,base)
            for sx in (-1,1):
                for sy in (-1,1):
                    B('iron',sx*(w/2-5.),sy*(d/2-5.),(h+26.)/2,3.45,3.45,h-26.)
            B(top,0,0,h-2.,w,d,4.,.83)
            B(base,0,0,52.,w-4.,d-4.,2.17)
            for j in (-1,1):B('nickel',0,j*(d*.5-.93),h+.72,w,1.5,2.2)
            for k in range(3):
                xx=(k-1)*w*.279
                B('slat',xx,0,61.,w*.253,d*.77,15.9,1.)
                B('paper',xx,d*.387,62.,w*.173,.36,7.)
                B('wire',xx,d*.397,63.,w*.121,.56,1.3)
        elif role=='pallet':
            for k in (-1,0,1):B('oak' if 'oak' in palette else 'sand',k*(w/2-8.),0.,h*.42,11.,d,h*.84)
            for i in range(8):B('sand',0.,d*((i+.5)/8.-.5),h*.91,w,d*.11,h*.18)
            hit(0,0,h/2,w,d,h,trace=3)
        else:raise KeyError(role)
def holder(x,y,z=0,head='대기',col='slat',angle=0,top=131):
    with local((x,y,z),angle):
        B('iron',0,0,3.,44,26,6,.62)
        B('rail',0,0,top*.51,6,5,top)
        B(col,0,0,top-23.,57,5.,54.,1.21)
        poster(head,0,2.96,top-3.,52,12,90,'kelp',t=.8)
        B('alu',0,8.,top-46.,55,14,2.27,.24)
        B('nickel',0,14.,top-43.5,54,1.24,4.7)
        hit(0,0,top/2,57,14,top,trace=3)
def stop_mushroom(x,y,z=111,angle=0,cabinet=True):
    with local((x,y,z),angle):
        if cabinet:
            B('rail',0,-11,-z/2,9,8,z)
            B('iron',0,-11,4.-z,39,29,8.,1.1)
            hit(0,-9.,6.-z/2,36,22,z+12,trace=3)
        B('amber',0,-9,3.,31.,12.,35.,.83)
        for s in (-1,1):
            for k in (-1,1):studs(12*s,-3.,3.+14*k,.65)
        Y('lemon',0,-3.,0,2.7,9.5,18)
        Y('shadow',0,-1.,0,2.8,5.5,15)
        # The cap is a separate moving part on the mushroom axis.
        poster('정 지',0,-2.,13.,17.,5.8,90,'red',t=.55,offset=.06)
def label_loop(x,y,z):
    B('slat',x,y-4.,z,12.,5.,9.2,.75)
    Y('zinc',x,y,z,7.,2.62,13)
    Z('nickel',x,y+3.6,z+2.,7.,1.38,11)
    for s in (-1,1):studs(x+4*s,y-1.31,z,.65)

class Bay:
    def __init__(self,job):
        self.n=n=job['number']
        self.j=job
        self.code='S%02d'%n
        self.z=job['lead'][2]
        self.items=[]
        self.j['objects']=self.items
        self.j['machinery']=[]
        self.groups={}
        self.captions=set()
        self.tracks={}
        self.experts={}
        self.fitted={}
    @contextmanager
    def base(self,label,at=None,state=None):
        with surface(self.code+' : '+label,3700,True,state,pivot=at):yield
    def pad(self,label,x,y,z=None,**args):
        with self.base(label):table(x,y,self.z if z is None else z,**args)
    def prop(self,name,k,base,yaw=0):
        # Vertices are stored in canonical orientation around the mounting
        # point. The engine reuses them during the grip and installation.
        id=len(world.d['meshes'])
        with surface(self.code+' / '+name+' '+k,3400,True,family(self.n,256),pivot=base):
            with local(base,0):
                if self.n==1 and k in ('tag','lock'):
                    with local(mount(k)):
                        g.basis=g.basis*(.585 if k=='lock' else .595)
                        with local(-np.asarray(mount(k))):build(k,self.n)
                else:build(k,self.n)
        return id
    def add(self,bit,at,label,action,kind,*,item='',take=False,source=None,yaw=-90,floor=None,stand=None,dist=None,side=None,
            orient=None,there='',require=(),shown=(),hide=(),keep=False,alt=False,focus=None,view=None,
            hint='',limit=135,tool='',expert='',result='',knob=0,switch=None,cut=None,transfer=None,fit=1.,operates=0):
        k=len(self.items)
        assert k<28
        has_item=bool(item)
        if source is not None:
            branch=self.items[source]
            assert branch['take'] and branch['bit']==bit
            item=branch['item'];has_item=True
        gauge=SPEC[item] if has_item else ('',0,0,0,0)
        floor=self.z if floor==None else floor
        x,y,z=at
        if orient is None:orient=yaw+90
        if side is None:side=0. if gauge[4] else 13.
        if dist is None:dist=47. if z-floor<76 else 57. if z-floor<139 else 51.
        foot=stand or by_side((x,y,floor),-dist,-side,yaw)
        if len(foot)==2:foot=[*foot,floor]
        shape=offset(at,-np.array(mount(item)),orient) if has_item else None
        mesh=self.prop(str(k),item,shape,orient) if take else self.items[source]['mesh'] if source is not None else -1
        op=dict(token=k,bit=bit,at=show(at),label=label,style=kind,verb=action,stand=show(foot),yaw=yaw,where=there,
                orientation=orient,item=item,name=gauge[0],icon=list(SPEC).index(item) if has_item else -1,
                take=take,mesh=mesh,source=source if source is not None else -1,depend=sum(1<<v for v in require),
                show=list(shown),hide=list(hide),keep=keep,alternate=alt,hint=hint,reach=limit,expert=expert,result=result)
        if shape:
            op['base']=shape
            op['bulk']=max(gauge[2:4])>69 or item in ('dust','fence','fan','cloth')
        if switch is None:
            switch={'press':.358,'switch':.358,'lever':.476,'isolate':.467,'lock':.527,'tag':.536,'secure':.538,
                    'plug':.534,'measure':.548,'clip':.529,'signal':.473,'valve':.557}.get(kind)
        if switch is not None:op['switchAt']=switch
        if operates:op['operates']=operates
        if cut is not None:op['cutAt']=cut
        if transfer is None and not take and not keep:
            if kind in ('curtain','barrier','fold','deck','brace','frame','gate','guard','attach','exchange'):transfer=.51
            if kind in ('lock','tag','plug','clip','secure','valve') and switch is not None:transfer=switch
        if transfer is not None:op['transfer']=transfer
        if fit!=1.:op.update(fitScale=fit,mount=mount(item))
        if tool:op['tool']=tool
        if knob:op['knob']=knob
        if focus:op['outcome']=focus
        if view:op['view']=view
        if not take:self.groups.setdefault(bit,[]).append(k)
        self.items.append(op)
        return k
    def pick(self,b,k,x,y,z,where,yaw=-90,**kw):
        o=kw.get('orient',yaw+90)
        at=offset((x,y,z),mount(k),o)
        return self.add(b,at,SPEC[k][0],SPEC[k][0]+' 집기' if k not in ('stage','dust','fence','fan','cloth') else SPEC[k][0]+' 운반 준비',
                          'pickup',item=k,take=True,there=where,yaw=yaw,**kw)
    def put(self,source,pos,mark,verb,style='fit',**kw):
        bit=self.items[source]['bit']
        return self.add(bit,pos,mark,verb,style,source=source,**kw)
    def act(self,b,pos,mark,verb,style='press',**kw):
        return self.add(b,pos,mark,verb,style,**kw)
    def drive(self,token,key,values,begin=0.,end=99.):
        idx=next(i for i,m in enumerate(world.d['meshes']) if m['key']==key)
        self.tracks.setdefault(token,[]).append((idx,values,begin,end))
    def advisor(self,token,person):
        self.experts[token]=person
    def stage(self,token,duration,*shots):
        assert 0.<duration<=13.
        self.items[token].update(seconds=duration,cuts=[dict(begin=u,caption=cap,**shot) for u,cap,shot in shots])
    def form(self,bit,x,y,z,heading,service,items,*args,**kw):
        from work_core import checklist
        width=kw.pop('width',26.)
        left=x-width*.017
        with self.base('worksheet '+str(bit)):
            checklist(left,y,z+1.14,self.code,service,heading,items,True,width)
        k=self.act(bit,[x+3,y+.32*width,z+1.58],heading,*args,style='log',**kw)
        from action_paper import annotate
        annotate(self,k,bit,x,y,z,width)
        return k
    def device(self,bit,key,kind,**kw):
        self.j['machinery'].append(dict(bit=bit,key=key,mode=kind,**kw))
    def end(self):
        n=self.n
        assert sum(self.groups)==BOOK['cases'][n-1]['fullMask'],(n,self.groups)
        assert sum(op['take'] for op in self.items)==len({op['source'] for op in self.items if op['source']>=0}),n
        for op in self.items:
            group=self.groups[op['bit']]
            op['group']=sum(1<<k for k in group if n!=6 or k==op['token'])
            h=op['at'][2]-op['stand'][2]
            assert 14.<h<181.,(n,op['token'],h)
            if op['take']:
                destinations=[v['token'] for v in self.items if v['source']==op['token']]
                op['slots']=destinations
        assert len(set(row['item'] for row in self.items if row['take']))<=4,n

def compile_actions(data,groups):
    import io
    data['teamBadges']=1
    folder=OUTPUT/(data['name']+'.hands')
    stream=io.BytesIO()
    stream.write(b'SFH1')
    count=0
    peak=0.
    failed=[]
    for job in data['stations']:
        n=job['number']
        q=Bay(job)
        groups[n](q)
        from action_switch import present
        present(q)
        from action_notice import attach_notices
        attach_notices(q)
        from action_decks import fit_platforms
        fit_platforms(q)
        from action_guards import fit_guards
        fit_guards(q)
        from action_store import put_away
        put_away(q)
        from actions_team import bind
        bind(q)
        q.end()
        from field_targets import action_pointers
        action_pointers(job)
        for op in q.items:
            keys,pose,obj,err=q.fitted[op['token']] if op['token'] in q.fitted else path(op)
            if op.get('item')=='therm' and not op['take']:
                from action_return import read_lcd
                read_lcd(q,op,obj)
            if op['style']=='lock':
                from action_fittings import follow_latch
                follow_latch(q,op,obj)
            first=stream.tell()
            stream.write(pose.tobytes())
            if obj is not None:stream.write(obj.tobytes())
            frames0=len(pose)
            if op['token'] in q.experts:
                agent=q.experts[op['token']]
                mesh,values=agent.export()
                op['partner']=dict(data=(stream.tell()-first)//4,role=agent.role,bones=mesh,at=[0.,0.,0.])
                stream.write(values[:frames0].tobytes())
            for i,tracks,start,end in q.tracks.get(op['token'],[]):
                assert tracks.shape[1]==10 and len(tracks)>=frames0
                op.setdefault('rig',[]).append(dict(mesh=i,data=(stream.tell()-first)//4,through=end,**{'from':start}))
                stream.write(tracks[:frames0].astype('<f').tobytes())
            op.update(offset=first,samples=(stream.tell()-first)//4,frames=len(pose),carry=pose.size if obj is not None else -1,precision=round(err,3))
            peak=max(peak,err)
            if err>1.25:failed.append((n,op['token'],op['label'],round(err,2)))
            if not count:data['operatorBones']=keys
            assert keys==data['operatorBones']
            count+=1
    draft=folder.with_suffix('.hands.tmp')
    draft.write_bytes(stream.getvalue())
    draft.replace(folder)
    print(data['name'],'contacts',count,'max error',round(peak,3),'cm  /  ',round(stream.tell()/1e6,2),'MB',failed)
