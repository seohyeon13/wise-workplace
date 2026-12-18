"""Read front-to-back cross sections through the revised FBX at three door centres."""
from pathlib import Path
import bpy,numpy as np,sys
root=Path(__file__).resolve().parents[1]
src=root/'SourceArt/Press/Campus'
def inspect(filename,x_min,x_max,center):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=.01
    bpy.ops.import_scene.fbx(filepath=str(src/filename))
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        me=o.data
        p=np.ones((len(me.vertices),4),'f')
        v=np.zeros((len(p),3),'f')
        me.vertices.foreach_get('co',v.ravel())
        p[:,:3]=v
        xyz=(p@np.array(o.matrix_world).T)[:,:3]
        xyz[:,1]*=-1
        d={}
        me.calc_loop_triangles()
        tris=np.empty(len(me.loop_triangles)*3,'i')
        me.loop_triangles.foreach_get('vertices',tris)
        q=xyz[tris.reshape(-1,3)]
        lo,hi=q.min(1),q.max(1)
        mask=(hi[:,0]>=x_min)&(lo[:,0]<=x_max)&(hi[:,1]>=center-7.)&(lo[:,1]<=center+7.)&(hi[:,2]>5.)&(lo[:,2]<215.)
        for k in np.where(mask)[0]:
            vv=me.loop_triangles[k]
            label=me.materials[vv.material_index].name
            t=q[k]
            if t[:,0].max()-t[:,0].min()<.001 and t[:,0].mean() not in range(-1800,1800):pass
            d[(label,tuple(np.round(lo[k],1)),tuple(np.round(hi[k],1)))]=1
        if d:
            print(filename,o.name,len(me.vertices),len(d))
            for label,a,b in list(d)[:28]:
                print('   ',label,','.join(str(round(float(x),1)) for x in a),'->',','.join(str(round(float(x),1)) for x in b))
suffix=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Y01'
inspect('SM_Park_Hall_'+suffix+'.fbx',931.,1315.,1100.)
inspect('SM_Park_Dock_'+suffix+'.fbx',962.,1300.,600.)
