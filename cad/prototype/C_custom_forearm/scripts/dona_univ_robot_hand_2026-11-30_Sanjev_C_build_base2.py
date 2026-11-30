import sys,os,pickle,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import U,Dif,blk,cylZ,ext,report,fix
from shapely.geometry import box as SBOX, Polygon
from shapely.ops import unary_union
from shapely import affinity
from loftlib import loft
OUT="/root/work/v2/out"; B=P.BASE
R_CORNER=14.0          # rounded plan corners
R_EDGE  = 3.0          # bullnose on the top and bottom edges
VENT_D  = 4.0          # ventilation hole diameter
SW      = dict(X=19.2,Y=13.2)   # KCD1-101 rocker cutout - set to the bought part
IEC     = dict(X=28.0,Y=47.5)   # C14 inlet, same figure Prototype A used
def rr(w,h,r=R_CORNER): return SBOX(-w/2,-h/2,w/2,h/2).buffer(-r,join_style=1,resolution=24).buffer(r,join_style=1,resolution=24)
def bullnose(w,h,H,r=R_EDGE,n=5):
    """prism with its top and bottom plan-rounded back by r — reads as a soft edge"""
    secs=[]
    for i in range(n+1):
        t=i/n; dz=r*(1-np.cos(t*np.pi/2)); dr=r*(1-np.sin(t*np.pi/2))
        secs.append((dz, rr(w-2*dr,h-2*dr)))
    secs.append((H-r, rr(w,h)))
    for i in range(n+1):
        t=i/n; dz=r*np.sin(t*np.pi/2); dr=r*(1-np.cos(t*np.pi/2))
        secs.append((H-r+dz, rr(w-2*dr,h-2*dr)))
    seen=set(); out=[]
    for z,p in secs:
        z=round(z,4)
        if z in seen: continue
        seen.add(z); out.append((z,p))
    return loft(sorted(out,key=lambda s:s[0]),N=220)
MNT=[(-98.0,-52.0),(98.0,-52.0),(-98.0,52.0),(98.0,52.0)]
COL=[(-19.0,-16.0),(19.0,-16.0),(-19.0,16.0),(19.0,16.0)]
BOARD=dict(X=100.0,Y=60.0,HOLE=(-44.0,-24.0,44.0,24.0))   # 100x60 controller; hole inset TBD
# ---------------- pan ----------------
pan=fix(bullnose(B["X"],B["Y"],B["H"]))
cavity=ext(rr(B["X"]-2*B["WALL"],B["Y"]-2*B["WALL"],R_CORNER-B["WALL"]),B["H"],B["FLOOR"])
pan=Dif(pan,[cavity])
posts=[cylZ(5.0,0,B["FLOOR"]+9,x,y) for x,y in MNT]
rails=[blk(-P.PSU["X"]/2-6,P.PSU["X"]/2+6,s*(P.PSU["Y"]/2+2),s*(P.PSU["Y"]/2+7),B["FLOOR"],B["FLOOR"]+5) for s in (-1,1)]
ledges=[blk(-B["X"]/2+B["WALL"],B["X"]/2-B["WALL"],s*(B["Y"]/2-B["WALL"]-5),s*(B["Y"]/2-B["WALL"]),
            B["FLOOR"]+P.PSU["Z"]+8,B["FLOOR"]+P.PSU["Z"]+12) for s in (-1,1)]   # 8 mm air gap over the PSU
pan=U([pan]+posts+rails+ledges)
cuts=[cylZ(1.7,2,B["FLOOR"]+12,x,y) for x,y in MNT]
# ventilation: staggered grid of small holes on both long sides and in the floor
for s in (-1,1):
    for row,zc in enumerate((18.0,27.0,36.0,45.0)):
        for i in range(13):
            x=-78+i*13.0+(6.5 if row%2 else 0.0)
            if abs(x)>84: continue
            c=trimesh.creation.cylinder(radius=VENT_D/2,height=20,sections=20)
            c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
            c.apply_translation([x,s*B["Y"]/2,zc]); cuts.append(c)
