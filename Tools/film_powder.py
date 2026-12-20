"""S19. Powder settled on the lip of the inspection port, in local cm."""
import math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

from film_core import T, V, ang, bell, ramp, ring, world, g

# Unoccupied regions below the name patches in the 1024 px Shots atlas.
# The long narrow UV strip follows the slope of the bank, not the camera.
BANK = (8, 888, 1008, 128)
LINER = (508, 656, 508, 216)


def tile(rect, rgb):
    x, y, w, h = rect
    assert rgb.shape == (h, w, 3) and world.signs.size == 1024
    pixels = np.clip(np.rint(rgb), 0, 255).astype('uint8')
    world.signs.img.paste(Image.fromarray(pixels), (x, y))


def uv(rect, u, v):
    x, y, w, h = rect
    return np.stack((x+1.5+u*(w-3), y+1.5+v*(h-3)), axis=-1)/1024.


def grain(rng, shape, sigma):
    a = rng.normal(size=shape)
    if sigma:
        a = gaussian_filter(a, sigma, mode='reflect')
    return a/max(a.std(), 1.e-8)


def liner(rng):
    """Recessed, worn metal with fines adhering to its lower wall."""
    _, _, w, h = LINER
    z, x = np.mgrid[1:-1:complex(h), -1:1:complex(w)]
    r = np.hypot(x, z)
    scratches = grain(rng, x.shape, (.36, 5.))
    patina = grain(rng, x.shape, (4, 10))
    fines = grain(rng, x.shape, (.28, .98))
    smudge = grain(rng, x.shape, (1.5, 2.7))
    # Darken the recess at the rolled rim. Residue is concentrated below
    # the visible lip with sparse speckling on the sides and back wall.
    metal = 1.+.049*scratches+.075*patina+.08*fines-.37*r**3+.1*x-.12*z
    shade = metal[..., None]*[49., 48., 45.]
    coverage = np.clip((-.18-z)*.61 + .24*r**4 + .086*patina + .071*smudge, 0, 1)
    veil = (.18+.82*np.clip(.18+fines*.46, 0, 1))*coverage**1.34
    shade += veil[..., None]*[112., 88., 56.]
    tile(LINER, shade)
    theta, radius = np.meshgrid(np.linspace(-math.pi, math.pi, 121), np.linspace(.01, 37.3, 10))
    x, z = np.sin(theta)*radius, -np.cos(theta)*radius
    g.skin('msg', np.stack((x, .37*(radius/37.3)**4, z), axis=-1), True,
           uv(LINER, .5+x/75., .5-z/75.))
    ring('darkSteel', (0, 2.4, 0), 36.4, 37.8, 5.3, 1, 96)
    ring('iron', (0, 5., 0), 36.5, 38., .56, 1, 96)
    ring('zinc', (0, 5.25, 0), 36.4, 36.67, .25, 1, 96)


def crumbs(rng, centers, sizes, brightness):
    """Tiny loose aggregates in a single draw, with irregular rounded tips."""
    count = len(centers)
    a = np.arange(5)*math.tau/5
    template = np.array([[0., 0., -.65], *zip(np.cos(a), np.sin(a), np.zeros(5)), [0., 0., .81]])
    # SFM4 stores four indices. Keep the two caps separate for outward normals.
    quads = np.array([q for j in range(5) for q in
                      ([j+1, 0, (j+1)%5+1, (j+1)%5+1],
                       [(j+1)%5+1, 6, j+1, j+1])])
    vertices = template[None, :, :]*rng.uniform(.77, 1.21, (count, 7, 3))
    points = centers[:, None, :]+vertices*sizes[:, None, None]
    faces = quads[None, :, :]+7*np.arange(count)[:, None, None]
    color = np.tile([.48, .372, .231, .002, .951], (count, 7, 1))
    color[:, :, :3] *= brightness[:, None, None]*rng.uniform(.84, 1.12, (count, 7, 1))
    g.add(color.reshape(-1, 5), points, faces, smooth=True)


