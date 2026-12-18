"""Fabricated shop furniture, mounted tooling, loads and inspection equipment.
Local space is the position of a person facing the -Y side of a table.
"""
from work_core import *

def pegboard(x=0,y=-99,z=91,w=208,colour='rail',style=0):
    with local((x,y,z)):
        for xx in (-w*.5+2,w*.5-2):
            B('alu',xx,0,49,6,6,121,.31)
            B('rail',xx,2.87,49,2.57,.82,120)
            B('alu',xx,25,109,6,55,5,.49)
            tube_leg((xx,2,87),(xx,28,108),3,'slat')
        B('iron',0,0,54.,w-7,4,94.,1.7)
        B(colour,0,2,54.,w-9,1.57,93.)
        for u in np.arange(-w*.47,w*.47,5.7):
            for q in (np.arange(13.,63.,6.3) if style<2 else np.arange(17.,88.,12.2)):
                B('shadow',u,2.827,q,1.36,.145,2.23)
        B('iron',0,32,110,w,7,8,1.03)
        B('chrome',0,35,110,w+1.,2.1,5.)
        light_bar(0,29,102,w-24)
        B('slat',0,5,68,w-9,8,5,.9)
        B('zinc',0,9,69,w-12,1.6,1.4)
        for u in (-.41*w,.38*w):
            Z('alu',u,0,116,12,2,8)
        if style==0:
            for idx,c in enumerate(['saffron','foundry','skyblue','foundry','saffron','iron']):
                bin_box(-w*.41+idx*w*.143,16.,66,w*.126,18.,14.,c,'M'+str(5+idx),qty=2)
            for i in range(7):
                xx=w*.061+i*10
                ln=33.-i*1.72
                ring('steel',(xx,4.6,53.),2.2,3.7,1.4,1,12)
                B('chrome2',xx,4.83,53.-ln/2-2.4,2.45,1.61,ln,.35)
                ring('steel',(xx,4.83,52.-ln),2.4,3.9,1.35,1,12,262,14)
                Y('brass',xx,4.,53.9,7.,.74,7)
        if style==1:
            for xx in [-w*.37,-w*.27,-w*.17]:
                B('skyblue',xx,6,32,15.,6.,38.,1.4)
                B('alu',xx,9.3,29,13.,1.,14)
                Y('dark',xx,9,41,2.,3.,14)
        if style==2:
            for k in range(4):
                xk=(k-1.5)*43.
                B('kelp' if 'kelp' in palette else 'teal',xk,4,54,38,2.,56,.6)
                B('pvcWhite',xk,5.4,54,35,1.,51)
                checklist(xk,6.2,54,'PH-%02d'%(k+1),'현장 관리','점검 기록',['작업 구역','교대 사항','인수 확인'],width=31,clip=False)

def fitbench(c,h=90,w=209,d=87,left=True,colour='ocean',back=True,style=0):
    with c.block('작업대',3850):
        workbench(0,-20-d*.5,0,w,d,h,'rail','sand',True)
        front=-21.
        B('tool',0,front,h-3.3,w-2,2.,4.,.56)
        B('rubber',0,-24-d*.42,h+.31,w*.51,d*.836,.66,.4)
        for a in (-1,1):
            for side0 in (-1,1):fastener(side0*(w*.5-7),-21.-d*.5+a*(d*.5-7),h,1.24)
        shop_drawer((-1 if left else 1)*(w*.5-41.),-57,26,52,55,h-39,4,colour)
        hose('wire',[(-w*.48,-91,9.),(-w*.44,-91,6.),(-w*.42,-95,33.),(-w*.42,-95,h*1.32)],1.31)
        rubber_mat(0,25,141,82)
        c.mark_body(z=2.)
    with c.block('정리함',2530):
        if back:pegboard(0,-d-14,h,w-8,'rail' if style!=2 else 'pvcWhite',style)
        for i,col in enumerate(['teal','skyblue','teal']):
            x=(i-1)*27+(21 if left else -21)
            bin_box(x,-58,27,25.5,52,21,col,'W 0'+str(i+1))
        B('darkSteel',0,-100,28,189,5,4)
    chart('machine',0,-20.-.5*d,w,d)

def barcode(x,y,z,width=19,height=11,code='A 214',yaw=90):
    # A receiving label with human-readable print, no personal barcodes.
    with local((x,y,z),yaw):
        B('paper',0,0,0,.31,width,height,.08)
        for k in range(25):
            pos=(k-12)*width*.034
            B('shadow',.184,pos,height*.162,.059,width*(.023 if k%4<2 else .014),height*.423)
        poster(code,.239,0,-height*.234,width*.69,height*.216,0,'ice',t=0.)
def paddle(x,y,z,col='iron'):
    with local((x,y,z)):
        B(col,0,0,0,15,6,11,1.25)
        for j in (-1,1):
            Y('steel',j*3.6,3.5,0,2.,2.26,12)
            Y('emerald' if j>0 else 'amber',j*3.6,4.69,0,1.31,1.92,12)
def checker_lamp(c,p,active,name='작업 표시등',colour='greenGlow',dim='emerald'):
    with c.block(name+' 베이스',2800):
        with local(p):
            Y('wire',0,-1.2,0,2.,4.9,16)
            Y('nickel',0,-.15,0,.7,4.29,16)
            Y(dim,0,.2,0,.58,3.47,16)
    with c.part(name,p,scale=V(.913*active+.084,active,active),casts=False,freeze=False):
        Y(colour,0,.74,0,.93,3.6,18)
def shaft_bolts(x,y,z,r,axis=0,n=6,radius=1.,side=1):
    axes=[(axis+1)%3,(axis+2)%3]
    for phi in np.linspace(0,math.tau,n,endpoint=False):
        where=np.array([x,y,z],float)
        where[axes[0]]+=math.cos(phi)*r
        where[axes[1]]+=math.sin(phi)*r
        bolt(*where,radius,axis,side)
def instruction_hook(x,y,z,code,unit,items):
    B('rail',x,y-2.4,z,27,4.,39,.7)
    B('steel',x,y-4,z-24,4.,4.,35)
    checklist(x,y,z,code,unit,'공정 확인표',items,tint='teal')
def yellow_tower(c,x,y,z,reading):
    with c.block('상태 표시등',3550):
        Z('iron',x,y,z+3.,6.,7.,14)
        Z('alu',x,y,z+16.,23.,2.5,12)
        for i in range(3):
            Z(['emerald','amber','signal'][i],x,y,z+34+i*11,10.,5.,16)
            Z('rubber',x,y,z+39+i*11,1.,5.4,16)
    with c.part('점등',(x,y,z+34),scale=V(reading,reading,1.),casts=False,freeze=False):
        Z('greenGlow',0,0,0,9.99,5.19,16)
def dial(c,x,y,z,r,amount,name,angle=90):
    from field_instruments import gauge,needle
    family0=('indicator' if '측정기' in name else 'drop' if '차압' in name else
             'water' if '유량' in name else 'stage')
    at=(x+2.42*math.cos(math.radians(angle)),y+2.42*math.sin(math.radians(angle)),z)
    with c.block(name+' 판',3450):
        gauge(*at,r,angle,kind=family0,back=.62,dynamic=True)
    with c.part(name+' 바늘',at,rz(angle)@rx(amount),casts=False,freeze=False):
        needle(r,'merlot' if family0=='indicator' else 'wire')
