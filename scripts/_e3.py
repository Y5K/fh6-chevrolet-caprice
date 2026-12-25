s=open('front27.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
r("LOW[:,1]=np.polynomial.polynomial.polyval(xl,np.polynomial.polynomial.polyfit(xl,LOW[:,1],2))","LOW[:,1]=np.polynomial.polynomial.polyval(np.sqrt(xl**2+.025**2),np.polynomial.polynomial.polyfit(xl,LOW[:,1],2))")
r("yc=lambda x:TOP+(low(x)-TOP)*fr;xe=.30","so=lambda x:np.sqrt(np.asarray(x,float)**2+.055**2);yc=lambda x:TOP+(low(so(x))-TOP)*fr;xe=.30")
r("z=Zp(X,y)-.0075;pr=[(-.0030,-.0260),(-.0052,-.0012),(.0030,.0),(.0055,-.0036),(.0048,-.0270)]","z=Zp(so(X),y)-.0070;pr=[(-.0034,-.0270),(-.0054,.0008),(.0028,-.0016),(.0056,-.0052),(.0046,-.0280)]")
r("nc=(9,4,2,2)[l]","nc=(10,5,3,2)[l]")
# yellow indicator bulbs: same faces, laid on the reflector strip just under the lens
r("for l_ in(0,):","""from mathutils.bvhtree import BVHTree;from mathutils import Vector
tree=lambda T:BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist())
C_,G_=tree(D['headL|chrome|0|p'].astype(float)),tree(Z['headglassL|glass|0|p'].astype(float));p0=C_.ray_cast(Vector((-.735,.6305,2.4)),Vector((0,0,-1)),1)[0]
nn=np.array([-.55,.60,.57]);ring=[]
for a in np.linspace(0,2*np.pi,9)[:-1]:
    h=C_.ray_cast(Vector((-.735+.012*np.cos(a),.6305+.008*np.sin(a),2.4)),Vector((0,0,-1)),1)
    if h[0]: ring.append(np.array(h[0]))
ring=np.array(ring);nn=np.linalg.svd(ring-ring.mean(0))[2][2];nn*=np.sign(nn[2]);t1=nz(np.cross([0,1.,0],nn));t2=np.cross(nn,t1);p0=np.array(p0);print('indicator at',p0.round(3),'facing',nn.round(2));mg=[]
for l in range(4):
    P=Z[f'indL|amber|{l}|p'].astype(float);q=P.reshape(-1,3);c=(q.min(0)+q.max(0))/2 if l==0 else c0;c0=c;U=(q-c)/.0148;o=[];no=[]
    for w_ in U:
        a,b,e=w_@t1,w_@t2,w_@nn;b_=p0+t1*a*.0150+t2*b*.0098;h=C_.ray_cast(Vector(b_+nn*.02),Vector(-nn),.05);b_=np.array(h[0]) if h[0] else b_;g=G_.ray_cast(Vector(b_+nn*1e-4),Vector(nn),.05)[3] or .003;o.append(b_+nn*(min(.0014*max(e,0)+.0004,g*.8) if e>-.15 else -.002));no.append(nz(t1*a*.35+t2*b*.35+nn*max(e,.2)))
        if e>.3: mg.append(g*1e3)
    o=np.array(o).reshape(-1,3,3);no=np.array(no).reshape(-1,3,3)
    for s in'LR':
        f=(lambda q:q) if s=='L' else (lambda q:(q*np.array([-1,1,1]))[:,::-1]);OO,NO=f(o),f(no);setk(f'ind{s}|amber',l,OO,NO)
print('space under the lens mm',round(min(mg),2),round(max(mg),2))
for l_ in(0,):""")
r("for k in('orng|chrome','grins|plastic',","for k in('indL|amber','indR|amber','orng|chrome','grins|plastic',")
open('front27.py','w').write(s)
