import sys,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import fix
OUT="/root/work/v2/out"
L=lambda n: fix(trimesh.load(f"{OUT}/{n}.stl",force="mesh"))
def sub(a,b):
    r=trimesh.boolean.difference([fix(a),fix(b)],engine="manifold")
    r=max(r.split(only_watertight=False),key=lambda x:x.volume)
    return fix(r)
def trim_by(part,shells,d=0.35,dirs=((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):
    out=part
    for sh in shells:
        for v in dirs:
            q=sh.copy(); q.apply_translation(np.array(v,float)*d)
            out=sub(out,q)
    return out
sl,sr=L("forearm_shell_left"),L("forearm_shell_right")
for nm in ("servo_plate","clamp_bar"):
    m=L(nm); out=trim_by(m,[sl,sr])
    print(f"{nm:14s} {m.volume/1000:6.1f} -> {out.volume/1000:6.1f} cm3  watertight={out.is_watertight}")
    out.export(f"{OUT}/{nm}.stl")
left2=trim_by(sl,[sr],d=0.20,dirs=((0,0,0),(1,0,0),(-1,0,0)))
print(f"shell_left     {sl.volume/1000:6.1f} -> {left2.volume/1000:6.1f} cm3  watertight={left2.is_watertight}")
left2.export(f"{OUT}/forearm_shell_left.stl")
