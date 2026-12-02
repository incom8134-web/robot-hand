"""Prototype C - 2+2+1 layout: every forearm part against every other."""
import sys,pickle,json,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); from util import Int
E=dict(pickle.load(open('/root/work/v2/asm.pkl','rb')))
sh=trimesh.util.concatenate([E["forearm_shell_left"],E["forearm_shell_right"]]); pl=E["servo_plate"]; cb=[E["clamp_bar"],E["clamp_bar_left"]]
sv=[E[f"STS3215_{k}"] for k in range(5)]; dr=[E[f"drum_{k}"] for k in range(5)]; V=lambda a,b: round(float(Int(a,b).volume),2)
rep=dict(plate_vs_shells=V(pl,sh),clamp_bars_vs_shells=sum(V(c,sh) for c in cb),clamp_bars_vs_plate=sum(V(c,pl) for c in cb),
  servos_vs_plate=[V(s,pl) for s in sv],servos_vs_clamp_bars=[sum(V(s,c) for c in cb) for s in sv],servos_vs_shells=[V(s,sh) for s in sv],
  drums_vs_plate=[V(d,pl) for d in dr],drums_vs_shells=[V(d,sh) for d in dr],drums_vs_servos=[sum(V(d,s) for s in sv) for d in dr],
  drum_vs_drum=max(V(a,b) for i,a in enumerate(dr) for b in dr[i+1:]),plate_vs_cuff=V(pl,E["wrist_cuff"]),drums_vs_cuff=sum(V(d,E["wrist_cuff"]) for d in dr),
  plate_vs_base_lid=V(pl,E["base_lid"]),plate_watertight=bool(pl.is_watertight))
json.dump(rep,open('/root/work/v2/out/layout_report.json','w'),indent=1); print(json.dumps(rep))
