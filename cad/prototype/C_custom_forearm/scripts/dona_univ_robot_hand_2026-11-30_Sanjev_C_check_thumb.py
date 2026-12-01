"""Prototype C - does the thumb base swing freely on its real hinge?
Hinge found by measurement: WristlargeV4 has a dia 8.2 bore at X -32, Z 9.5, running 85 deg
from +X (nearly along the hand), two lugs with a 33 mm gap. The thumb base (thumb5 body 3)
has a matching dia 8.3 x 28 mm bore. The base is put on that axis and swept."""
import sys,json,numpy as np,trimesh,importlib.util
sys.path.insert(0,'/root/work/v2'); from util import Int
R=trimesh.transformations.rotation_matrix; Tm=trimesh.transformations.translation_matrix
spec=importlib.util.spec_from_file_location("hrc","/root/work/hand_ref_C.py"); hrc=importlib.util.module_from_spec(spec); spec.loader.exec_module(hrc)
parts=hrc.build_right("/root/work/v2/out/palm_top_clean.stl"); wl,cover=parts[0],parts[3]
a=np.radians(85.0); n=np.array([np.cos(a),np.sin(a),0.0])
ctr=np.array([-32.1,2.8,9.5])+n*8.0                    # middle of the 33 mm fork gap
tb=list(hrc.load("thumb5").split(only_watertight=False))[3]; bc=np.array([-15.8,33.8,9.5])
rows=[]
for th in range(135,286,15):
    q=tb.copy(); q.apply_transform(Tm(ctr)@R(a,[0,0,1])@R(np.radians(th),[1,0,0])@Tm(-bc))
    rows.append(dict(angle_from_straight_out=th-180,vs_wrist_mm3=round(float(Int(q,wl).volume),1),vs_hand_cover_mm3=round(float(Int(q,cover).volume),1)))
    print(rows[-1])
json.dump(dict(hinge=dict(bore_dia=8.2,axis_deg_from_x=85,at=[-32.1,2.8,9.5],fork_gap_mm=33.0,thumb_base_bore=[8.3,28.0]),sweep=rows,
  positive_angle="toward the palm",not_checked=["the two outer thumb joints","tendon path from the forearm to the thumb","the thumb in the assembly STL is still drawn at Prototype B's schematic position, not on this hinge"]),
  open('/root/work/v2/out/thumb_report.json','w'),indent=1)
