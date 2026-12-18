"""Inspect static per-LOD surface positions; used only by editor QA."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
items={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
c=items['Hazard_SM_press_0'].get_component_by_class(u.StaticMeshComponent)
m=c.static_mesh
with (root/'Saved/static-mesh-api.txt').open('w',encoding='utf8') as f:
    for obj in [m,c]+[getattr(u,k,None) for k in ['ProceduralMeshLibrary','KismetProceduralMeshLibrary','GeometryScriptLibrary_StaticMeshFunctions','GeometryScriptLibrary_MeshAssetFunctions','StaticMeshToolset','StaticMeshEditorSubsystem','MeshDescription','MeshModelingToolset','GeometryScript_MeshAssetFunctions']]:
        if obj:
            print(getattr(obj,'__name__',type(obj).__name__),[z for z in dir(obj) if any(x in z for x in ['section','bound','box','lod','vert','geometry','mesh_description','static_mesh','num_tri'])],file=f)
            fn=getattr(obj,'get_section_from_static_mesh',None)
            if fn:
                print(fn.__doc__,file=f)
                r=fn(m,0,0)
                print([len(q) for q in r],r[0][0],file=f)
    print([k for k in dir(u) if 'ProceduralMesh' in k or 'GeometryScript' in k and 'Asset' in k],file=f)

