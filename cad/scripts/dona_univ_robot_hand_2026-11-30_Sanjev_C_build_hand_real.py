"""Prototype C - InMoov right hand assembled on its real hinges.
Every joint is placed from measured pin holes; glue pairs are bed face to bed face.
Hand frame = WristlargeV4 as printed: fingers toward -Y, palm +Z, back of hand -Z, thumb side -X."""
import sys,pickle,numpy as np,trimesh,importlib.util
sys.path.insert(0,'/root/work/v2'); sys.path.insert(0,'/root/work')
from util import Int
from chain_lib import piece,Rx,Ry,Rz,Tm,L
spec=importlib.util.spec_from_file_location("hrc","/root/work/hand_ref_C.py"); hrc=importlib.util.module_from_spec(spec); spec.loader.exec_module(hrc)
PALM=np.array([0,0,1.0])
def axis_fit(m,c,ang,r=1.3,half=5.5):
    u=np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang)),0]); C=m.triangles_center-c
    al=C@u; d=np.linalg.norm(C-np.outer(al,u),axis=1); k=(d<r+0.5)&(np.abs(al)<half)
    N=m.face_normals[k]; w=m.area_faces[k]; _,_,vt=np.linalg.svd(N*w[:,None]); a=vt[-1]; a=a if a[0]>0 else -a
    P=m.triangles_center[k]; cc=P.mean(0); return a/np.linalg.norm(a),cc
def frame(x,y,o):
    x=x/np.linalg.norm(x); y=y-x*(y@x); y/=np.linalg.norm(y); M=np.eye(4); M[:3,0]=x; M[:3,1]=y; M[:3,2]=np.cross(x,y); M[:3,3]=o; return M
def phalanx(A,B,flipA,rotB):
    """D frame: proximal hinge at origin, +Z distal, palm = -Y. Returns meshes and the distal hinge point."""
    (a,ma),(b,mb)=A,B; FA=Rx(180) if flipA=="x" else Ry(180)
    qa=a.copy(); qa.apply_transform(FA); base=(FA[:3,:3]@np.array([ma["boff"][0],ma["boff"][1],0]))[:2]
    RB=Rz(rotB); off=(RB[:3,:3]@np.array([mb["boff"][0],mb["boff"][1],0]))[:2]
    h=np.array([base[0]-off[0],base[1]-off[1],ma["hz"]+mb["hz"]])
    qb=b.copy(); qb.apply_transform(Tm(h)@RB); return [qa,qb],h
def finger(name,lugmesh,c0,ang,fixed):
    P={i:piece(b) for i,b in enumerate(L(name).split(only_watertight=False))}
    u,c=axis_fit(lugmesh,np.array(c0),ang)
    D0=frame(-u,-PALM,c)                      # +Z of D comes out pointing along the finger
    if D0[:3,2]@np.array([0,-1,0])<0: D0=frame(u,-PALM,c)
    best=None
    for fa in ("x","y"):                     # knuckle fork 5: side not known from a tongue, test against the lug
        ms,h1=phalanx(P[5],P[4],fa,0); t=[q.copy() for q in ms]; [q.apply_transform(D0) for q in t]
        v=sum(Int(q,fixed).volume for q in t)
        if best is None or v<best[0]: best=(v,fa,ms,h1)
    v,fa,p1,h1=best
    p2,h2=phalanx(P[3],P[2],"x",0); p3,_=phalanx(P[1],P[0],"x",0)
    D1=D0@Tm(h1); D2=D1@Tm(h2); out=[]
    for ms,D in ((p1,D0),(p2,D1),(p3,D2)):
        for q in ms: q=q.copy(); q.apply_transform(D); out.append(q)
    return out,dict(lug=np.round(c,2).tolist(),axis=np.round(u,3).tolist(),knuckle_flip=fa,knuckle_overlap=round(v,2),D0=D0,L1=float(h1[2]))
