import sys;a=sys.argv[sys.argv.index('--')+1:];sys.path.insert(0,a[0]);from fz import *
R=a[1]+'/Scene/'
for f in('Exterior/Trunk/wing_a','Exterior/SecondaryLights/taillightCBulbs_a','Exterior/SecondaryLights/glassRTL_a','Exterior/SecondaryLights/glassCTL_a','Exterior/BumperR/glassBumperRSideMarkers_a','Exterior/BumperR/bumperRSideMarkers_a','Exterior/Chassis/exhaust_a','_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/bumperf/bumperf_a','_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/doors/doorhandlelr_a','_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/sideskirts/skirtl_a','_library/scene/HOL_HSVGTS_Alt_001/Scene/exterior/primarylights/headlightl_a'):
    try: M=Model(R+f+'.modelbin');print(f.split('/')[-1],sorted({(m.bone,M.mats[m.mat][0]) for m in M.meshes if m.mat>=0}))
    except Exception as e: print(f,type(e).__name__,str(e)[:100])