for i in range(9):
    for j in range(5):
        x=-80+i*20.0; y=-40+j*20.0
        if abs(x)<30 and abs(y)<22: continue
        cuts.append(cylZ(VENT_D/2,-2,B["FLOOR"]+2,x,y))
# rear panel: IEC inlet + rocker switch
cuts.append(blk(B["X"]/2-6,B["X"]/2+6,-IEC["X"]/2,IEC["X"]/2,14.0,14.0+IEC["Y"]))
cuts.append(blk(B["X"]/2-6,B["X"]/2+6,-SW["X"]/2+46.0,SW["X"]/2+46.0,22.0,22.0+SW["Y"]))
pan=fix(Dif(pan,cuts)); report("base_pan",pan); pan.export(f"{OUT}/base_pan.stl")
# ---------------- lid with the Jinie icon ----------------
lid=fix(bullnose(B["X"],B["Y"],B["LID"]+3.0))
pad=ext(rr(96,84,10),2.0,B["LID"]+3.0-0.001)
lid=U([lid,pad])
cuts=[ext(rr(66,60,8),1.8,B["LID"]+3.0+2.0-1.8+0.001)]
cuts+=[cylZ(2.2,-2,20,x,y) for x,y in COL]
cuts.append(cylZ(9.0,-2,20,0,0))
cuts+=[cylZ(2.2,-2,20,x,y) for x,y in MNT]
cuts+=[cylZ(4.3,B["LID"]-1.4,B["LID"]+1,x,y) for x,y in MNT]
logo=pickle.load(open("/root/work/jinie_logo.pkl","rb"))
lb=logo.bounds; W=22.0
s=W/(lb[2]-lb[0])
logo=affinity.scale(logo,s,s,origin=(0,0))
logo=affinity.translate(logo,-logo.centroid.x,-logo.centroid.y)
LOGO_AT=(-B["X"]/2+32.0, 0.0)          # front-left of the lid, clear of the column pad
logo=affinity.translate(logo,*LOGO_AT)
TOPZ=B["LID"]+3.0
cuts.append(ext(logo,1.0,TOPZ-0.6))
lid=fix(Dif(lid,cuts)); report("base_lid",lid); lid.export(f"{OUT}/base_lid.stl")
# ---------------- pcb tray above the PSU ----------------
tray=ext(rr(B["X"]-2*B["WALL"]-1.2,B["Y"]-2*B["WALL"]-1.2,10),3.0)
cuts=[]
for i in range(7):
    for j in range(3):
        x=-84+i*28.0; y=-36+j*36.0
        if abs(x)<58 and abs(y)<34: continue
        cuts.append(blk(x-10,x+10,y-13,y+13,-2,6))
cuts+=[cylZ(2.2,-2,6,x,y) for x,y in ((-104,-58),(104,-58),(-104,58),(104,58))]
tray=U([fix(Dif(tray,cuts))]+[cylZ(3.2,3.0,9.0,x,y) for x,y in
        ((BOARD["HOLE"][0],BOARD["HOLE"][1]),(BOARD["HOLE"][2],BOARD["HOLE"][1]),
         (BOARD["HOLE"][0],BOARD["HOLE"][3]),(BOARD["HOLE"][2],BOARD["HOLE"][3]))])
tray=fix(Dif(tray,[cylZ(1.25,2.0,10.0,x,y) for x,y in
        ((BOARD["HOLE"][0],BOARD["HOLE"][1]),(BOARD["HOLE"][2],BOARD["HOLE"][1]),
         (BOARD["HOLE"][0],BOARD["HOLE"][3]),(BOARD["HOLE"][2],BOARD["HOLE"][3]))]))
report("pcb_tray",tray); tray.export(f"{OUT}/pcb_tray.stl")
json=dict(corner_radius=R_CORNER,edge_radius=R_EDGE,vent_dia=VENT_D,switch_cutout=SW,iec_cutout=IEC,
          logo_width=W,logo_at=LOGO_AT,board=BOARD,psu=P.PSU,air_gap_over_psu=8.0)
import json as J; J.dump(json,open(f"{OUT}/base_params.json","w"),indent=1,default=str)
print("\nlogo:",round(W,1),"mm wide, 0.6 mm deep, at",LOGO_AT,"on the lid top")
