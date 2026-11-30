"""Prototype C hand placement, cross-referenced against Prototype B's ref_classic_hand_placed."""
import os,sys,numpy as np,trimesh
SRC="/mnt/user-data/uploads/Left Hand robot InMoov - 18939/files"
PALM="/root/work/v2/out/palm_top_jinie.stl"
BREF="/mnt/user-data/uploads/Robot-hands/cad/prototype/B_servos_in_forearm/reference/ref_classic_hand_placed.stl"
def load(n): return trimesh.load(os.path.join(SRC,n+".stl"),force="mesh")
def T(x=0.,y=0.,z=0.):
    m=np.eye(4); m[:3,3]=[x,y,z]; return m
def Rz(d): return trimesh.transformations.rotation_matrix(np.radians(d),[0,0,1])
def Ry(d): return trimesh.transformations.rotation_matrix(np.radians(d),[0,1,0])
A2H=np.eye(4); A2H[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def digit(fn,bx,by,bz,ang,mesh=None):
    bodies=list((mesh if mesh is not None else load(fn)).split(only_watertight=False))
    assert len(bodies)==6, f"{fn}: {len(bodies)}"
    out=[];start=0.0
    for pair in ((4,5),(2,3),(0,1)):
        hs=[]
        for side,bi in enumerate(pair):
            b=bodies[bi].copy(); bb=b.bounds
            cx=(bb[0,0]+bb[1,0])/2.0; cy=(bb[0,1]+bb[1,1])/2.0
            hs.append(bb[1,2]-bb[0,2])
            b.apply_translation([-cx,-cy,-bb[0,2]])
            b.apply_transform(A2H)
            if side: b.apply_transform(Ry(180.0))
            b.apply_translation([0.0,-start,bz+(-0.7 if side else 0.7)])
            b.apply_transform(Rz(ang)); b.apply_translation([bx,by,0.0])
            out.append(b)
        start+=max(hs)+1.2
    return out
def placed_cover(body,bx,by,bz,ang):
    r=body.copy(); bb=r.bounds; c=(bb[0]+bb[1])/2.0
    r.apply_translation([-c[0],-c[1],-bb[0,2]])
    if (bb[1,0]-bb[0,0])>(bb[1,1]-bb[0,1]): r.apply_transform(Rz(90.0))
    r.apply_transform(Rz(ang)); r.apply_translation([bx,by,bz]); return r
def build_right(palm_path=PALM):
    parts=[load("WristlargeV4"),
           load("WristsmallV4").apply_transform(T(0,0,-17.8)) or load("WristsmallV4"),
           ]
    parts=[load("WristlargeV4")]
    w=load("WristsmallV4"); w.apply_transform(T(0,0,-17.8)); parts.append(w)
    p=trimesh.load(palm_path,force="mesh"); p.apply_transform(T(0,0,18.6)); parts.append(p)
    # mirror of B's left-hand layout
    parts+=digit("Auriculaire3",  29.0,-56.0,10.0,  3.0)
    parts+=digit("ringfinger3",   10.0,-58.0,10.0,  1.0)
    parts+=digit("Majeure3",     -10.0,-59.0,10.0, -1.0)
    parts+=digit("Index3",       -30.0,-56.0,10.0, -3.0)
    parts+=digit("thumb5",       -42.0,-10.0, 9.0,-55.0)
    covers=list(load("coverfinger1").split(only_watertight=False)); assert len(covers)==5
    for i,x,y,z,a in ((1,-30.0,-77.0,18.0,-3.0),(2,-10.0,-79.0,18.0,-1.0),
                      (3, 10.0,-77.0,18.0,  1.0),(4, 29.0,-74.0,18.0,  3.0),
                      (0,-59.0,-28.0,17.0,-55.0)):
        parts.append(placed_cover(covers[i],x,y,z,a))
    return parts
if __name__=="__main__":
    parts=build_right()
    hand=trimesh.util.concatenate(parts); hand.remove_unreferenced_vertices()
    ref=trimesh.load(BREF,force="mesh")
    mir=ref.copy(); M=np.eye(4); M[0,0]=-1; mir.apply_transform(M); mir.invert()
    print("C right hand bounds ", np.round(hand.bounds,1).tolist())
    print("B left mirrored     ", np.round(mir.bounds,1).tolist())
    d=np.abs(hand.bounds-mir.bounds)
    print("bounds delta        ", np.round(d,2).tolist(), " max", round(d.max(),2),"mm")
    hand.export("/root/work/v2/out/ref_classic_hand_placed_C.stl")
