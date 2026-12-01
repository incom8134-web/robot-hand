"""HAEBOT Prototype C - base v3. Smaller footprint and height: 132 x 92 x 41 mm.
No SMPS (external DC adapter). PCB-only. Bolt-down holes added because the
smaller footprint gives away stability margin."""
import sys,os,pickle,json,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import U,Dif,blk,cylZ,ext,report,fix
from shapely.geometry import box as SBOX
from shapely import affinity
from loftlib import loft

OUT="/root/work/v2/out"; B=P.BASE3; BAL=P.BALLAST3; SO=P.STANDOFF3
rr=lambda w,h,r=B["CORNER"]: SBOX(-w/2,-h/2,w/2,h/2).buffer(-r,join_style=1,resolution=24)\
                                                    .buffer( r,join_style=1,resolution=24)

def bullnose(w,h,H,r=B["EDGE"],n=5):
    """plan-rounded prism with soft top and bottom edges"""
    secs=[]
    for i in range(n+1):
        t=i/n; k=r*(1-np.sin(t*np.pi/2))
        secs.append((r*(1-np.cos(t*np.pi/2)), rr(w-2*k,h-2*k)))
    secs.append((H-r, rr(w,h)))
    for i in range(n+1):
        t=i/n; k=r*(1-np.cos(t*np.pi/2))
        secs.append((H-r+r*np.sin(t*np.pi/2), rr(w-2*k,h-2*k)))
    seen=set(); out=[]
    for z,p in secs:
        z=round(z,4)
        if z in seen: continue
        seen.add(z); out.append((z,p))
    return loft(sorted(out,key=lambda s:s[0]),N=200)

MNT  = [(-58.0,-38.0),(58.0,-38.0),(-58.0,38.0),(58.0,38.0)]       # lid screws, in the corners
COL  = [(-19.0,-16.0),(19.0,-16.0),(-19.0,16.0),(19.0,16.0)]       # arm flange, UNCHANGED
PCB  = dict(X=100.0,Y=60.0,H=21.6,HOLES=[(-44.0,-24.0),(44.0,-24.0),(-44.0,24.0),(44.0,24.0)])
PANEL= dict(W=52.0,H=24.0,Z=9.0)                                   # removable rear service panel
BD   = [(-58.0,0.0),(58.0,0.0)]                                    # bolt-down to bench

# ---------------- pan ----------------
pan=fix(bullnose(B["X"],B["Y"],B["H"]))
pan=Dif(pan,[ext(rr(B["X"]-2*B["WALL"],B["Y"]-2*B["WALL"],B["CORNER"]-B["WALL"]),B["H"],B["FLOOR"])])
pan=U([pan]
      +[cylZ(5.0,0,B["FLOOR"]+7,x,y) for x,y in MNT]               # lid screw posts
      +[cylZ(3.4,B["FLOOR"],B["FLOOR"]+SO,x,y) for x,y in PCB["HOLES"]]   # PCB standoffs
      +[cylZ(6.0,B["FLOOR"],B["FLOOR"]+3.0,x,y) for x,y in BD])    # bolt-down bosses
# panel screw bosses, inside the rear wall
pan=U([pan]+[blk(s*(PANEL["W"]/2+1),s*(PANEL["W"]/2+7),B["Y"]/2-B["WALL"]-4,B["Y"]/2-B["WALL"],
                 PANEL["Z"],PANEL["Z"]+PANEL["H"]) for s in (-1,1)])

cuts =[cylZ(1.7,B["FLOOR"]-6,B["FLOOR"]+9,x,y) for x,y in MNT]     # M3 pilot, lid screws
cuts+=[cylZ(1.2,B["FLOOR"]-1,B["FLOOR"]+SO+1,x,y) for x,y in PCB["HOLES"]]  # M3 pilot, PCB
cuts+=[cylZ(P.BOLTDOWN/2,-1,B["FLOOR"]+4,x,y) for x,y in BD]       # M5 thru, bolt-down
cuts+=[cylZ(5.0,B["FLOOR"]+1.0,B["FLOOR"]+4,x,y) for x,y in BD]    # counterbore for the head
# ballast recess in the underside
cuts.append(ext(rr(BAL["X"],BAL["Y"],8.0),BAL["Z"],-0.01))
# rear service panel opening
cuts.append(blk(-PANEL["W"]/2,PANEL["W"]/2,B["Y"]/2-6,B["Y"]/2+6,PANEL["Z"],PANEL["Z"]+PANEL["H"]))
for s in (-1,1):                                                   # horizontal panel screw holes
    c=trimesh.creation.cylinder(radius=1.2,height=14,sections=24)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([s*(PANEL["W"]/2+4),B["Y"]/2-B["WALL"]-2,PANEL["Z"]+PANEL["H"]/2]); cuts.append(c)
