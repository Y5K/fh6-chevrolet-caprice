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
    k='paint' if mat in PAINT else 'chrome' if mat in CHROME else 'plastic'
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
import json;A=sys.argv[sys.argv.index('--')+1:];FIT=json.loads(A[1]) if len(A)>1 else {};SLOTS=A[2] if len(A)>2 else 'slots.npz'
D={};tot=[0]*4;sc=bpy.context.scene
for (s,k),L in sorted(B.items()):
    P=np.concatenate(L).reshape(-1,3);P[:,2]=fitz(P[:,2]);P[:,1]-=.139
    q,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    me=bpy.data.meshes.new(s);me.from_pydata(q.tolist(),[],F[:,::-1].tolist());me.validate();ob=bpy.data.objects.new(s,me);sc.collection.objects.link(ob)
    n0=len(me.polygons);row=[]
    for l,r in enumerate((.42,.13,.045,.016)):
        if n0<1500: r=(1,.6,.3,.12)[l]
        elif n0>20000 and (s,k)!=('bumperR','paint'): r=((.15,.045,.018,.008) if k=='paint' else (.11,.035,.014,.007))[l]
        r*=FIT.get(s+'|'+k,1)
        md=ob.modifiers.new('d','DECIMATE');md.ratio=r;e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m2=bpy.data.meshes.new_from_object(e);ob.modifiers.clear()
        m2.set_sharp_from_angle(angle=math.radians(50));m2.shade_smooth() if False else m2.polygons.foreach_set('use_smooth',np.ones(len(m2.polygons),bool));m2.update();m2.calc_loop_triangles()
        nv=len(m2.vertices);v=np.zeros(nv*3);m2.vertices.foreach_get('co',v);nt=len(m2.loop_triangles);tl=np.zeros(nt*3,int);tv=np.zeros(nt*3,int);m2.loop_triangles.foreach_get('loops',tl);m2.loop_triangles.foreach_get('vertices',tv)
        cn=np.zeros(len(m2.loops)*3);m2.corner_normals.foreach_get('vector',cn);D[f'{s}|{k}|{l}|p']=v.reshape(-1,3)[tv].reshape(-1,3,3);D[f'{s}|{k}|{l}|n']=cn.reshape(-1,3)[tl].reshape(-1,3,3)
        tot[l]+=nt;row.append(nt)
    print('SLOT',s,k,n0,row,q.min(0).round(2).tolist(),q.max(0).round(2).tolist())
print('TOTAL',tot);np.savez(out+'/'+SLOTS,**D)
