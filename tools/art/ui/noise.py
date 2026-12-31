import numpy as np
from PIL import Image
def f(n,lo,hi,seed):
    r=np.random.default_rng(seed);F=np.fft.fft2(r.standard_normal((n,n)));k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.fftfreq(n)[None])*n
    a=np.real(np.fft.ifft2(F*(np.maximum(k,.5)**-1.6)*(k>=lo)*(k<=hi)));a=(a-a.mean())/a.std();return np.clip(a*.2+.5,0,1)
Image.fromarray((f(256,1,60,1)*255).astype('uint8')).save('assets/ui/scene/cloud.png')
Image.fromarray((np.dstack([f(256,3,50,2),f(256,3,50,3),np.zeros((256,256))])*255).astype('uint8')).save('assets/ui/scene/ripple.png')
