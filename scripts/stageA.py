# Sort Caprice geometry into HSV slots, fit it to the HSV axles, and export 4 detail levels.
import bpy,sys,bmesh,math,numpy as np
from collections import defaultdict
out=sys.argv[sys.argv.index('--')+1];SC=2.563
bpy.ops.wm.open_mainfile(filepath=out+'/caprice.blend')
def fitz(z): return np.interp(z,[-9,-.75,1.10,9],[-9-.1562,-.75-.1562,1.10-.2619,9-.2619])
PAINT={'carpaint'};CHROME={'chrome','gold','mirror'}
def slot(mat,lo,hi,lamp):
    """pick (slot, material kind) from bounds in un-fitted car space: x right, y up, z forward"""
    c=(lo+hi)/2;side='L' if c[0]<0 else 'R';wide=hi[0]-lo[0]>1.0
    if mat=='windowglass':
        if wide: return ('glassF' if c[2]>0 else 'glassR','glass')
        return ('glassD'+side if c[2]>.1 else 'glassQ'+side,'glass')
    if mat=='clearglass': return ('headglass'+side,'glass') if c[2]>1.5 else ('body','chrome')
    if mat in('led','lens'): return 'head'+side,'lamp'
    if mat in('redglassss','redglasslight'): return 'tail'+side,'red'
    if mat=='redled': return 'tail'+side,'lamp'
    if lamp: return ('head' if c[2]>0 else 'tail')+side,'chrome'
    k='paint' if mat in PAINT else 'gold' if mat=='gold' else 'chrome' if mat in CHROME else 'plastic'
    if k=='paint' and abs(c[0])<.05 and wide and lo[2]>1.15 and lo[1]>.5: return 'hood',k
    if k=='paint' and abs(c[0])<.05 and wide and hi[2]<-1.85 and lo[1]>.65: return 'trunk',k
    if k!='paint' and hi[2]<-2.2 and lo[1]>.72 and abs(c[0])<.55: return 'trunk',k
    if not wide and lo[2]>-.25 and hi[2]<1.12 and abs(c[0])>.55 and lo[1]>.24: return 'door'+side,k
    return 'body',k
B=defaultdict(list);log=defaultdict(int)
for o in [o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Object013')]:
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5);bmesh.ops.triangulate(bm,faces=bm.faces);bm.faces.ensure_lookup_table();bm.verts.index_update()
    V=np.array([[-v.co.x,v.co.z,-v.co.y] for v in bm.verts])*SC;seen=np.zeros(len(bm.faces),bool);lamp=o.name in('Chassis.067','Chassis.022')
    for f in bm.faces:
        if seen[f.index]: continue
        st=[f];seen[f.index]=True;fs=[]
        while st:
            g=st.pop();fs.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if not seen[h.index]: seen[h.index]=True;st.append(h)
        T=np.array([[v.index for v in g.verts] for g in fs]);M=np.array([g.material_index for g in fs])
        for mi in np.unique(M):
            t=T[M==mi];nm=o.data.materials[mi].name;p=V[np.unique(t)];lo,hi=p.min(0),p.max(0)
            if o.name in('bumper_f','Rear_Bumper001'):
                parts=[('bumperF' if o.name[0]=='b' else 'bumperR','paint' if nm in PAINT else 'chrome' if nm in CHROME else 'plastic',t)]
            elif nm in PAINT and lo[2]<-1 and .9<hi[2]<1.2 and hi[0]-lo[0]<.4 and hi[1]<1.1: # joined front+rear door skin
                c=V[t].mean(1);cut=c[:,2]>-.035-.0714*(c[:,1]-.35);s='L' if lo[0]<0 else 'R';parts=[('door'+s,'paint',t[cut]),('body','paint',t[~cut])]
            elif nm in('redglassss','orangeglass','led','lens','redled','clearglass') and lo[0]<-.05 and hi[0]>.05:
                c=V[t].mean(1)[:,0]<0;a=slot(nm,lo,np.minimum(hi,[-.01,9,9]),lamp);b=slot(nm,np.maximum(lo,[.01,-9,-9]),hi,lamp);parts=[(*a,t[c]),(*b,t[~c])]
            else: parts=[(*slot(nm,lo,hi,lamp),t)]
            for s,k,tt in parts:
                if len(tt): B[s,k].append(V[tt]);log[s,k]+=len(tt)
    bm.free()

# stage A: fitted triangles + source corner normals per slot, hidden surfaces marked
import time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R={}
for (s,k),L in sorted(B.items()):
    P=np.concatenate(L).reshape(-1,3);P[:,2]=fitz(P[:,2]);P[:,1]-=.139
    q,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];R[s,k]=(q,F)
occ=[q[F] for (s,k),(q,F) in R.items() if k not in('glass',) and not s.startswith('headglass')];O=np.concatenate(occ);print('occluder tris',len(O))
np.savez(out+'/rawslots.npz',**{f'{s}|{k}|q':v[0] for (s,k),v in R.items()},**{f'{s}|{k}|F':v[1] for (s,k),v in R.items()},occ=O)
