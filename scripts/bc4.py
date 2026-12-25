import numpy as np,struct
def bc4(b,w,h):
    n=(w//4)*(h//4);B=np.frombuffer(b[:n*8],np.uint8).reshape(n,8).astype(np.int64);a,c=B[:,0],B[:,1];bits=sum(B[:,2+i]<<(8*i) for i in range(6));T=np.zeros((n,8));T[:,0]=a;T[:,1]=c;g=a>c
    for i in range(1,7): T[g,i+1]=((7-i)*a[g]+i*c[g])/7
    for i in range(1,5): T[~g,i+1]=((5-i)*a[~g]+i*c[~g])/5
    T[~g,6]=0;T[~g,7]=255
    px=np.stack([T[np.arange(n),(bits>>(3*k))&7] for k in range(16)],1).reshape(h//4,w//4,4,4);return px.transpose(0,2,1,3).reshape(h,w)
