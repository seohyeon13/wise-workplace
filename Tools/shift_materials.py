"""Prepare textures and shaders in the graphics session, with a saved
name table so that skeletal imports can run in a low-memory -nullrhi editor."""
import unreal as u
import runpy,json,hashlib
def input_key(root,db,workcells):
    data=root/'SourceArt/Press/Crew'
    key=hashlib.sha256(json.dumps([db['uniform'],db['inspection'],workcells],sort_keys=True).encode('utf8'))
    for script in ('player_materials','crew_materials','cell_surfaces','press_finish','press_counts'):
        key.update((root/'Tools'/(script+'.py')).read_bytes())
    for name in (db['uniform']['atlas'],db['inspection']['atlas']):
        key.update((data/(name+'.png')).read_bytes())
    return key.hexdigest()

def prepared(root,db,workcells):
    file=root/'Saved'/('shift-materials-'+db['castRevision']+'.json')
    if not file.is_file():return False
    cache=json.loads(file.read_text('utf8'))
    return cache.get('key')==input_key(root,db,workcells) and all(
        u.EditorAssetLibrary.does_asset_exist(p)
        for name in ('outfits','prints','screens') for p in cache[name].values())

def library(root,folder,db,workcells,prepare):
    assets=u.EditorAssetLibrary
    data=root/'SourceArt/Press/Crew'
    revision=db['castRevision']
    file=root/'Saved'/('shift-materials-'+revision+'.json')
    key=input_key(root,db,workcells)
    if not prepare:
        ready=json.loads(file.read_text('utf8'))
        assert ready['key']==key,'Prepare materials with workcell_stage before running a headless import'
        out=[{k:assets.load_asset(p) for k,p in ready[group].items()} for group in ('outfits','prints','screens')]
        assert all(m for group in out for m in group.values())
        return out
    outfits=runpy.run_path(str(root/'Tools/player_materials.py'))['make'](root,folder,True)
    # Station and equipment decals have independent asset names. Retain the
    # original texture on machines and carriers that share the old print layout.
    prints=runpy.run_path(str(root/'Tools/crew_materials.py'))['make'](dict(
        source=data,folder=folder,assets=assets,root=root,kinds=('SFTrace',),
        fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model'],
        db=dict(version=db['castRevision'],atlas=db['uniform']['atlas']),
        asset=lambda p:assets.load_asset(p) if assets.does_asset_exist(p) else None))
    fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
    screens=runpy.run_path(str(root/'Tools/cell_surfaces.py'))['install'](root,folder,db,workcells,fetch)
    names=lambda m:{k:v.get_path_name().split('.')[0] for k,v in m.items()}
    manifest=dict(key=key,outfits=names(outfits),prints=names(prints),screens=names(screens))
    file.write_text(json.dumps(manifest,indent=1),'utf8')
    return outfits,prints,screens

def collector(root,folder,db):
    if 'collector' not in db:return None
    assets=u.EditorAssetLibrary
    entry=db['collector']
    path=folder+'/M_SFTrace'+entry['revision']
    if assets.does_asset_exist(path):return assets.load_asset(path)
    assert '-nullrhi' not in u.SystemLibrary.get_command_line().lower(),'Run workcell_stage to prepare the collector labels'
    return runpy.run_path(str(root/'Tools/crew_materials.py'))['make'](dict(
        source=root/'SourceArt/Press/Crew',folder=folder,assets=assets,root=root,kinds=('SFTrace',),
        fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model'],
        db=dict(version=entry['revision'],atlas=entry['atlas']),
        asset=lambda p:assets.load_asset(p) if assets.does_asset_exist(p) else None))['SFTrace']
