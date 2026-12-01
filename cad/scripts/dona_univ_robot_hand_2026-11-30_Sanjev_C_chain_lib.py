import sys,numpy as np,trimesh,importlib.util
sys.path.insert(0,'/root/work/v2'); sys.path.insert(0,'/root/work')
from util import Int
from holes3d import L,axial_holes
from digit_meas import measure
R=trimesh.transformations.rotation_matrix; Tm=trimesh.transformations.translation_matrix
Rx=lambda d:R(np.radians(d),[1,0,0]); Ry=lambda d:R(np.radians(d),[0,1,0]); Rz=lambda d:R(np.radians(d),[0,0,1])
def piece(b):
    """piece frame: origin at hinge centre (or base centre for a tip), hole axis = X, +Z from base to hinge"""
    m=measure(b); q=b.copy()
    if m["kind"]=="tip":
        q.apply_translation([-m["base_c"][0],-m["base_c"][1],0]); m["hz"]=0.0; m["boff"]=np.zeros(2); return q,m
    if m["axis"]!=0: 
        q.apply_transform(Rz(-m["axis"])); m2=measure(q); m2["h"]=m["h"]; m=m2
    hx,hy=m["hinge_xy"]; q.apply_translation([-hx,-hy,-m["z"]])
    m["hz"]=m["z"]; m["boff"]=np.array(m["base_c"])-np.array([hx,hy])     # base centre relative to hinge, xy
    return q,m
def sweep(F,T,c,angs):
    out=[]
    for a in angs:
        q=T.copy(); q.apply_transform(Rx(180+a)@Rz(180*c)); out.append(float(Int(F,q).volume))
    return out
