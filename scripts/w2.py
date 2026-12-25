import bpy,numpy as np
from mathutils import Vector
for o in bpy.data.objects:
    if o.type!='MESH': continue
    b=np.array([o.matrix_world@Vector(c) for c in o.bound_box]);o.data.calc_loop_triangles();print('W',o.name,[s.material.name if s.material else None for s in o.material_slots][:4],len(o.data.loop_triangles),b.min(0).round(2),b.max(0).round(2))