def thumb(fixed,th=0.0):
    B=list(L("thumb5").split(only_watertight=False)); P={i:piece(b) for i,b in enumerate(B) if i!=3}
    a=np.radians(85.0); n=np.array([np.cos(a),np.sin(a),0.0]); ctr=np.array([-32.1,2.8,9.5])+n*8.75
    M=Tm(ctr)@Rz(85.0)@Rx(th)@Rz(180.0)@Tm(-np.array([-15.8,33.8,9.5]))            # thumb base on the 8 mm bolt
    # The tongue piece is glued bed-face onto the base's 22.9 x 18.4 side wall (C-D); both have a
    # matching window (wall 9.3 x 11.2, tongue 8.9 x 10.2). The windows are centred on each other.
    C=np.array([-18.8,8.3]); Dd=np.array([-2.1,22.8]); u=(Dd-C)/np.linalg.norm(Dd-C); nrm=np.array([u[1],-u[0]])
    e1=np.array([0.238,-0.971,0.0]); e2=np.array([0.971,0.237,0.0])                 # tongue base: long edge, short edge
    Rm=np.eye(4); Rm[:3,:3]=np.column_stack([[u[0],u[1],0],[0,0,1.0],[nrm[0],nrm[1],0]])@np.column_stack([e1,e2,[0,0,1.0]]).T
    wall=np.array([*(C+u*8.75),8.65]); M2=M@Tm(wall)@Rm@Tm([-17.65,-26.0,0.0])
    base=B[3].copy(); base.apply_transform(M); t2=B[2].copy(); t2.apply_transform(M2)
    from digit_meas import measure
    m2=measure(B[2]); ax=np.radians(m2["axis"]); h=M2@np.array([m2["hinge_xy"][0],m2["hinge_xy"][1],m2["z"],1.0])
    xa=M2[:3,:3]@np.array([np.cos(ax),np.sin(ax),0]); zd=M2[:3,:3]@np.array([0,0,1.0])
    p1,h1=phalanx(P[0],P[1],"y",0); p2,_=phalanx(P[5],P[4],"x",0); best=None
    cand={}
    for s in (1,-1):                           # which side the joint opens: sweep both
        D0=frame(s*xa,np.cross(zd,s*xa),h[:3]); row=[]
        for phi in (0,20,40,60):
            v=0
            for q in p1: t=q.copy(); t.apply_transform(D0@Rx(phi)); v+=Int(t,t2).volume
            row.append(round(float(v),1))
        cand[s]=(row,D0)
    s=min(cand,key=lambda k:sum(cand[k][0])); tot=cand[s][0]; D0=cand[s][1]; other=cand[-s][0]
    D1=D0@Tm(h1); out=[base,t2]
    for ms,D in ((p1,D0),(p2,D1)):
        for q in ms: q=q.copy(); q.apply_transform(D); out.append(q)
    return out,dict(M=M,D0=D0,L1=float(h1[2]),bolt_angle=th,joint_side=s,joint_sweep_0_20_40_60=tot,other_side_sweep=other,distal_dir=np.round(D0[:3,2],2).tolist(),flex_toward=np.round(-D0[:3,1],2).tolist())
def round_end(c):
    """+1 if the rounded (narrow) end of a cover is at its print +Y end, else -1"""
    V=c.vertices; y0,y1=V[:,1].min(),V[:,1].max()
    w=lambda lo,hi: np.ptp(V[(V[:,1]>=lo)&(V[:,1]<=hi)][:,0])
    return 1 if w(y1-3.0,y1-1.0)<w(y0+1.0,y0+3.0) else -1
def seat_cover(cov,D0,L1,others,zc=None):
    """cover on the back (+Y of D) of the first phalanx, rounded end toward the fingertip, square end at the knuckle"""
    c=cov.copy(); c.apply_translation(-c.bounds.mean(0)); en=0 if round_end(c)>0 else 180
    zc=L1/2 if zc is None else zc; best=None
    for fl in (0,180):
        K=Rx(90)@Rz(en if fl==0 else -en)@Ry(fl)   # cover length (print Y) -> D's Z, thickness -> D's Y
        t=c.copy(); t.apply_transform(K)
        if (t.vertices[t.vertices[:,2]>t.bounds[1,2]-3][:,0].ptp() if hasattr(np.ndarray,"ptp") else np.ptp(t.vertices[t.vertices[:,2]>t.bounds[1,2]-3][:,0]))>np.ptp(t.vertices[t.vertices[:,2]<t.bounds[0,2]+3][:,0]): K=Rx(90)@Rz(en+180)@Ry(fl)
        lo,hi=4.0,30.0
        for _ in range(9):
            mid=(lo+hi)/2; q=c.copy(); q.apply_transform(D0@Tm([0,mid,zc])@K)
            if Int(q,others).volume>1.0: lo=mid
            else: hi=mid
        if best is None or hi<best[0]: best=(hi,K)
    hi,K=best; q=c.copy(); q.apply_transform(D0@Tm([0,hi,zc])@K)
    loc=np.linalg.inv(D0)@np.c_[q.vertices,np.ones(len(q.vertices))].T; z=loc[2]; x=loc[0]
    assert np.ptp(x[z>z.max()-3])<np.ptp(x[z<z.min()+3]),"rounded end is not distal"
    return q,round(hi,2)
