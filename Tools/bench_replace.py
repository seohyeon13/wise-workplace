"""Run using Blender with SourceArt/PressLayout.blend, never save the input scene."""
from pathlib import Path
import bmesh,bpy,sys,json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import catalog_blender as c
d=c.d
assert Path(bpy.data.filepath).resolve()==(root/'SourceArt/PressLayout.blend').resolve()
d.bm=bmesh.new()
d.slots=[]
key='SM_workbench_26'
accepted=[]
for part in d.clone_local('Prop_039_'+key):
    name=part.name.split('.')[0]
    if name in ('body__steel','body__red'):
        print('remove former handle and vise mount',name)
        continue
    if name=='body__steel_dark':
        b=bmesh.new()
        b.from_mesh(part.data)
        bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.000003)
        remaining=set(b.verts)
        dead=[]
        while remaining:
            a=remaining.pop()
            group={a}
            stack=[a]
            while stack:
                m=stack.pop()
                for e in m.link_edges:
                    n=e.other_vert(m)
                    if n in remaining:remaining.remove(n);group.add(n);stack.append(n)
            xyz=[(v.co.x*100.,-v.co.y*100.,v.co.z*100.) for v in group]
            lo,hi=[[round(k(axis),2) for axis in zip(*xyz)] for k in [min,max]]
            former=lo[2]>87.5 and hi[2]<104. and lo[1]>-24.
            print('dark',len(group),lo,hi,'replace' if former else 'keep')
            if former:dead.extend(group)
        if dead:
            bmesh.ops.delete(b,geom=dead,context='VERTS')
            b.to_mesh(part.data)
        b.free()
    accepted.append(part)
c.bench(precision=True)
name='SM_Photo_workbench_26D'
mesh=d.emit(name,accepted)
bounds=c.calculate(accepted+[mesh])
original=json.loads((d.out/'models.json').read_text('utf8'))[key]['bounds']
assert original==bounds,(original,bounds)
(d.out/'workbench-D.json').write_text(json.dumps(dict(name=name,bounds=bounds,new_slots=d.slots),indent=2),'utf8')
print('OK bench',name,bounds)
