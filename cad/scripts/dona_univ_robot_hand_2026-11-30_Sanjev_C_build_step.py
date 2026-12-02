"""Prototype C - STEP assembly for Fusion 360 / SolidWorks (view only; print from the STLs).
Every part is a named, coloured solid in its assembled position. Solids are faceted
(simplified meshes sewn into shells), so curved surfaces show as flat facets."""
import sys,pickle,time,numpy as np,trimesh,fast_simplification
import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_MakeSolid
from OCP.gp import gp_Pnt
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_SHELL
from OCP.TopExp import TopExp_Explorer
ent=pickle.load(open('/root/work/v2/asm.pkl','rb')); OUT=sys.argv[1] if len(sys.argv)>1 else '/root/work/v2/out/asm_P3_full_arm.step'
def target(n,m):
    f=len(m.faces)
    if n.startswith(("STS3215","controller","drum","bolt")): return min(f,260)
    if n.startswith("hand_") and not n.startswith(("hand_Wrist","hand_hand_cover")): return min(f,300)
    if n.startswith("base") or "clamp" in n: return min(f,900)
    return min(f,1500)
def colour(n):
    if n.startswith("STS3215"): return (0.12,0.12,0.14)
    if n.startswith("drum") or n.startswith("bolt"): return (0.93,0.5,0.12)
    if n.startswith("controller"): return (0.1,0.5,0.3)
    if "plate" in n or "clamp" in n: return (0.16,0.48,0.86)
    if n.startswith("base"): return (0.55,0.56,0.6)
    if n=="wrist_cuff" or "shell" in n: return (0.75,0.76,0.79)
    if n.endswith("_cover"): return (0.25,0.27,0.3)
    return (0.93,0.93,0.94)
def solid(m):
    sew=BRepBuilderAPI_Sewing(1e-3)
    for tri in m.vertices[m.faces]:
        a,b,c=[gp_Pnt(*map(float,p)) for p in tri]
        try:
            w=BRepBuilderAPI_MakePolygon(a,b,c,True).Wire(); sew.Add(BRepBuilderAPI_MakeFace(w,True).Face())
        except Exception: pass
    sew.Perform(); sh=sew.SewedShape(); ex=TopExp_Explorer(sh,TopAbs_SHELL)
    if ex.More():
        try:
            mk=BRepBuilderAPI_MakeSolid()
            while ex.More(): mk.Add(TopoDS.Shell_s(ex.Current())); ex.Next()
            return cq.Shape.cast(mk.Solid()),True
        except Exception: pass
    return cq.Shape.cast(sh),False
asm=cq.Assembly(name="HAEBOT_PrototypeC"); t0=time.time(); nf=0; bad=[]
for n,m in ent:
    k=target(n,m); q=m
    if len(m.faces)>k:
        v,f=fast_simplification.simplify(m.vertices,m.faces,target_count=k); q=trimesh.Trimesh(v,f,process=True)
    q.update_faces(q.nondegenerate_faces()); q.remove_unreferenced_vertices(); nf+=len(q.faces)
    s,ok=solid(q)
    if not ok: bad.append(n)
    asm.add(s,name=n,color=cq.Color(*colour(n)))
print("parts",len(ent),"facets",nf,"not closed solids:",bad,"build %.0fs"%(time.time()-t0)); asm.save(OUT); print("saved")
