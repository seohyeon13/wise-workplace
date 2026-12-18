"""Export the original Blender assembly bounds and surface parameters for UE checks."""
from pathlib import Path
import bpy, json
from mathutils import Vector
root = Path(__file__).resolve().parents[1]
scene = json.loads((root/'SourceArt/Press/scene.json').read_text())
report = {}
for row in scene['actors']:
    name = row['key'] + '_' + row['asset']
    group = bpy.data.objects[name]
    points = []
    surfaces = {}
    for child in group.children:
        for v in child.data.vertices:
            p = child.matrix_world @ v.co
            points.append((p.x*100,-p.y*100,p.z*100))
        for m in child.data.materials:
            if not m: continue
            bs = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
            def param(key,default):
                return bs.inputs[key].default_value if bs else default
            rgb = list(param('Base Color',m.diffuse_color))[:3]
            images = [n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m.node_tree else []
            surfaces[m.name] = dict(rgb=rgb,metal=param('Metallic',m.metallic),
                rough=param('Roughness',m.roughness),images=images)
    report[name] = dict(bounds=[[round(f(a),3) for a in zip(*points)] for f in [min,max]],surfaces=surfaces)
(root/'SourceArt/Press/reference.json').write_text(json.dumps(report,indent=1),encoding='utf8')
print('REFERENCE_OK',len(report))
