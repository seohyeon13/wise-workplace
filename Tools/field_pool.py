"""Contiguous irregular liquid footprints, without intersecting square panes."""
from field_mesh import *
def pool(x,y,z,a,b,mat='wetFilm',phase=0.,rot=0.,thickness=.12):
    with local((x,y,z),rot):
        v=np.linspace(0.,2*np.pi,59)
        r=1.+.08*np.sin(v*2.+phase)+.062*np.sin(v*5.+.4+phase)+.045*np.sin(v*11.+.3*phase)+.021*np.cos(v*19.+phase)
        # A single film across the centre, then a flatter meniscus at its edges.
        xy=np.stack([r*a*np.cos(v),r*b*np.sin(v)],axis=-1)
        grid=[]
        for R,H in [(1.,0.),(.994,.36),(.978,.76),(.941,.969),(.832,1.),(.003,1.)]:
            grid.append(np.column_stack((xy*R,np.full(len(v),H*thickness))))
        g.skin(mat,grid,True)
        for j in range(9):
            i=(3+j*7)%53
            points=[(*p*.985,thickness*.91) for p in xy[i:i+3]]
            hose((.44,.55,.63,.071,1.123),points,max(.025,min(.126,b*.0039)),5)
