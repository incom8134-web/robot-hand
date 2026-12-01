import sys,os,pickle,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import U,Dif,blk,cylZ,ext,report,fix
from shapely.geometry import box as SBOX
from shapely import affinity
from loftlib import loft
OUT="/root/work/v2/out"; B=P.BASE2
rr=lambda w,h,r=B["CORNER"]: SBOX(-w/2,-h/2,w/2,h/2).buffer(-r,join_style=1,resolution=24).buffer(r,join_style=1,resolution=24)
def bullnose(w,h,H,r=B["EDGE"],n=5):
    secs=[]
    for i in range(n+1):
        t=i/n; secs.append((r*(1-np.cos(t*np.pi/2)), rr(w-2*r*(1-np.sin(t*np.pi/2)),h-2*r*(1-np.sin(t*np.pi/2)))))
    secs.append((H-r, rr(w,h)))
    for i in range(n+1):
        t=i/n; secs.append((H-r+r*np.sin(t*np.pi/2), rr(w-2*r*(1-np.cos(t*np.pi/2)),h-2*r*(1-np.cos(t*np.pi/2)))))
    seen=set(); out=[]
    for z,p in secs:
        z=round(z,4)
        if z in seen: continue
        seen.add(z); out.append((z,p))
    return loft(sorted(out,key=lambda s:s[0]),N=200)
MNT=[(-70.0,-42.0),(70.0,-42.0),(-70.0,42.0),(70.0,42.0)]          # lid screws
COL=[(-19.0,-16.0),(19.0,-16.0),(-19.0,16.0),(19.0,16.0)]          # arm flange, unchanged
PCB=dict(X=100.0,Y=60.0,H=21.6,HOLES=[(-44.0,-24.0),(44.0,-24.0),(-44.0,24.0),(44.0,24.0)])
PANEL=dict(W=62.0,H=26.0,Z=12.0)                                   # removable rear service panel
# ---------------- pan ----------------
pan=fix(bullnose(B["X"],B["Y"],B["H"]))
pan=Dif(pan,[ext(rr(B["X"]-2*B["WALL"],B["Y"]-2*B["WALL"],B["CORNER"]-B["WALL"]),B["H"],B["FLOOR"])])
pan=U([pan]+[cylZ(5.0,0,B["FLOOR"]+8,x,y) for x,y in MNT]
          +[cylZ(3.6,B["FLOOR"],B["FLOOR"]+P.STANDOFF,x,y) for x,y in PCB["HOLES"]])
cuts=[cylZ(1.7,B["FLOOR"]-6,B["FLOOR"]+10,x,y) for x,y in MNT]
cuts+=[cylZ(1.25,B["FLOOR"]-1,B["FLOOR"]+P.STANDOFF+1,x,y) for x,y in PCB["HOLES"]]
# ballast recess in the underside, for a steel plate
cuts.append(ext(rr(P.BALLAST["X"],P.BALLAST["Y"],8.0),P.BALLAST["Z"],-0.01))
# removable rear service panel: opening + 2 x M3 pilot posts beside it
cuts.append(blk(-PANEL["W"]/2,PANEL["W"]/2,B["Y"]/2-6,B["Y"]/2+6,PANEL["Z"],PANEL["Z"]+PANEL["H"]))
pan=U([pan]+[blk(s*(PANEL["W"]/2+1),s*(PANEL["W"]/2+7),B["Y"]/2-B["WALL"]-4,B["Y"]/2-B["WALL"],PANEL["Z"],PANEL["Z"]+PANEL["H"]) for s in (-1,1)])
cuts+=[cylZ(1.25,PANEL["Z"]+PANEL["H"]/2-20,PANEL["Z"]+PANEL["H"]/2+20,s*(PANEL["W"]/2+4),B["Y"]/2-B["WALL"]-2) for s in (-1,1)]
for i,c in enumerate(list(cuts)):
    pass
# make the two panel screw holes horizontal instead
cuts=cuts[:-2]
for s in (-1,1):
    c=trimesh.creation.cylinder(radius=1.25,height=14,sections=24)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([s*(PANEL["W"]/2+4),B["Y"]/2-B["WALL"]-2,PANEL["Z"]+PANEL["H"]/2]); cuts.append(c)
