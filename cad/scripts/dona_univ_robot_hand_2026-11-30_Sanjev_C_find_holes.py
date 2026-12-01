import numpy as np,trimesh,os
SRC="/mnt/user-data/uploads/Left Hand robot InMoov - 18939/files"
L=lambda n: trimesh.load(os.path.join(SRC,n+".stl"),force="mesh")
def axial_holes(m,angles=range(0,180,5),rmin=1.0,rmax=2.6,step=1.5):
    """holes whose axis lies in the XY plane; returns (angle, point on axis (3), radius, span)"""
    found=[]
    for a in angles:
        n=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0.0])
        pr=m.vertices@n; hits=[]
        for o in np.arange(pr.min()+0.7,pr.max()-0.7,step):
            s=m.section(plane_origin=n*o,plane_normal=n)
            if s is None: continue
            try: p,T=s.to_2D()
            except Exception: continue
            for poly in p.polygons_full:
                for ring in poly.interiors:
                    c=np.array(ring.coords); ctr=c.mean(0); r=np.linalg.norm(c-ctr,axis=1)
                    if rmin<r.mean()<rmax and r.std()<0.12*r.mean() and len(c)>=10:
                        w=(T@np.array([ctr[0],ctr[1],0,1]))[:3]; hits.append((o,w,r.mean()))
        # group by lateral position
        used=[False]*len(hits)
        for i,(o,w,r) in enumerate(hits):
            if used[i]: continue
            grp=[(o,w,r)]; used[i]=True
            for j in range(i+1,len(hits)):
                if not used[j] and np.linalg.norm((hits[j][1]-w)-n*((hits[j][1]-w)@n))<0.6: grp.append(hits[j]); used[j]=True
            if len(grp)>=2:
                os_=[g[0] for g in grp]; pt=np.mean([g[1]-n*(g[1]@n) for g in grp],axis=0)
                found.append((a,np.round(pt,1),round(np.mean([g[2] for g in grp]),2),(round(min(os_),1),round(max(os_),1)),len(grp)))
    # keep best angle per axis location
    out=[]
    for f in sorted(found,key=lambda f:-f[4]):
        if all(np.linalg.norm(f[1]-g[1])>3 or abs(((f[0]-g[0]+90)%180)-90)>25 for g in out): out.append(f)
    return out
if __name__=="__main__":
    wl=L("WristlargeV4"); print("WristlargeV4")
    for f in axial_holes(wl): print("  axis %3d deg  at %s  r %.2f  along %s  n=%d"%f)
    for nm in ("thumb5","Index3"):
        for i,b in enumerate(L(nm).split(only_watertight=False)):
            print(nm,"body",i,np.round(b.bounds,1).tolist())
            for f in axial_holes(b): print("  axis %3d deg  at %s  r %.2f  along %s  n=%d"%f)
