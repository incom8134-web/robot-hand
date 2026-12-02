import pickle
"""Prototype C full-arm viewing assembly. Hand placement is Prototype B's
build_fingers_ref logic mirrored for the right hand, cross-checked against
B/reference/ref_classic_hand_placed.stl."""
import sys,os,pickle,importlib.util,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import fix
from trimesh.creation import box as BOX
from trimesh.transformations import rotation_matrix as R
spec=importlib.util.spec_from_file_location("hrc","/root/work/hand_ref_C.py")
hrc=importlib.util.module_from_spec(spec); spec.loader.exec_module(hrc)
OUT="/root/work/v2/out"
L=lambda n: fix(trimesh.load(f"{OUT}/{n}.stl",force="mesh"))
def T(x=0,y=0,z=0):
    m=np.eye(4); m[:3,3]=[x,y,z]; return m
B=P.BASE4; PAD=B["H"]+B["LID"]+B["PAD"]; ARM=PAD-1.8-(-P.FLANGE_T)
ent=[("base_pan",L("base_pan"))]
lid=L("base_lid"); lid.apply_transform(T(0,0,B["H"])); ent.append(("base_lid",lid))
pcb=BOX(extents=[100.0,60.0,21.6]); pcb.apply_transform(T(0,0,B["FLOOR"]+P.STANDOFF4+21.6/2)); ent.append(("controller_100x60",pcb))
place=lambda m:(m.copy().apply_transform(T(0,-P.Y_RIB/2,ARM)) or m)
def pl(m):
    q=m.copy(); q.apply_transform(T(0,-P.Y_RIB/2,ARM)); return q
for nm in ("servo_plate","clamp_bar","forearm_shell_left","forearm_shell_right"):
    ent.append((nm,pl(L(nm))))
import layout221 as LY
G=P.L221; dr=L("tendon_drum"); cbm=L("clamp_bar"); cbl=L("clamp_bar_left"); ent.append(("clamp_bar_left",pl(cbl)))
for k in range(5):
    x0,x1,a_,b_=LY.pocket(k); sx,sz=LY.shaft(k)
    s=BOX(extents=[P.SERVO["W"],P.SERVO["H"],P.SERVO["L"]]); s.apply_translation([(x0+x1)/2,G["Y_SERVO"]+P.SERVO["H"]/2,(a_+b_)/2]); ent.append((f"STS3215_{k}",pl(s)))
    d=dr.copy(); d.apply_transform(R(-np.pi/2,[1,0,0])); d.apply_translation([sx,G["Y_TOP"],sz]); ent.append((f"drum_{k}",pl(d)))
# ---- hand: every joint on its measured hinge (hand_real.py) ----
spec2=importlib.util.spec_from_file_location("hreal","/root/work/hand_real.py"); hreal=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(hreal)
named,hand_report=hreal.build(); hand_parts=[m for _,m in named]
WP=pickle.load(open('/root/work/v2/wrist_place.pkl','rb'))                # hand seated on the wrist block
for n,p in named:
    q=p.copy(); q.apply_transform(WP["HAND"]); q.apply_transform(T(0,-P.Y_RIB/2,ARM)); ent.append(("hand_"+n,q))
ent.append(("wrist_cuff",place(trimesh.load(f"{OUT}/wrist_cuff.stl"))))
import tendons
for n,v in pickle.load(open('/root/work/v2/tendon_paths.pkl','rb'))['paths'].items(): ent.append((n,place(tendons.tubes(v['pts'],0.5))))
spec3=importlib.util.spec_from_file_location("pb","/root/work/v2/place_bolts.py"); pb=importlib.util.module_from_spec(spec3); spec3.loader.exec_module(pb)
for n,m in pb.build(): ent.append((n,place(m)))
sc=trimesh.Scene()
for n,m in ent: sc.add_geometry(m,node_name=n,geom_name=n)
sc.export(f"{OUT}/asm_P3_full_arm.glb")
asm=trimesh.util.concatenate([m for _,m in ent]); asm.export(f"{OUT}/asm_P3_full_arm.stl")
hr=trimesh.util.concatenate([p for p in hand_parts]); hr.export(f"{OUT}/ref_classic_hand_placed_C.stl")
pickle.dump(ent,open("/root/work/v2/asm.pkl","wb"))
print("parts",len(ent),"overall",np.round(asm.extents,1),"height",round(asm.bounds[1][2],1),"mm")
