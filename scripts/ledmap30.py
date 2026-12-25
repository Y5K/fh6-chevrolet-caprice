import os,numpy as np
_T=None
def ledmap(p,tri,lod):
    """glow picture position of every tail lamp point, looked up from the table written by lamp30"""
    global _T
    if _T is None: _T=dict(np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'out','led30.npz')))
    q,u=_T[f'p{lod}'],_T[f'u{lod}'];o=np.zeros((len(p),2));m=0
    for a in range(0,len(p),400): d=((p[a:a+400,None]-q[None])**2).sum(2);k=d.argmin(1);o[a:a+400]=u[k];m=max(m,d.min(1).max())
    assert m<1e-7,('lamp point not in table',m**.5);return o
