"""Prototype C - every tendon line against every part it must not touch."""
import sys,pickle,json,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P,tendons
from util import Int
E=dict(pickle.load(open('/root/work/v2/asm.pkl','rb'))); TN=P.TENDON; r=TN["LINE_D"]/2
names=[n for n in E if n.startswith("tendon_")]; rep={}
def segdist(p1,q1,p2,q2):
    best=1e9
    for t in np.linspace(0,1,60):
        a=p1+(q1-p1)*t; d=q2-p2; u=np.clip(((a-p2)@d)/(d@d),0,1); best=min(best,float(np.linalg.norm(a-(p2+d*u))))
    return best
fixed={"servo_plate":E["servo_plate"],"clamp_bars":trimesh.util.concatenate([E["clamp_bar"],E["clamp_bar_left"]]),"wrist_cuff":E["wrist_cuff"],
       "shells":trimesh.util.concatenate([E["forearm_shell_left"],E["forearm_shell_right"]]),
       "servos":trimesh.util.concatenate([E[f"STS3215_{i}"] for i in range(P.NS)])}
TPd=pickle.load(open('/root/work/v2/tendon_paths.pkl','rb')); TPp={n:v['pts'] for n,v in TPd['paths'].items()}; SV={n:v['servo'] for n,v in TPd['paths'].items()}; B=P.BASE4; off=np.array([0,-P.Y_RIB/2,B["H"]+B["LID"]+B["PAD"]-1.8+P.FLANGE_T])
worst=0.0
for n in names:
    k=SV[n]; t=tendons.tubes([q+off for q in TPp[n]],r); row={}
    for fn,m in fixed.items(): row[fn]=round(float(Int(t,m).volume),3)
    row["other_drums"]=round(sum(float(Int(t,E[f"drum_{j}"]).volume) for j in range(P.NS) if j!=k),3)
    t2=tendons.tubes([q+off for q in TPp[n][1:]],r); row["own_drum_after_leaving"]=round(float(Int(t2,E[f"drum_{k}"]).volume),3)
    row["nearest_other_line_mm"]=round(min(segdist(a,b,c_,d) for m in names if m!=n for a,b in zip(TPp[n][:-1],TPp[n][1:]) for c_,d in zip(TPp[m][:-1],TPp[m][1:]))-2*r,2)
    p=TPp[n]; a=p[1]-p[0]; row["bend_leaving_drum_deg"]=round(float(np.degrees(np.arccos(a[2]/np.linalg.norm(a)))),0) if len(p)==6 else 0.0
    b1=p[-2]-p[-3]; row["bend_at_deck_deg"]=round(float(np.degrees(np.arccos(b1[2]/np.linalg.norm(b1)))),0)
    rep[n]=row; worst=max(worst,max(v for kk,v in row.items() if not kk.startswith(("bend","nearest"))))
json.dump(dict(worst_overlap_mm3=worst,assignment=TPd["info"],lines=rep),open('/root/work/v2/out/tendon_report.json','w'),indent=1)
print("worst overlap",worst); 
for n,row in rep.items(): print(n,row)