def sediment(s):
    rng = np.random.default_rng(19033)
    # The access cap opens at 2.18 s. Nothing should poke through the steel
    # in the wide shot, when the cap is closed.
    with s.prop('사일로 내부', (-17., 88.82, 418.), begin=2.92, casts=False):
        liner(rng)
        _, _, w, h = BANK
        v, u = np.mgrid[0:1:complex(h), 0:1:complex(w)]
        x = (u-.5)*63.
        floor = -np.sqrt(36.56**2-x*x)
        swell = grain(rng, x.shape, (14., 43.))
        ripple = grain(rng, x.shape, (4., 13.))
        grit = grain(rng, x.shape, 1.45)
        speck = grain(rng, x.shape, .41)
        crest = -27.4 + 5.*np.exp(-((x+7.)/9.)**2)+2.9*np.exp(-((x-13.)/5.9)**2)
        height = np.maximum(0., crest-floor+.44*swell+.165*ripple)
        height += .20+.53*np.exp(-(x/21.)**4)
        # A broad shallow ridge against the back, two loose drifts on the
        # shelf and a thin, broken tail tapering up each side of the rim.
        front = 4.65+5.4*np.exp(-(x/20.)**4)+.31*swell+.13*ripple
        y = .18+v*front
        relief = .18*ripple+.069*grit+.026*speck
        z = floor+height*(1.-v**1.52)+relief*np.sin(v*math.pi)**.44-.11*v**8
        p = np.stack((x,y,z), axis=-1)
        # Bake fine grain and the soft contact shadow into material space.
        # Coarser ridges retain real normals and parallax as the camera moves.
        # The bank is nearly 3 times denser across than down its slope
        # in texture space. Sample round grains at that physical aspect.
        fines = grain(rng, x.shape, (.29,.93))
        pore = grain(rng, x.shape, (.67,2.1))
        clumps = grain(rng, x.shape, (1.56,4.75))
        crust = np.maximum(0.,clumps-.54)**1.36
        micro = .059*fines+.037*pore+.024*clumps
        shadow = .49*np.exp(-v*21.)+.27*v**5+.17*(x/31.5)**4
        light = (1.-shadow)*(1.+.041*swell+.043*ripple+micro)
        # A low raking light catches the shoulders of loose aggregates.
        relief_light = .081*pore+.075*crust+.13*ripple
        light += 1.71*np.gradient(relief_light,axis=1)-np.gradient(relief_light,axis=0)
        light -= .12*np.maximum(0., -fines-1.19)
        color = light[..., None]*[191., 167., 128.]+swell[..., None]*[.7, 1.4, 2.8]
        tile(BANK, color)
        # Keep the sub-mm detail in the texture, the actual relief on the mesh.
        j, i = np.ix_(np.rint(np.linspace(0,h-1,41)).astype(int),
                      np.rint(np.linspace(0,w-1,213)).astype(int))
        g.skin('msg', p[j,i], True, uv(BANK, u[j,i], v[j,i]))
        n = 530
        coords = np.stack((rng.uniform(2,h-3,n), rng.uniform(5,w-6,n)))
        centers = np.stack([map_coordinates(a,coords,order=1) for a in (x,y,z)],axis=-1)
        sizes = .039+.187*rng.random(n)**3
        crumbs(rng, centers, sizes, rng.uniform(.56, 1.06, n))


def airborne(s):
    """Layered fines and short-lived grains carried out of the access port."""
    rng = np.random.default_rng(19407)
    for j in range(32):
        start = 6.135+j*.091+rng.uniform(-.016,.016)
        span = rng.uniform(.69, 1.14) if j%3==0 else rng.uniform(1.45, 2.02)
        a = ramp(start, start+span)
        jet = 1.-np.exp(-3.6*a)
        phase = rng.uniform(0,math.tau)
        reach = rng.uniform(14.,36.) if j%3==0 else rng.uniform(65.,139.)
        width = rng.uniform(21.,41.) if j%3==0 else rng.uniform(60.,108.)
        x = -20.+11.*math.sin(start*5.2)+jet*rng.uniform(-.52,.37)*reach
        x += 7.*np.sin(phase+5.*a)*a
        y = 94.+reach*(.61*jet+.39*a)
        z = 391.+rng.uniform(-2.,5.)+jet*rng.uniform(10.,35.)+a*rng.uniform(-16.,68.)
        z += a*9.*np.sin(phase+7.*a)
        radius = width*(.22+1.61*a**.76)*bell(start,start+.12,start+.44*span,start+span)
        s.puff('fines-%02d'%j, 4, V(x,y,z), radius, radius*rng.uniform(.68,1.16),
               start+.001, start+span)
    # The clusters disperse on independent paths. Air resistance slows their
    # initial motion; gravity pulls the heavier specks below the drifting mist.
    for j in range(21):
        start = 6.18+j*.134+rng.uniform(-.028,.028)
        span = rng.uniform(.56,.87)
        t = np.clip(T-start,0.,span)
        rate = rng.uniform(3.6,6.)
        travel = (1.-np.exp(-rate*t))/rate
        x = -17.+rng.uniform(-14,13)+rng.uniform(-188.,112.)*travel
        y = 96.+rng.uniform(190.,427.)*travel
        z = 390.+rng.uniform(88.,242.)*travel-164.*(t-travel)
        scale = .06+.94*bell(start,start+.053,start+span*.56,start+span)
        with s.prop('분말 입자 %02d'%j,V(x,y,z),ang(84.*t,31.*t,67.*t),scale,
                    start+.001,start+span,casts=False):
            crumbs(rng,rng.normal(0,1,(19,3))*[7.,6.,4.],rng.uniform(.047,.212,19),rng.uniform(.62,1.,19))
