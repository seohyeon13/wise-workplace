"""Report the installed engine's animation authoring API and state. No worker is placed."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
p=root/'Saved/crew-probe.txt'
with p.open('w',encoding='utf8') as f:
    def note(*texts):f.write(' '.join(map(str,texts))+'\n')
    for name in ['SkeletalMeshComponent','SkeletalMeshActor','SkeletalMesh','SingleAnimationPlayData',
                 'AnimSequence','FbxImportUI','FbxSkeletalMeshImportData','FbxAnimSequenceImportData','AnimationMode','AnimationAsset',
                 'FBXAnimationLengthImportType','SkeletalMeshEditorSubsystem','AnimToTextureDataAsset']:
        t=getattr(u,name,None)
        note('#'+name,str(t))
        if t:
            note(' '.join(s for s in dir(t) if not s.startswith('_')))
            note((t.__doc__ or '')[:2600])
    for key in ['override_animation_data','set_animation_mode','set_position','play_animation','set_skeletal_mesh_asset','get_position','get_bone_location','set_play_rate']:
        method=getattr(u.SkeletalMeshComponent,key,None)
        note('#function '+key,method and method.__doc__)
    for key in ['FbxImportUI','FbxSkeletalMeshImportData','FbxAnimSequenceImportData']:
        t=getattr(u,key,None)
        if t:
            note('#keys '+key,' '.join(l.split(chr(96))[1] for l in t.__doc__.splitlines() if l.startswith('- '+chr(96))))

