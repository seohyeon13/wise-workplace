"""Open the shipping portal and retain the original hall as a separate FBX."""
import bpy,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
src=root/'SourceArt'/'Press'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.01
rev=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'F01'
bpy.ops.import_scene.fbx(filepath=str(src/'Hall.fbx'))
card=bpy.data.objects['outside_light']
assert len(card.data.vertices)==8 and abs(card.scale.z-100.)<.001
assert max(v.co.z for v in card.data.vertices)<4.5001
for v in card.data.vertices:
    v.co.z=4.58+v.co.z*.05
card.data.update()
assert min((card.matrix_world@v.co).z for v in card.data.vertices)>457.
# Keep original slots and absolute coordinates so hall materials and old
# visibility checks apply to every wall, light, roof section and floor panel.
bpy.ops.object.select_all(action='SELECT')
file=src/'Crew'/('SM_DockLink'+rev+'.fbx')
bpy.ops.export_scene.fbx(filepath=str(file),object_types={'MESH'},use_selection=True,
    axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,
    bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
print(file,file.stat().st_size)
