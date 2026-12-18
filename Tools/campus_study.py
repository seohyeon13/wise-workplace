"""Find even non-blocking render geometry in the new A1 and D1 pedestrian openings."""
from pathlib import Path
import unreal as u,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/campus-study.log'
log.write_text('','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def xyz(p):return tuple(round(z,2) for z in (p.x,p.y,p.z))
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
world=ed.get_editor_world()
assert not ed.get_game_world()
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
def inspect():
    for k,a in actors.items():
        if k.startswith('Campus_Slider') and not k.endswith('Rail'):continue
        p,h=a.get_actor_bounds(False)
        data=[(x,y) for x,y in [(1175.,1100.),(-1175.,1100.),(1175.,-2160.)]
                if abs(p.x-x)<h.x+163 and abs(p.y-y)<h.y+22 and abs(p.z-45.)<h.z+36.]
        if not data:continue
        for c in a.get_components_by_class(u.StaticMeshComponent):
            m=c.static_mesh
            if not m or not c.get_editor_property('visible') or c.get_editor_property('hidden_in_game'):continue
            name=m.get_name()
            note(k,name,str(c.get_collision_profile_name()),xyz(p),xyz(h))
            if k.startswith(('Campus_Tree','Campus_Grass','Campus_Pole','Campus_Junction','Campus_Atmosphere','Campus_Far','Campus_Planters','Campus_Shrub')):continue
            transform=c.get_world_transform()
            for sec in range(m.get_num_sections(0)):
                points,idx,*_=u.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,sec)
                used={}
                def at(i):
                    if i not in used:
                        used[i]=xyz(u.MathLibrary.transform_location(transform,points[i]))
                    return used[i]
                hits=[]
                for i in range(0,len(idx)-2,3):
                    tri=[at(idx[j]) for j in (i,i+1,i+2)]
                    if min(q[2] for q in tri)>82. or max(q[2] for q in tri)<9.:continue
                    for x,y in data:
                        if min(q[0] for q in tri)>x+156. or max(q[0] for q in tri)<x-156.:continue
                        if min(q[1] for q in tri)>y+25. or max(q[1] for q in tri)<y-25.:continue
                        hits.append(tri)
                if hits:
                    note('  GEOMETRY',str(c.get_material_slot_names()[sec]),len(hits),hits[:3])
    for key in ['Factory_Hall','Flow_SideDoorEast','Flow_SideDoorWest','Dock_Bay']:
        a=actors[key]
        note(key,a.get_actor_transform(),a.get_component_by_class(u.StaticMeshComponent).get_editor_property('hidden_in_game'))
    note('PASSED')
try:inspect()
except Exception:note(traceback.format_exc());raise
