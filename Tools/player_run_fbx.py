"""Extract a complete Mixamo running cycle with Blender in background mode.

blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Tools/player_run_fbx.py
"""
from pathlib import Path
import hashlib

import bpy
import numpy as np


def decode():
    root=Path(__file__).resolve().parents[1]
    path=root/'SourceArt/Press/Crew/Running (2).fbx'
    out=root/'Saved/RunReview'
    out.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    # Use the FBX time base when evaluating Blender F-curves.
    scene.render.fps=30
    scene.render.fps_base=1.
    op=bpy.ops.import_scene.fbx if hasattr(bpy.ops.import_scene,'fbx') else bpy.ops.wm.fbx_import
    assert 'FINISHED' in op(filepath=str(path))
    arm,=[o for o in scene.objects if o.type=='ARMATURE' and o.animation_data]
    action=arm.animation_data.action
    start,stop=action.frame_range
    fps=scene.render.fps/scene.render.fps_base
    bones=list(arm.pose.bones)
    names=[b.name.split(':')[-1] for b in bones]
    assert len(names)==len(set(names)) and 'Hips' in names and stop>start
    print('FBX',action.name,'frames',start,stop,'at',fps,'fps',len(names),'bones')
    print(names)
    def matrix(value):
        # Strip uniform object scale from the basis, retain centimetres.
        m=np.eye(4)
        m[:3,:3]=value.to_quaternion().to_matrix()
        m[:3,3]=np.asarray(value.translation)*100.
        return m
    bind=np.stack([matrix(arm.matrix_world@b.bone.matrix_local) for b in bones])
    times=np.linspace(start,stop,round(stop-start)+1)
    frames=[]
    for t in times:
        scene.frame_set(int(np.floor(t)),subframe=t-np.floor(t))
        frames.append([matrix(arm.matrix_world@b.matrix) for b in bones])
    frames=np.asarray(frames)
    assert np.isfinite(frames).all()
    print('hips',bind[names.index('Hips'),:3,3],frames[[0,-1],names.index('Hips'),:3,3])
    np.savez_compressed(out/'Running.npz',names=names,bind=bind,times=(times-start)/fps,
                        frames=frames,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    decode()
