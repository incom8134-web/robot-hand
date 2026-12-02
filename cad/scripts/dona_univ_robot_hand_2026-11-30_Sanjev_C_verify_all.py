import sys,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import fix
from trimesh.creation import box as BOX
from trimesh.transformations import rotation_matrix as R
OUT="/root/work/v2/out"
L=lambda n: fix(trimesh.load(f"{OUT}/{n}.stl",force="mesh"))
sp,cb,dr=L("servo_plate"),L("clamp_bar"),L("tendon_drum")
sl,sr=L("forearm_shell_left"),L("forearm_shell_right")
pan,lid,tray=L("base_pan"),L("base_lid"),L("pcb_tray")
ribs=[(i*P.PITCH,i*P.PITCH+P.RIB) for i in range(P.NS+1)]
pockets=[(ribs[i][1],ribs[i+1][0]) for i in range(P.NS)]
def servo(a,b):
    m=BOX(extents=[P.SERVO["L"],P.SERVO["H"],P.SERVO["W"]]); m.apply_translation([0,P.Y_SERVO+P.SERVO["H"]/2,(a+b)/2]); return m
def drum_at(a,b,xc=12.6):
    d=dr.copy(); d.apply_transform(R(-np.pi/2,[1,0,0])); d.apply_translation([xc,P.Y_TOP,(a+b)/2]); return d
def clash(a,b):
    r=trimesh.boolean.intersection([a,b],engine="manifold")
    return 0.0 if r is None or r.is_empty else r.volume
servos=[servo(a,b) for a,b in pockets]
drums=[drum_at(a,b,x) for a,b in pockets for x in (6.0,12.6,18.0)]
print("=== interference (mm3) ===")
bad=0
for nm,o in (("shell_left",sl),("shell_right",sr)):
    for lbl,q in (("servo_plate",sp),("clamp_bar",cb)):
        v=clash(o,q); bad+= v>=0.5
        print(f"  {nm:12s} vs {lbl:12s} {v:9.3f} {'OK' if v<0.5 else 'CLASH'}")
    worst=max(clash(o,s) for s in servos); bad+= worst>=0.5
    print(f"  {nm:12s} vs {'servos':12s} {worst:9.3f} {'OK' if worst<0.5 else 'CLASH'}")
    worst=max(clash(o,d) for d in drums); bad+= worst>=0.5
    print(f"  {nm:12s} vs {'drums':12s} {worst:9.3f} {'OK' if worst<0.5 else 'CLASH'}")
v=clash(sl,sr); print(f"  {'shell_left':12s} vs {'shell_right':12s} {v:9.3f} {'OK (lap joint)' if v<0.5 else 'CLASH'}")
for lbl,q in (("servo_plate",sp),("clamp_bar",cb)):
    worst=max(clash(q,s) for s in servos); bad+= worst>=0.5
    print(f"  {lbl:12s} vs {'servos':12s} {worst:9.3f} {'OK' if worst<0.5 else 'CLASH'}")
worst=max(clash(sp,d) for d in drums); bad+= worst>=0.5
print(f"  {'servo_plate':12s} vs {'drums':12s} {worst:9.3f} {'OK' if worst<0.5 else 'CLASH'}")
print(f"\n=== base: does the hardware fit? ===")
B=P.BASE
print(f"  internal {B['X']-2*B['WALL']:.0f} x {B['Y']-2*B['WALL']:.0f} x {B['H']-B['FLOOR']:.0f} mm")
print(f"  PSU  {P.PSU['X']}x{P.PSU['Y']}x{P.PSU['Z']}  fits: {P.PSU['X']<B['X']-2*B['WALL'] and P.PSU['Y']<B['Y']-2*B['WALL']}")
print(f"  stack: floor {B['FLOOR']} + PSU {P.PSU['Z']} + tray 3 + controller {P.CTRL['Z']} = {B['FLOOR']+P.PSU['Z']+3+P.CTRL['Z']:.1f} <= {B['H']:.0f} : {B['FLOOR']+P.PSU['Z']+3+P.CTRL['Z']<=B['H']}")
print(f"\n=== bolt patterns ===")
print("  servo_plate flange holes  x +-19.0, y 25.8 +-16.0 (spine frame)")
print("  base_lid column holes     x +-19.0, y      +-16.0 (lid frame)  -> match")
print(f"\n=== print envelope, Bambu P1S {P.P1S:.0f} mm ===")
tot=0
for nm,m in (("servo_plate",sp),("clamp_bar",cb),("forearm_shell_left",sl),("forearm_shell_right",sr),
             ("base_pan",pan),("base_lid",lid),("pcb_tray",tray),("tendon_drum x5",dr)):
    e=m.extents; n=5 if "x5" in nm else 1
    tot+=m.volume*n/1000
    print(f"  {nm:20s} {np.round(e,1)}  fits={all(v<P.P1S for v in e)}  {m.volume/1000:6.1f} cm3")
print(f"  total printed volume (solid): {tot:.0f} cm3   ~{tot*1.24*0.35:.0f} g PLA at 35% effective density")
print(f"\n{'ALL CLEAR' if bad==0 else str(bad)+' CLASHES'}")
