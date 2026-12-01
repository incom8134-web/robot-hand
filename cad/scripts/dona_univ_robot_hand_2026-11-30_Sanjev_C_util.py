import numpy as np, trimesh
from trimesh.creation import box as _box, cylinder as _cyl, extrude_polygon as _ext
def fix(m):
    if m.is_volume: return m
    m=m.copy(); m.merge_vertices(); trimesh.repair.fill_holes(m); trimesh.repair.fix_normals(m)
    if not m.is_volume:
        m=max(m.split(only_watertight=False),key=lambda x:abs(x.volume))
        m.merge_vertices(); trimesh.repair.fill_holes(m); trimesh.repair.fix_normals(m)
    return m
def U(ms):
    ms=[fix(m) for m in ms if m is not None]
    return trimesh.boolean.union(ms,engine="manifold")
def Dif(a,ms):
    ms=[fix(m) for m in ms if m is not None]
    return trimesh.boolean.difference([fix(a)]+ms,engine="manifold")
def Int(a,b): return trimesh.boolean.intersection([fix(a),fix(b)],engine="manifold")
def blk(x0,x1,y0,y1,z0,z1):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1))
    m=_box(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def cylZ(r,z0,z1,x=0.0,y=0.0,s=40):
    z0,z1=sorted((z0,z1))
    c=_cyl(radius=r,height=z1-z0,sections=s); c.apply_translation([x,y,(z0+z1)/2]); return c
def ext(poly,h,z0=0.0):
    gs=[poly] if poly.geom_type=="Polygon" else list(poly.geoms)
    ms=[]
    for g in gs:
        if g.area<0.2: continue
        m=_ext(g,h); m.apply_translation([0,0,z0]); ms.append(fix(m))
    if not ms: return None
    return ms[0] if len(ms)==1 else U(ms)
def report(nm,m,lim=256.0):
    print(f"{nm:22s} {m.volume/1000:7.1f} cm3  ext {np.round(m.extents,1)}  watertight={m.is_watertight}  fitsP1S={all(v<lim for v in m.extents)}")
