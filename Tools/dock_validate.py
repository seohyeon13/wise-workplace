"""Saved-world validation for the extra crew member and the annex."""
import json,unreal as u
from pathlib import Path
def read(actors,report):
    root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
    db=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))
    d=dict(version=db['version'],station='FL-01',area_m2=360,period=db['period'],
           galleryY=db['galleryY'],lights={},vehicles={},fixtures={},origin=db['origin'])
    def tags(c):return [v.get_name() for v in c.get_materials()]
    for i,xyz in enumerate(db['lights']):
        label='Dock_Light_%02d'%i
        lamp=report['lights'][label]
        assert max(abs(v-b) for v,b in zip(xyz,lamp['xyz']))<.12
        d['lights'][label]=lamp
    for label,key in [('Dock_Forklift','truck'),('Dock_FL01','driver')]:
        row=db[key]
        actor=actors[label]
        c=actor.get_component_by_class(u.SkeletalMeshComponent)
        mesh=c.get_skeletal_mesh_asset()
        rec=c.get_editor_property('animation_data')
        clip=rec.get_editor_property('anim_to_play')
        assert mesh.get_name()==row['mesh']
        assert rec.get_editor_property('saved_playing') and rec.get_editor_property('saved_looping')
        assert abs(rec.get_editor_property('saved_position'))<.001 and abs(clip.get_play_length()-db['period'])<.002
        assert (actor.get_actor_location()-u.Vector(*db['origin'])).length()<.1
        assert str(c.get_collision_profile_name())=='NoCollision'
        assert 'M_SFTrace'+db['revision'] in tags(c)
        assert c.get_editor_property('visibility_based_anim_tick_option')==u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES
        bones=[str(c.get_bone_name(i)) for i in range(c.get_num_bones())]
        boneset=set(bones)
        if key=='truck':
            assert set(row['bones'])==boneset
            assert {'steering','lever','frontR','rearL','brake','reverse','tilt','slide','cargo1','cargo2','gateA','gateB'}<=boneset
            assert 'M_DockGlow'+db['revision'] in tags(c)
        else:
            assert {'gloveL','gloveR','bootL','bootR','vest','head'}<=boneset
            assert 'M_ShiftFabric' in tags(c)
        d['vehicles'][key]=dict(mesh=mesh.get_name(),skeleton=mesh.get_editor_property('skeleton').get_name(),
                               clip=clip.get_name(),duration=clip.get_play_length(),materials=tags(c),bones=bones)
    portals=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))['portals'] if 'Campus_Sun' in actors else {}
    for label,key in [('Dock_Slab','slab'),('Dock_Bay','bay'),('Factory_Hall','link')]:
        actor=actors[label]
        c=actor.get_component_by_class(u.StaticMeshComponent)
        sm=c.static_mesh
        assert sm.get_name()==portals.get(label,db[key] if key=='link' else db[key]['mesh']),(label,sm.get_name())
        assert str(c.get_collision_profile_name())=='BlockAll'
        assert sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        pos,radius=actor.get_actor_bounds(False)
        def vec(p):return [round(v,4) for v in (p.x,p.y,p.z)]
        d['fixtures'][key]=dict(mesh=sm.get_name(),materials=tags(c),bounds=[vec(pos-radius),vec(pos+radius)])
    p,r=actors['LoadingShutter'].get_actor_bounds(False)
    d['raisedShutterCm']=p.z-r.z
    assert d['raisedShutterCm']>395.
    assert d['fixtures']['slab']['bounds'][0][1]<-3499.
    assert len(d['lights'])==6
    return d
