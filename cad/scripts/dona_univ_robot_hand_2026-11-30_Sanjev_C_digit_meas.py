import numpy as np,trimesh
from holes3d import L,axial_holes
def sec_ext(b,z):
    s=b.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    if s is None: return None
    v=s.vertices; return np.round(v[:,:2].max(0)-v[:,:2].min(0),1), np.round((v[:,:2].max(0)+v[:,:2].min(0))/2,1)
def measure(b):
    """base outline, hinge hole (axis angle, centre, z, r), material intervals along the hole axis"""
    e,c=sec_ext(b,0.4); out=dict(base=e.tolist(),base_c=c.tolist(),h=round(float(b.extents[2]),1))
    hs=[f for f in axial_holes(b,rmin=0.9,rmax=1.7,step=0.75) ]
    if hs:
        a,pt,r,span,nn=hs[0]; n=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0]); t=np.array([-n[1],n[0],0])
        # material along the axis line (ray-cast style by sampling contains)
        os_=np.arange(-30,30,0.25); P=np.array([pt+n*o+t*0+np.array([0,0,0]) for o in os_])
        # sample just outside the hole radius, above the hole
        Q=P+np.array([0,0,r+0.6]); ins=b.contains(Q); iv=[];st=None
        for o,i in zip(os_,ins):
            if i and st is None: st=o
            if not i and st is not None: iv.append((round(st,1),round(o,1))); st=None
        ctr=pt+n*np.mean([iv[0][0],iv[-1][1]]) if iv else pt
        out.update(axis=a,z=float(pt[2]),r=r,solid=iv,kind="fork" if len(iv)>=2 else "tongue",hinge_xy=np.round(ctr[:2],1).tolist())
    else: out.update(kind="tip")
    return out
if __name__=="__main__":
    for nm in ("Index3","Majeure3","ringfinger3","Auriculaire3","thumb5"):
        print(nm)
        for i,b in enumerate(L(nm).split(only_watertight=False)): print("  ",i,measure(b))
