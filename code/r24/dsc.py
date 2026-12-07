import numpy as np
npdf = lambda x, m, s: np.exp(-0.5*((x - m)/s)**2)/(s*np.sqrt(2*np.pi))
PI = np.array([.02, .05, .1, .15, .2, .25, .3, .4, .5, .6, .7])
def detect(d, a, sigma, H, U):
    v = sigma*sigma*2/(2 - min(a, .999)); g = np.exp(-0.5*d*d/v)/np.sqrt(2*np.pi*v)
    return H*U/(H*U + (1 - H)*g)
