"""One paint specification for all six presses. Preserve diagnostic colors,
site markings, separate wear maps and the exposed tool steel."""
# Linear RGB of the original CP-03 enamel and lower casting.
SUFFIX='P1'
BODY=(.472,.525,.514)
PLINTH=(.043,.128,.187)
FINISH={'Chalk':(BODY,.43),'Apron':(PLINTH,.68)}
MANUAL=('Prop_022_SM_press_14','Hazard_SM_press_0','Prop_027_SM_press_14','Prop_030_SM_press_14')
METAL=.123
ROUGH=.415

def cabinet_part(slot):
    if slot=='TrimEnamel' or slot.endswith('_press_green'):return 'Chalk'
    if slot=='TrimDeep' or slot.endswith('_press_green_dark'):return 'Apron'

def apply(world,prepare=True,install=True):
    """Use the CP-03 finishes on common castings. CP-02 has its own mask UVs."""
    import unreal as u
    registry=u.EditorAssetLibrary
    mel=u.MaterialEditingLibrary
    def component(label):
        return world[label].get_component_by_class(u.StaticMeshComponent)
    def materials(c):
        return {str(k):m for k,m in zip(c.get_material_slot_names(),c.get_materials())}
    main=materials(component(MANUAL[2]))
    stock={cabinet_part(k):m for k,m in main.items() if cabinet_part(k)}
    for key,m in stock.items():assert m.get_name()=='MI_Process_'+key,m
    assert set(stock)==set(FINISH)
    summary={}
    special={}
    for ident,label in enumerate(MANUAL,1):
        c=component(label)
        before=materials(c)
        targets={k:cabinet_part(k) for k in before if cabinet_part(k)}
        assert len(targets)==4,(label,targets)
        for ix,slot in enumerate(map(str,c.get_material_slot_names())):
            if slot not in targets:continue
            key=targets[slot]
            m=stock[key]
            if ident==2:
                if key not in special:
                    source=before[slot]
                    path=stock[key].get_path_name().split('.')[0]+'02'
                    if registry.does_asset_exist(path):
                        second=registry.load_asset(path)
                    else:
                        assert prepare,'Run workcell_stage in a graphics editor first'
                        assert 'Cast02' in source.get_name(),source
                        second=registry.duplicate_asset(source.get_path_name().split('.')[0],path)
                    assert second
                    assert 'Cast02' in second.get_editor_property('parent').get_name()
                    rgb,wear=FINISH[key]
                    if prepare:
                        second.modify()
                        mel.set_material_instance_vector_parameter_value(second,'Tint',u.LinearColor(*rgb,1.))
                        for k,v in [('Rough',ROUGH),('Metal',METAL),('Wear',wear)]:
                            mel.set_material_instance_scalar_parameter_value(second,k,v)
                        mel.update_material_instance(second)
                        assert registry.save_loaded_asset(second,False)
                    special[key]=second
                m=special[key]
            if install and c.get_material(ix)!=m:
                world[label].modify();c.modify()
                c.set_material(ix,m)
        after=materials(c)
        assert all(before[k]==m for k,m in after.items() if k not in targets)
        summary['CP-%02d'%ident]={slot:after[slot].get_name() for slot in targets}
    return summary

def automatic(k,d):
    # P05/P06 carry their finish in UVs, including vertices shared by
    # adjacent faces. Recoat complete connected castings to avoid seams.
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from flow_geo import palette
    iron=d['q'][d['ids']==0]
    prints=d['q'][d['ids']==1].ravel()
    tint=np.column_stack((d['uv0'],d['uv1'][:,0])).copy()
    result={'Chalk':0,'Apron':0}
    retained=[]
    for source in ('ice','ivory','ocean','slate','teal','green'):
        match=np.max(abs(tint-palette[source][:3]),axis=1)<.0001
        faces=iron[match[iron].all(1)]
        if not len(faces):continue
        vs=np.unique(faces)
        unique,inverse=np.unique(d['p'][vs].round(4),axis=0,return_inverse=True)
        ix=inverse[np.searchsorted(vs,faces)]
        q=ix[:,0].repeat(3)
        edges=coo_matrix((np.ones(len(q),dtype='i'),(q,ix[:,1:].ravel())),shape=(len(unique),)*2)
        count,group=connected_components(edges,directed=False)
        for i in range(count):
            vertices=vs[group[inverse]==i]
            xyz=d['p'][vertices]
            if source=='slate':
                # Only the two tall hydraulic press columns.
                if k!='Fixture' or np.ptp(xyz[:,2])<145:continue
                paint='Chalk'
            elif source=='green' and xyz[:,2].min()>(365 if k=='Crown' else 220):
                # Three green lenses on the tower light share the paint code
                # of the original housings. Preserve all three optical pieces.
                retained.extend(vertices)
                continue
            elif source=='ocean':paint='Apron'
            elif source in ('green','teal') and k=='Fixture':paint='Apron'
            elif source=='teal' and xyz[:,2].min()>340.:paint='Apron'
            elif k=='Crown' and xyz[:,2].max()<94.5:paint='Apron'
            else:paint='Chalk'
            assert not np.intersect1d(prints,vertices).size
            color,_=FINISH[paint]
            d['uv0'][vertices]=color[:2]
            d['uv1'][vertices,0]=color[2]
            d['uv2'][vertices]=[METAL,1.-ROUGH]
            result[paint]+=len(vertices)
    final=np.column_stack((d['uv0'],d['uv1'][:,0]))
    assert np.allclose(tint[prints],final[prints])
    assert retained and np.array_equal(tint[retained],final[retained])
    for name in ('green','teal'):
        still=np.flatnonzero(np.max(abs(final-palette[name][:3]),axis=1)<.0001)
        assert set(still)==(set(retained) if name=='green' else set())
    assert all(n>0 for n in result.values()),(k,result)
    assert np.count_nonzero((abs(final-tint)>.0001).any(1))==sum(result.values())
    return result
