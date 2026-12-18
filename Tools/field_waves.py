"""Build tiling detail for the harbour material.
R,G are the slopes of a random short-wave field. B combines wave curvature
with a high-frequency layer for the wake and the breaking wavelets. No
colour or lighting is baked into the normal map.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
def detail(n=1024,span=21.6):
    rng=np.random.default_rng(82259)
    x,y=np.meshgrid(np.fft.fftfreq(n,d=span/n)*2.*np.pi,
                    np.fft.fftfreq(n,d=span/n)*2.*np.pi)
    # Suppress long wind waves. Their displacement and time dependence
    # are evaluated in world centimetres by the vertex shader instead.
    k=np.hypot(x,y)
    k[0,0]=1.e-4
    wx,wy=.719,.695
    power=(.087+.913*((wx*x+wy*y)/k)**2)*np.exp(-7.72/k**2-.000312*k**2)/k**4
    noise=np.fft.fft2(rng.normal(size=(n,n)))
    a=noise*np.sqrt(power)
    def normalize(b):
        return (b-np.mean(b))/np.std(b)
    def sample(v):
        return np.fft.ifft2(v*a).real
    slope=np.stack([sample(1j*x),sample(1j*y)],axis=2)
    slope=normalize(slope)
    # Small ridges stand out at the front of a crest, without a
    # predominance of repeated parallel wind streaks.
    ridge=normalize(sample(k*k))
    height=normalize(sample(1.))
    mix=np.tanh(.611*height+.323*ridge)
    slope*=np.expand_dims(1.+.244*mix,axis=-1)
    bits=rng.normal(size=(n,n))
    fleck=.29*bits
    for scale,weight in [(1.7,.30),(4.1,.24),(11.,.14),(29.,.087)]:
        fleck+=normalize(gaussian_filter(bits,scale,mode='wrap'))*weight
    white=normalize(ridge*.56+fleck+.16*height)
    dd=np.column_stack((slope.reshape(-1,2),white.ravel()))
    rgb=(np.clip(dd*.154+.5,0.,1.)*255.+.5).astype(np.uint8).reshape(n,n,3)
    folder=Path(__file__).resolve().parents[1]/'SourceArt/Field/Surfaces'
    Image.fromarray(rgb).save(folder/'T_FieldWaves.png')
    print(n,'ocean map',np.std(rgb,axis=(0,1)).round(1))
if __name__=='__main__':detail()
