from pathlib import Path
import bpy
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.render.resolution_percentage=75
s.render.filepath=str(Path(bpy.data.filepath).parents[1]/'Review/PressLayout.png')
s.render.image_settings.file_format='PNG'
s.view_settings.exposure=0.8
bpy.ops.render.render(write_still=True)
