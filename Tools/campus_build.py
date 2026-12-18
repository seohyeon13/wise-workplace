"""Assemble a single, seamless industrial site. Run before campus_bake.py."""
from campus_mesh import *
from campus_directory import directory, survey
from campus_ground import road_network
from campus_facade import original_hall
from campus_buildings import structures
from campus_office import office
from campus_power import energy
from campus_entry import entry
from campus_fleet import fleet
import time,shutil
def build(rev,base=False):
    d=begin(rev)
    d['buildings']=survey
    tasks=[road_network,original_hall,structures,office,energy,entry,fleet]
    if not base:
        from campus_garden import garden
        from campus_green import plant
        from campus_landscape import surround
        from campus_robots import automation
        from campus_doors import make as entrances
        tasks+=[garden,plant,surround,automation,entrances]
    t=time.monotonic()
    for func in tasks:
        func()
        print(func.__name__,len(d['objects']),'objects,',len(d['meshes']),'modules,',sum(k['quads'] for k in d['meshes'].values()),'faces',round(time.monotonic()-t,2),'s',flush=True)
    for name,row in d['objects'].items():
        if row['distance'] and row['group'] in ('Ground','Lighting','Wayfinding','P1','D2','R1','Landscape'):
            row['distance']=max(row['distance'],14950 if row['group']!='Landscape' else 16800)
    d['assets'].update({k:'T_Yard'+k+rev for k in ['Plan','Guide','Leaf','Sky','Grain','Ground']})
    d['portals']={'Factory_Hall':'SM_Park_Hall_'+rev,'Dock_Bay':'SM_Park_Dock_'+rev,
                  'Factory_Overhead':'SM_Park_Trim_'+rev}
    dest=ART/(d['assets']['Plan']+'.png')
    directory(d,dest)
    shutil.copy2(dest,ROOT/'Review/Campus-Map.png')
    write(CACHE/'survey.json' if base else ART/'site.json',d)
    print(len(d['doors']),'openings,',len(d['boards']),'boards,',len(d['paths']),'segments',round(d['area']),'m2',flush=True)
if __name__=='__main__':
    build(sys.argv[1] if len(sys.argv)>1 else 'Y01','base' in sys.argv)