# side ventilation, two staggered rows
for s in (-1,1):
    for row,z in enumerate((17.0,25.0)):
        for i in range(7):
            y=-27.0+i*9.0+(4.5 if row%2 else 0.0)
            if abs(y)>31: continue
            c=trimesh.creation.cylinder(radius=P.VENT2_D/2,height=20,sections=20)
            c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
            c.apply_translation([s*B["X"]/2,y,z]); cuts.append(c)
pan=fix(Dif(pan,cuts)); report("base_pan (v3)",pan); pan.export(f"{OUT}/base_pan.stl")

# ---------------- rear service panel ----------------
sp=blk(-PANEL["W"]/2+0.3,PANEL["W"]/2-0.3,0,B["WALL"],0.3,PANEL["H"]-0.3)
sp=U([sp]+[blk(s*(PANEL["W"]/2-0.3),s*(PANEL["W"]/2+7),0,B["WALL"],PANEL["H"]/2-5,PANEL["H"]/2+5)
           for s in (-1,1)])
scuts=[]
for s in (-1,1):
    c=trimesh.creation.cylinder(radius=1.7,height=14,sections=24)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    c.apply_translation([s*(PANEL["W"]/2+4),B["WALL"]/2,PANEL["H"]/2]); scuts.append(c)
j=trimesh.creation.cylinder(radius=P.DCJACK_D/2,height=14,sections=40)
j.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
j.apply_translation([-13.0,B["WALL"]/2,PANEL["H"]/2]); scuts.append(j)
scuts.append(blk(3.0,17.0,-1,B["WALL"]+1,PANEL["H"]/2-5.5,PANEL["H"]/2+5.5))   # USB / cable slot
panel=fix(Dif(sp,scuts)); report("rear_panel (v3)",panel); panel.export(f"{OUT}/rear_panel.stl")

# ---------------- lid ----------------
lid=U([ext(rr(B["X"],B["Y"],B["CORNER"]),B["LID"]), ext(rr(62,56,8),B["PAD"],B["LID"])])
lcuts =[ext(rr(48,46,6),1.4,B["LID"]+B["PAD"]-1.4+0.001)]          # shallow seat for the flange
lcuts+=[cylZ(2.2,-2,20,x,y) for x,y in COL]                        # M4 arm flange
lcuts.append(cylZ(9.0,-2,20,0,0))                                  # cable pass-through
lcuts+=[cylZ(2.2,-2,20,x,y) for x,y in MNT]                        # M3 lid screws
lcuts+=[cylZ(4.3,B["LID"]-1.4,B["LID"]+1,x,y) for x,y in MNT]      # countersink
logo=pickle.load(open("/root/work/jinie_logo.pkl","rb"))
lb=logo.bounds; W=16.0; s=W/(lb[2]-lb[0])
logo=affinity.scale(logo,s,s,origin=(0,0)); logo=affinity.translate(logo,-logo.centroid.x,-logo.centroid.y)
LOGO_AT=(-B["X"]/2+22.0,0.0); logo=affinity.translate(logo,*LOGO_AT)
lcuts.append(ext(logo,1.0,B["LID"]+B["PAD"]-0.6))
lid=fix(Dif(lid,lcuts)); report("base_lid (v3)",lid); lid.export(f"{OUT}/base_lid.stl")

TOT=B["H"]+B["LID"]+B["PAD"]
json.dump(dict(base=B,ballast=BAL,standoff=SO,pcb=PCB,panel=PANEL,boltdown=dict(dia=P.BOLTDOWN,at=BD),
               dc_jack_dia=P.DCJACK_D,vent_dia=P.VENT2_D,logo_width=W,logo_at=LOGO_AT,
               mount=COL,lid_screws=MNT,overall=[B["X"],B["Y"],TOT],
               note="v3: footprint and height reduced; bolt-down holes added to recover the lost stability margin"),
          open(f"{OUT}/base_params.json","w"),indent=1)
print(f"\nfootprint {B['X']} x {B['Y']} x {TOT} mm  (v2 was 170 x 115 x 49, v1 240 x 160 x 72)")
print(f"ballast recess {BAL['X']}x{BAL['Y']}x{BAL['Z']} = {BAL['X']*BAL['Y']*BAL['Z']/1000:.1f} cm3"
      f" -> ~{BAL['X']*BAL['Y']*BAL['Z']/1000*7.9:.0f} g of steel")