# side ventilation
for s in (-1,1):
    for row,z in enumerate((18.0,26.0,34.0)):
        for i in range(9):
            x=-48+i*12.0+(6.0 if row%2 else 0.0)
            if abs(x)>54: continue
            c=trimesh.creation.cylinder(radius=P.VENT2_D/2,height=20,sections=20)
            c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
            c.apply_translation([s*B["X"]/2,x*0+ (-36+i*9.0+(4.5 if row%2 else 0.0)),z]); cuts.append(c)
pan=fix(Dif(pan,cuts)); report("base_pan (v2)",pan); pan.export(f"{OUT}/base_pan.stl")
# ---------------- rear service panel ----------------
sp=blk(-PANEL["W"]/2+0.3,PANEL["W"]/2-0.3,0,B["WALL"],0.3,PANEL["H"]-0.3)
tabs=[blk(s*(PANEL["W"]/2-0.3),s*(PANEL["W"]/2+7),0,B["WALL"],PANEL["H"]/2-5,PANEL["H"]/2+5) for s in (-1,1)]
sp=U([sp]+tabs)
scuts=[]
for s in (-1,1):
    c=trimesh.creation.cylinder(radius=1.7,height=14,sections=24)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([s*(PANEL["W"]/2+4),B["WALL"]/2,PANEL["H"]/2]); scuts.append(c)
j=trimesh.creation.cylinder(radius=P.DCJACK_D/2,height=14,sections=40)
j.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
j.apply_translation([-16.0,B["WALL"]/2,PANEL["H"]/2]); scuts.append(j)
scuts.append(blk(4.0,18.0,-1,B["WALL"]+1,PANEL["H"]/2-5.5,PANEL["H"]/2+5.5))   # USB-B / cable slot
panel=fix(Dif(sp,scuts)); report("rear_panel",panel); panel.export(f"{OUT}/rear_panel.stl")
# ---------------- lid ----------------
lid=U([ext(rr(B["X"],B["Y"],B["CORNER"]),B["LID"]), ext(rr(92,80,8),B["PAD"],B["LID"])])
lcuts=[ext(rr(62,58,6),1.8,B["LID"]+B["PAD"]-1.8+0.001)]
lcuts+=[cylZ(2.2,-2,20,x,y) for x,y in COL]
lcuts.append(cylZ(9.0,-2,20,0,0))
lcuts+=[cylZ(2.2,-2,20,x,y) for x,y in MNT]
lcuts+=[cylZ(4.3,B["LID"]-1.4,B["LID"]+1,x,y) for x,y in MNT]
logo=pickle.load(open("/root/work/jinie_logo.pkl","rb"))
lb=logo.bounds; W=20.0; s=W/(lb[2]-lb[0])
logo=affinity.scale(logo,s,s,origin=(0,0)); logo=affinity.translate(logo,-logo.centroid.x,-logo.centroid.y)
LOGO_AT=(-B["X"]/2+26.0,0.0); logo=affinity.translate(logo,*LOGO_AT)
lcuts.append(ext(logo,1.0,B["LID"]+B["PAD"]-0.6))
lid=fix(Dif(lid,lcuts)); report("base_lid (v2)",lid); lid.export(f"{OUT}/base_lid.stl")
import json
json.dump(dict(base=B,ballast=P.BALLAST,pcb=PCB,panel=PANEL,dc_jack_dia=P.DCJACK_D,
               vent_dia=P.VENT2_D,logo_width=W,logo_at=LOGO_AT,mount=COL,lid_screws=MNT,
               note="SMPS removed; external DC adapter via panel-mount jack in the removable rear panel"),
          open(f"{OUT}/base_params.json","w"),indent=1)
print(f"\nfootprint {B['X']} x {B['Y']} x {B['H']+B['LID']+B['PAD']} mm (was 240 x 160 x 72)")
print(f"ballast recess {P.BALLAST['X']}x{P.BALLAST['Y']}x{P.BALLAST['Z']} = {P.BALLAST['X']*P.BALLAST['Y']*P.BALLAST['Z']/1000:.0f} cm3 -> ~{P.BALLAST['X']*P.BALLAST['Y']*P.BALLAST['Z']/1000*7.9:.0f} g of steel")