def build():
    base=hrc.build_right("/root/work/v2/out/palm_top_clean.stl")[:4]; wl,ws0,ws1,cover=base
    fixed=trimesh.util.concatenate([wl,ws0,ws1]); rep={}; parts=[("WristlargeV4",wl),("Wristsmall_pinky",ws0),("Wristsmall_ring",ws1),("hand_cover",cover)]
    covs=list(L("coverfinger1").split(only_watertight=False))
    for nm,fn,mesh,c0,ang,ci in (("index","Index3",wl,(-35.9,-50.3,10.8),-8,3),("middle","Majeure3",wl,(-8.9,-54.5,10.9),0,1),
                              ("ring","ringfinger3",ws1,(21.7,-45.4,11.1),7,2),("pinky","Auriculaire3",ws0,(45.2,-32.5,9.7),12,4)):
        ms,r=finger(fn,mesh,c0,ang,fixed); body=trimesh.util.concatenate(ms[:2])
        cq,dep=seat_cover(covs[ci],r["D0"],r["L1"],body); r["cover_offset"]=dep; r.pop("D0"); rep[nm]=r
        parts+= [(f"{nm}_{k}",q) for k,q in enumerate(ms)]+[(f"{nm}_cover",cq)]
    tm,r=thumb(fixed); D0t=r.pop("D0"); L1t=r.pop("L1"); Mb=r.pop("M")
    # Thumb cover: lies flat on the back of the hand beside the hand cover (seen in the InMoov build video at 52:05),
    # bed face on the thumb base's bed face, screwed through its dia 2.5 countersunk hole into the dia 2.5 hole in
    # the base. The angle about that screw is taken where it clears the hand cover and overlaps the thumb least.
    HB=np.array([-20.23,12.34]); HC=np.array([8.91,21.3]); cov0=covs[0]; rest=trimesh.util.concatenate(tm+[cover,fixed]); best=None
    thumb_pts=np.vstack([q.vertices for q in tm])
    for ang in range(170,236,5):
        K=Mb@Tm([HB[0],HB[1],0.0])@Rz(ang)@Rx(180)@Tm([-HC[0],-HC[1],-cov0.bounds[0,2]])
        q=cov0.copy(); q.apply_transform(K); v=float(Int(q,rest).volume); hv=float(Int(q,cover).volume)
        if best is None or (hv<1.0 and v<best[0]): best=(v,hv,ang,q)
    v,d,ang,tq=best; r["cover_angle_about_screw_deg"]=ang; r["cover_overlap_mm3"]=round(v,2)
    rep["thumb"]=r; parts+=[(f"thumb_{k}",q) for k,q in enumerate(tm)]+[("thumb_cover",tq)]
    return parts,rep
if __name__=="__main__":
    parts,rep=build(); pickle.dump(parts,open('/root/work/hand_real.pkl','wb'))
    for k,v in rep.items(): print(k,v)
    names=[n for n,_ in parts]; M={n:m for n,m in parts}
    groups={g:trimesh.util.concatenate([m for n,m in parts if n.startswith(g+"_") and not n.endswith("cover")]) for g in ("index","middle","ring","pinky","thumb")}
    fx=trimesh.util.concatenate([M["WristlargeV4"],M["Wristsmall_pinky"],M["Wristsmall_ring"]])
    for g,m in groups.items(): print(g,"vs wrist",round(Int(m,fx).volume,1),"vs hand cover",round(Int(m,M["hand_cover"]).volume,1),"bounds",np.round(m.bounds,0).tolist())
    gs=list(groups); print("digit-digit overlaps",{a+"/"+b:round(Int(groups[a],groups[b]).volume,1) for i,a in enumerate(gs) for b in gs[i+1:]})
    for g in ("index","middle","ring","pinky"):
        ps=[M[f"{g}_{k}"] for k in range(6)]; print(g,"joint overlaps: P1/P2",round(Int(trimesh.util.concatenate(ps[:2]),trimesh.util.concatenate(ps[2:4])).volume,2),"P2/P3",round(Int(trimesh.util.concatenate(ps[2:4]),trimesh.util.concatenate(ps[4:])).volume,2),"cover/hand cover",round(Int(M[g+"_cover"],M["hand_cover"]).volume,1))
    t=[M[f"thumb_{k}"] for k in range(6)]; print("thumb joints: tongue/P1",round(Int(t[1],trimesh.util.concatenate(t[2:4])).volume,2),"P1/P2",round(Int(trimesh.util.concatenate(t[2:4]),trimesh.util.concatenate(t[4:])).volume,2),"base/tongue",round(Int(t[0],t[1]).volume,2))
