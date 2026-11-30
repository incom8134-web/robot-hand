import sys,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import Dif,blk,ext,report,fix
from shapely.ops import unary_union
from shapely.geometry import Polygon
OUT="/root/work/v2/out"
def outer_at(m,z):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    pl,_=s.to_2D(); u=unary_union(list(pl.polygons_full))
    gs=[u] if u.geom_type=="Polygon" else list(u.geoms)
    return unary_union([Polygon(g.exterior) for g in gs])
for side in ("left","right"):
    m=fix(trimesh.load(f"{OUT}/forearm_shell_{side}_raw.stl" if os.path.exists(f"{OUT}/forearm_shell_{side}_raw.stl")
                       else f"{OUT}/forearm_shell_{side}.stl",force="mesh"))
    if not os.path.exists(f"{OUT}/forearm_shell_{side}_raw.stl"):
        m.export(f"{OUT}/forearm_shell_{side}_raw.stl")
    cuts=[]
    for z in (36.0,138.0):
        o=outer_at(m,z)
        if o.is_empty: continue
        ring=o.buffer(1.2,join_style=1,resolution=16).difference(o.buffer(-0.6,join_style=1,resolution=16))
        c=ext(ring,1.2,z)
        if c is not None: cuts.append(c)
    for i in range(3):
        cuts.append(blk(-60,60,P.Y_RIB/2-16+i*5.5,P.Y_RIB/2-13.5+i*5.5,60.0,96.0))
    out=fix(Dif(m,cuts))
    report(f"forearm_shell_{side}",out)
    out.export(f"{OUT}/forearm_shell_{side}.stl")
