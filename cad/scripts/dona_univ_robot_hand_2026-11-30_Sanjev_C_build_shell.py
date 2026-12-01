import sys,os,pickle,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from loftlib import rrect,loft
from trimesh.creation import box as BOX, cylinder as CYL
from trimesh.transformations import rotation_matrix as R
from shapely.geometry import Polygon, box as SBOX
from shapely import affinity
OUT="/root/work/v2/out"
U=lambda ms: trimesh.boolean.union([m for m in ms if m is not None],engine="manifold")
Dif=lambda a,ms: trimesh.boolean.difference([a]+[m for m in ms if m is not None],engine="manifold")
Int=lambda a,b: trimesh.boolean.intersection([a,b],engine="manifold")
WALL=3.0
rim=pickle.load(open("/root/work/wrist_rim.pkl","rb"))
rim=affinity.translate(rim,-rim.centroid.x,-rim.centroid.y)
rb=rim.bounds; print("InMoov wrist rim:",round(rb[2]-rb[0],1),"x",round(rb[3]-rb[1],1),"mm")
# spine sits with its floor at Y=0; centre the shell on the spine's mid height
YC=P.Y_RIB/2.0            # 25.8
def sec(w,h,r): return rrect(w,h,r,cx=0.0,cy=YC)
rim_at = affinity.translate(rim,0.0,YC)
OUTER=[(-P.FLANGE_T-4, sec(66,58,11)),
       ( 20.0,         sec(70,62,12)),
       (120.0,         sec(70,62,12)),
       (152.0,         sec(70,58,12)),
       (176.0,         sec(69,44,12)),
       (196.0,         rim_at)]
INNER=[(z, p.buffer(-WALL,join_style=1,resolution=16)) for z,p in OUTER]
INNER=[(OUTER[0][0]-1,INNER[0][1])]+INNER[1:-1]+[(OUTER[-1][0]+1,INNER[-1][1])]
shell=Dif(loft(OUTER),[loft(INNER)])
print("shell solid:",round(shell.volume/1000,1),"cm3  watertight",shell.is_watertight,np.round(shell.extents,1))
# ---- split left / right with a step lap so the halves overlap rather than butt ----
BIG=500
def halfspace(sign,offset=0.0):
    b=BOX(extents=[BIG,BIG,BIG]); b.apply_translation([sign*BIG/2+offset,0,0]); return b
mid_skin=Dif(loft(OUTER),[loft([(z,p.buffer(-WALL/2,join_style=1,resolution=16)) for z,p in OUTER])])
tongue=Int(Int(shell,mid_skin), Int(halfspace(+1,-3.0),halfspace(-1,0.0)))   # outer half of the wall, x in [-3,0]
right=U([Int(shell,halfspace(+1)),tongue])
left =Dif(shell,[halfspace(+1),tongue])
for nm,m in (("right",right),("left",left)):
    m=max(m.split(only_watertight=False),key=lambda x:x.volume)
    print(f"  {nm:5s} {m.volume/1000:6.1f} cm3  ext {np.round(m.extents,1)}  watertight={m.is_watertight}  fits P1S={all(v<P.P1S for v in m.extents)}")
    m.export(f"{OUT}/forearm_shell_{nm}.stl")
pickle.dump(dict(OUTER=OUTER,INNER=INNER,YC=YC,WALL=WALL),open("/root/work/v2/shellparams.pkl","wb"))
