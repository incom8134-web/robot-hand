import numpy as np, trimesh
from shapely.geometry import Polygon, Point
from shapely import affinity
def rrect(w,h,r,cx=0.0,cy=0.0,n=16):
    """rounded rectangle centred on (cx,cy)"""
    from shapely.geometry import box
    p=box(cx-w/2,cy-h/2,cx+w/2,cy+h/2).buffer(-r,join_style=1,resolution=n).buffer(r,join_style=1,resolution=n)
    return p
def resample(poly,N,centre=None):
    """N points by equal arc length, consistently ordered from the +X axis about the centroid"""
    if poly.geom_type!="Polygon":
        poly=max(poly.geoms,key=lambda g:g.area)
    ring=poly.exterior
    if ring.is_ccw is False: ring=Polygon(list(ring.coords)[::-1]).exterior
    L=ring.length
    pts=np.array([ring.interpolate(L*i/N).coords[0] for i in range(N)])
    c=np.array(centre if centre is not None else poly.centroid.coords[0])
    ang=np.arctan2(pts[:,1]-c[1],pts[:,0]-c[0])
    k=int(np.argmin(np.abs(((ang+np.pi)%(2*np.pi))-np.pi)))
    return np.roll(pts,-k,axis=0)
def loft(sections,N=160,cap=True):
    """sections: list of (z, shapely Polygon). Returns a watertight Trimesh."""
    rings=[]
    for z,p in sections:
        rings.append(np.column_stack([resample(p,N),np.full(N,z)]))
    V=np.vstack(rings); F=[]
    ns=len(rings)
    for s in range(ns-1):
        a=s*N; b=(s+1)*N
        for i in range(N):
            j=(i+1)%N
            F.append([a+i,a+j,b+j]); F.append([a+i,b+j,b+i])
    if cap:
        for idx,sgn in ((0,-1),(ns-1,1)):
            base=idx*N; z=rings[idx][0,2]
            cen=len(V); V=np.vstack([V,[rings[idx][:,0].mean(),rings[idx][:,1].mean(),z]])
            for i in range(N):
                j=(i+1)%N
                F.append([base+i,base+j,cen][::sgn])
    m=trimesh.Trimesh(vertices=V,faces=np.array(F),process=True)
    trimesh.repair.fix_normals(m)
    return m
