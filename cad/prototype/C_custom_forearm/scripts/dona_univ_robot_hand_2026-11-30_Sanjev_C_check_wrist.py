"""Prototype C - wrist joint checks: rocking lock, bolt fit, plug retention."""
import sys,pickle,json,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); from util import Int
import params as P
R=trimesh.transformations.rotation_matrix
E=dict(pickle.load(open('/root/work/v2/asm.pkl','rb'))); wb=E["wrist_block"]; wl=E["hand_WristlargeV4"]
rep=json.load(open('/root/work/v2/out/wrist_report.json')); B=P.BASE4; ARM=B["H"]+B["LID"]+B["PAD"]-1.8+P.FLANGE_T
c=np.array([4.5,rep["bolt"]["y"]-P.Y_RIB/2,rep["bolt"]["z"]+ARM]); out=dict(rock=[],pull=[])
for d in (-6,-4,-2,-1,1,2,4,6):
    q=wl.copy(); q.apply_transform(R(np.radians(d),[1,0,0],c)); out["rock"].append(dict(deg=d,overlap_mm3=round(float(Int(q,wb).volume),1)))
bolt=trimesh.creation.cylinder(radius=4.0,height=60,sections=48); bolt.apply_transform(R(np.pi/2,[0,1,0])); bolt.apply_translation(c)
out["m8_bolt_vs_block_mm3"]=round(float(Int(bolt,wb).volume),2); out["m8_bolt_vs_prongs_mm3"]=round(float(Int(bolt,wl).volume),2)
for dz in (1,3,6):
    q=wb.copy(); q.apply_translation([0,0,dz]); out["pull"].append(dict(up_mm=dz,overlap_with_shells_mm3=round(float(Int(q,E["forearm_shell_left"]).volume+Int(q,E["forearm_shell_right"]).volume))))
q=wl.copy(); q.apply_translation([0,0,-1.0]); out["hand_pushed_down_1mm_mm3"]=round(float(Int(q,wb).volume),1)
rep["checks"]=out; json.dump(rep,open('/root/work/v2/out/wrist_report.json','w'),indent=1); print(json.dumps(out,indent=0))
