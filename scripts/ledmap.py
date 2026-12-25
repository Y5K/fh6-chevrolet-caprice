import numpy as np
def ledmap(p,tri,lod):
    """glow picture position for the tail lamp: one LED per separate cell, an even dim glow on the bowl behind"""
    _,w=np.unique(np.round(p*20000).astype(int),axis=0,return_inverse=True);w=w.reshape(-1);tw=w[tri];c=np.arange(w.max()+1)
    while True:
        c0=c.copy();k=c[tw].min(1)
        for j in range(3): np.minimum.at(c,tw[:,j],k)
        c=c[c]
        if (c==c0).all(): break
    c=c[w];u=np.zeros((len(p),2))
    for q in np.unique(c):
        s=c==q;lo,hi=p[s].min(0),p[s].max(0);e=np.maximum(hi-lo,1e-5);r=(p[s]-lo)/e;a=np.column_stack([r[:,0],1-r[:,1]])
        if lod<2 and max(e[0],e[1])>.05: u[s]=[.5,.11]            # bowl
        elif lod<2: u[s]=.5+(a-.5)*.70                              # one LED cell
        else: u[s]=.5+(a-.5)*.60
    return u
