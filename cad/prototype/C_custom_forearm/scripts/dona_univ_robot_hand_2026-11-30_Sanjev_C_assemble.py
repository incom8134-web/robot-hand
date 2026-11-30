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
B=P.BASE; PAD=B["H"]+B["LID"]+3.0; ARM=PAD-1.8-(-P.FLANGE_T)
ent=[("base_pan",L("base_pan"))]
lid=L("base_lid"); lid.apply_transform(T(0,0,B["H"])); ent.append(("base_lid",lid))
tray=L("pcb_tray"); tray.apply_transform(T(0,0,B["FLOOR"]+P.PSU["Z"]+3)); ent.append(("pcb_tray",tray))
psu=BOX(extents=[P.PSU["X"],P.PSU["Y"],P.PSU["Z"]]); psu.apply_transform(T(0,0,B["FLOOR"]+P.PSU["Z"]/2)); ent.append(("PSU_LRS350",psu))
ctl=BOX(extents=[P.CTRL["X"],P.CTRL["Y"],P.CTRL["Z"]]); ctl.apply_transform(T(-50,0,B["FLOOR"]+P.PSU["Z"]+6+P.CTRL["Z"]/2)); ent.append(("controller",ctl))
place=lambda m:(m.copy().apply_transform(T(0,-P.Y_RIB/2,ARM)) or m)
def pl(m):
    q=m.copy(); q.apply_transform(T(0,-P.Y_RIB/2,ARM)); return q
for nm in ("servo_plate","clamp_bar","forearm_shell_left","forearm_shell_right"):
    ent.append((nm,pl(L(nm))))
ribs=[(i*P.PITCH,i*P.PITCH+P.RIB) for i in range(P.NS+1)]
pockets=[(ribs[i][1],ribs[i+1][0]) for i in range(P.NS)]
dr=L("tendon_drum")
for i,(a,b) in enumerate(pockets):
    s=BOX(extents=[P.SERVO["L"],P.SERVO["H"],P.SERVO["W"]]); s.apply_translation([0,P.Y_SERVO+P.SERVO["H"]/2,(a+b)/2])
    ent.append((f"STS3215_{i}",pl(s)))
    d=dr.copy(); d.apply_transform(R(-np.pi/2,[1,0,0])); d.apply_translation([12.6,P.Y_TOP,(a+b)/2])
    ent.append((f"drum_{i}",pl(d)))
# ---- hand: B's placement, mirrored, clean palm ----
hand_parts=hrc.build_right(palm_path=f"{OUT}/palm_top_clean.stl")
STAND=np.eye(4); STAND[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]]      # hand frame -> arm frame
grp=trimesh.util.concatenate([p.copy() for p in hand_parts]); grp.apply_transform(STAND)
dz=(ARM+196.0)-grp.bounds[0,2]
dy=-P.Y_RIB/2
for i,p in enumerate(hand_parts):
    q=p.copy(); q.apply_transform(STAND); q.apply_transform(T(0,dy,dz)); ent.append((f"hand_{i:02d}",q))
sc=trimesh.Scene()
for n,m in ent: sc.add_geometry(m,node_name=n,geom_name=n)
sc.export(f"{OUT}/asm_P3_full_arm.glb")
asm=trimesh.util.concatenate([m for _,m in ent]); asm.export(f"{OUT}/asm_P3_full_arm.stl")
hr=trimesh.util.concatenate([p for p in hand_parts]); hr.export(f"{OUT}/ref_classic_hand_placed_C.stl")
pickle.dump(ent,open("/root/work/v2/asm.pkl","wb"))
print("parts",len(ent),"overall",np.round(asm.extents,1),"height",round(asm.bounds[1][2],1),"mm")
