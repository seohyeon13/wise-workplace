"""The simulated cooldown is time-compressed for S23.
The hands on the two permanent instruments share their centres with the film.
"""
from field_tasks import *
from field_carbon import METERS,ORIGIN
from field_instruments import sweep,gauge,legend
from field_hardware import joint,bend,stud
from film_pose import ry,frames,serialize,ease,ang

def camera(eye,to,fov):
    return dict(fromPt=(np.asarray(ORIGIN)+eye).tolist(),to=(np.asarray(ORIGIN)+to).tolist(),fov=fov)
def tapping(q):
    with q.base('drain station'):
        with local(ORIGIN):
            bend('steel',[(-186.,306.,122.),(-186.,336.,122.),(-186.,336.,106.),(-186.,363.,106.)],5.37,7.,21)
            joint(-186.,350.,106.,5.36,1,'iron',6,True)
            Y('brass',-186.,362.,106.,8.,6.49,16)
            Y('zinc',-186.,367.,106.,3.73,5.91,6)
            Y('iron',-186.,371.4,106.,5.1,4.16,16)
            Y('rubber',-186.,374.,106.,1.39,3.91,16)
            Y('brass',-186.,375.,106.,.93,3.73,17)
            Y('wire',-186.,375.6,106.,.49,2.74,14)
            B('iron',-186.,351.,96.,6.,6.,9.,.53)
            B('steel',-186.,351.,90.,29.,1.56,7.88,.34)
            legend('측정 포트',-186.,351.85,90.,27.,6.74,90,'metal')
            # An insulated bearing surface for the separate temperature reading.
            B('steel',1.5,328.,116.,16.,3.45,8.,.51)
            B('rail',-4.55,330.,116.,7.,1.,5.)
            stud(-4.55,330.57,116.,.76,1)
            legend('TI',5.,330.,116.,6.,3.61,90,'white')
def check(q,operation):
    q.stage(operation,5.99,
        (0.,'운전 담당자와 함께 회수 계통의 측정점을 확인합니다.',
          camera([-64.,512.,164.],[-205.,371.,118.],59.)),
        (1.17,'시간 경과  ·  회수와 냉각에 따른 변화를 확인합니다.',
          camera([-125.,410.,178.],[-126.5,311.,163.],53.)),
        (3.95,'고정식 압력계와 휴대용 잔압계를 대조합니다.',
          camera([-157.,451.,132.],[-185.,380.,109.],39.)),
        (4.93,'두 계기의 수치를 회수 기록과 대조합니다.',
          camera([154.,415.,164.],[180.,302.,158.],50.)))
    op=q.items[operation]
    op.update(switchAt=3.87/5.99,outcome=camera([-110.,467.,204.],[-126.,309.,158.],47.))
    # Degrees are relative to each resting hand. The next state contains
    # the same geometry at the absolute final angle, including on save/load.
    for i,(x,y,z,r,scale,a,b,tag) in enumerate(METERS):
        position=np.asarray(ORIGIN)+[x,y,z]
        cool=ease(1.32+i*.587,3.094+i*.71)
        angle=(sweep(scale,b)-sweep(scale,a))*cool
        q.drive(operation,'C23 · needle %d 0'%i,serialize(frames(position),ry(angle),1.))
        q.drive(operation,'C23 · needle %d 1'%i,serialize(frames(position),ang(),1.),8.)
def surface_read(q,operation):
    q.stage(operation,3.69,
       (0.,'표면 온도계를 측정 지점에 맞춥니다.',
          camera([88.,497.,187.],[-6.,356.,129.],52.)),
       (1.32,'측정값을 읽습니다.',
          camera([26.,384.,143.],[0.,352.,129.],37.)),
       (2.66,'고정식 온도계와 측정값을 대조합니다.',
          camera([-84.,390.,176.],[-101.,310.,168.],36.)))
def portable():
    # A compact rear-connected gauge with a two-piece test adaptor.
    gauge(0.,1.81,11.43,5.66,90.,sweep('portable',0.),'portable',.76)
    Z('nickel',0.,-.61,4.01,5.57,1.88,12)
    Z('zinc',0.,-.61,5.55,1.42,2.05,6)
    Z('brass',0.,-.61,2.66,4.29,2.33,6)
    Z('rubber',0.,-.61,.48,.86,2.52,14)
    Y('brass',0.,-2.51,3.8,6.,1.94,13)
    Y('zinc',0.,-5.,3.8,2.12,2.27,6)
    Y('steel',0.,-6.07,3.8,1.27,1.34,14)
    ring('rubber',(0.,-6.24,3.8),1.25,1.49,.27,1,14)
def therm():
    B('rubber',0.,0.,6.5,5.52,5.64,13.,1.21)
    B('apricot',0.,-.03,7.9,5.69,5.83,12.17,1.1)
    for j in range(6):B('rubber',0.,2.85,2.67+1.12*j,4.48,.26,.38,.081)
    B('apricot',0.,-.08,13.48,7.86,8.79,8.08,1.26)
    Y('rubber',0.,-4.3,13.87,6.77,3.17,21)
    Y('iron',0.,-7.72,13.87,2.53,3.32,21,r2=3.01)
    Y('wire',0.,-9.21,13.87,1.17,2.79,18)
    Y('coolGlass',0.,-9.82,13.87,.19,2.16,22)
    B('wire',0.,4.11,13.37,7.23,1.57,7.2,.61)
    B('steel',0.,4.96,14.56,5.83,.48,3.11,.16)
    B('iron',0.,5.26,14.56,5.62,.22,2.82)
    legend('----',0.,5.39,14.56,5.48,2.68,90,'black',raised=0.)
    for i in (-1.,0.,1.):
        Y('zinc',1.98*i,4.91,11.41,.77,.65,11)
        Y('iron' if i else 'apricot',1.98*i,5.29,11.41,.39,.57,12)
    for i in [-1.,1.]:
        X('wire',i*3.93,-.74,14.,.18,.54,13)
        X('zinc',i*4.01,-.74,14.,.24,.39,12)
        legend('IR',i*3.99,1.85,13.92,2.31,1.61,0 if i>0 else 180,'black',raised=0.)
def read_lcd(q,op,track):
    name='IR reading '+str(op['token'])
    with q.base(name,(0.,0.,0.),family(q.n,256,256)):
        legend('24.0 °C',0.,5.489,14.56,5.481,2.687,90,'black',raised=0.)
    q.drive(op['token'],q.code+' : '+name,track,1.21,3.46)
