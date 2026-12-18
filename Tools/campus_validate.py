"""Strict validation of campus actors and all their material references in the editor."""
from pathlib import Path
import unreal as u, json, math
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
def read(actors,report):
    src=root/'SourceArt/Press/Campus'
    d=json.loads((src/'site.json').read_text('utf8'))
    mat=set();meshes=set();names=set()
    info=dict(revision=d['revision'],plot=d['plot'],area_m2=d['area'],doors=d['doors'],entry=d['entry'],
              buildings=d['buildings'],directoryCount=len(d['boards']),parking=d['parking'],landscape=d['landscape'],
              transport=d['transport'],portals=d['portals'],motion={},lights={},objects={},assets=[])
    for k in d['objects']:
        name='Campus_'+k;r=d['objects'][k]
        actor=actors[name]
        c=actor.get_component_by_class(u.StaticMeshComponent)
        sm=c.static_mesh
        assert sm.get_name()==r['mesh'],(name,sm)
        meshes.add(r['mesh'])
        assert (actor.get_actor_location()-u.Vector(*r['at'])).length()<.15,(name,r)
        assert (actor.get_actor_scale3d()-u.Vector(*r['scale'])).length()<.002,(name,r)
        err=(actor.get_actor_rotation().yaw-r['yaw']+180.)%360.-180.
        assert abs(err)<.025,(name,err)
        profile=str(c.get_collision_profile_name())
        assert profile==('NoCollision' if r['physics']=='none' else 'BlockAll'),(k,profile)
        if r['physics']!='none':
            assert sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,k
        slots=list(map(str,c.get_material_slot_names()))
        assert sorted(slots)==sorted(d['meshes'][r['mesh']]['slots'])
        surfaces=[v.get_name() for v in c.get_materials()]
        assert surfaces==['M_'+slot+d['revision'] for slot in slots],(name,surfaces)
        mat.update(surfaces)
        if k=='TreeTrunks':assert c.get_editor_property('hidden_in_game')
        else:assert c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game'),k
        info['objects'][k]=dict(mesh=sm.get_name(),profile=profile,materials=surfaces)
    assert len(meshes)==len(d['meshes'])
    assert len(mat)==(11 if 'access' in d else 10),mat
    assert len(d['boards'])==10 and len(d['doors'])==9 and len(d['buildings'])==10
    assert len(info['objects'])==len(d['objects'])
    if d.get('access'):
        info['access']={}
        names.update(['BP_YardDoor','T_SiteRadarY01','T_SiteCodesY01','M_SiteRadarY01'])
        assert set(d['access'])==set(d['doors'])
        assert sorted(v['index'] for v in d['access'].values())==list(range(1,10))
        for key,r in d['access'].items():
            ctrl=actors['Access_'+key]
            assert ctrl.get_class().get_name()=='BP_YardDoor_C'
            assert (ctrl.get_actor_location()-u.Vector(*r['at'])).length()<.05
            assert abs((ctrl.get_actor_rotation().yaw-r['yaw']+180.)%360.-180.)<.01
            for fld,src in [('DoorNumber','index'),('Seconds','duration'),('Radius','range'),('Travel','travel'),('BackSwitch','backSwitch')]:
                assert abs(ctrl.get_editor_property(fld)-r[src])<.001,(key,fld)
            for lr in ('Left','Right'):
                part=actors['Campus_'+r[lr.lower()]]
                assert ctrl.get_editor_property(lr+'Panel')==part,(key,lr)
                c=part.get_component_by_class(u.StaticMeshComponent)
                assert c.get_editor_property('mobility')==u.ComponentMobility.MOVABLE
                assert str(c.get_collision_profile_name())=='BlockAll'
            assert not ctrl.get_editor_property('Opened') and not ctrl.get_editor_property('Stage')
            info['access'][key]=r
    for label,mesh in d['portals'].items():
        c=actors[label].get_component_by_class(u.StaticMeshComponent)
        assert c.static_mesh.get_name()==mesh
        assert str(c.get_collision_profile_name())==('NoCollision' if label=='Factory_Overhead' else 'BlockAll')
        meshes.add(mesh)
    for k in ('Flow_SideDoorEast','Flow_SideDoorWest'):
        c=actors[k].get_component_by_class(u.StaticMeshComponent)
        assert not c.get_editor_property('visible') and c.get_editor_property('hidden_in_game')
        assert str(c.get_collision_profile_name())=='NoCollision'
    for key,r in d['motions'].items():
        for i,instance in enumerate(r['instances']):
            k='Campus_'+r['label']+'%02d'%i
            a=actors[k]
            c=a.get_component_by_class(u.SkeletalMeshComponent)
            m=c.get_skeletal_mesh_asset()
            assert m.get_name()==key,k
            rec=c.get_editor_property('animation_data')
            clip=rec.get_editor_property('anim_to_play')
            assert (a.get_actor_location()-u.Vector(*instance['at'])).length()<.13,k
            assert abs(clip.get_play_length()-r['duration'])<.005,k
            assert abs(rec.get_editor_property('saved_position')-instance['start'])<.003,k
            assert rec.get_editor_property('saved_playing') and rec.get_editor_property('saved_looping')
            bones=[str(c.get_bone_name(j)) for j in range(c.get_num_bones())]
            assert set(bones)==set(r['bones']),(k,bones)
            slot_names=list(map(str,c.get_material_slot_names()))
            assert [v.get_name() for v in c.get_materials()]==['M_'+q+d['revision'] for q in slot_names]
            sk=m.get_editor_property('skeleton').get_name()
            names.update([key,clip.get_name(),sk])
            info['motion'][k]=dict(mesh=key,clip=clip.get_name(),bones=bones,duration=r['duration'],start=instance['start'])
    for k,v in report['lights'].items():
        if k.startswith('Campus_Fill_'):
            assert v['radius']>450. and v['intensity']>(100. if k=='Campus_Fill_GateWalk' else 600.),(k,v)
            info['lights'][k]=v
    assert len(info['lights'])==18,len(info['lights'])
    assert isinstance(actors['Campus_Sun'],u.DirectionalLight)
    assert isinstance(actors['Campus_Haze'],u.ExponentialHeightFog)
    names.update(mat);names.update(meshes);names.update(d['assets'].values())
    info['assets']=sorted(names)
    info['meshCount']=len(meshes)
    info['trianglesSource']=2*sum(r['quads'] for r in d['meshes'].values())
    info['materials']=sorted(mat)
    info['boardLocations']=d['boards']
    return info
