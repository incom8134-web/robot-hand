import sys, os, numpy as np, trimesh
sys.path.insert(0,'/root/work/v2')
import params as P
from trimesh.creation import box as BOX, cylinder as CYL, extrude_polygon
from trimesh.transformations import rotation_matrix as R
from shapely.geometry import Polygon
OUT="/root/work/v2/out"; os.makedirs(OUT,exist_ok=True)
U=lambda ms: trimesh.boolean.union([m for m in ms if m is not None],engine="manifold")
D=lambda a,ms: trimesh.boolean.difference([a]+[m for m in ms if m is not None],engine="manifold")
def blk(x0,x1,y0,y1,z0,z1):
    m=BOX(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def cylX(r,x0,x1,y,z,s=32):
    c=CYL(radius=r,height=x1-x0,sections=s); c.apply_transform(R(np.pi/2,[0,1,0])); c.apply_translation([(x0+x1)/2,y,z]); return c
def cylY(r,y0,y1,x,z,s=32):
    c=CYL(radius=r,height=y1-y0,sections=s); c.apply_transform(R(np.pi/2,[1,0,0])); c.apply_translation([x,(y0+y1)/2,z]); return c
def cylZ(r,z0,z1,x,y,s=32):
    c=CYL(radius=r,height=z1-z0,sections=s); c.apply_translation([x,y,(z0+z1)/2]); return c
PX,PZ=P.POCKET["X"]/2, P.POCKET["Z"]
XIN, XBACK = PX, PX+P.WALL          # 23.1, 26.6
ribs=[(i*P.PITCH, i*P.PITCH+P.RIB) for i in range(P.NS+1)]
pockets=[(ribs[i][1], ribs[i+1][0]) for i in range(P.NS)]
print("ribs",[(round(a,1),round(b,1)) for a,b in ribs])
print("pockets",[(round(a,1),round(b,1)) for a,b in pockets])
parts=[]
parts.append(blk(-XBACK,XIN,0,P.FLOOR,0,P.PLATE_Z))                      # floor
parts.append(blk(-XBACK,-XIN,0,P.Y_RIB,0,P.PLATE_Z))                     # back wall
for a,b in ribs: parts.append(blk(-XBACK,XIN,0,P.Y_RIB,a,b))             # transverse ribs
for a,b in pockets:                                                      # retaining lips
    parts.append(blk(-XIN,XIN,P.Y_TOP,P.Y_LIP,a,a+P.LIP))
    parts.append(blk(-XIN,XIN,P.Y_TOP,P.Y_LIP,b-P.LIP,b))
# elbow mounting flange
FX,FY=28.0,50.0
YC=P.Y_RIB/2.0
FY0,FY1=YC-FY/2,YC+FY/2
parts.append(blk(-FX,FX,FY0,FY1,-P.FLANGE_T,0))
for x in (-FX+8,FX-8):
    for y in (10.0,FY-10.0): pass
# tendon guide block at the wrist end
GZ0,GZ1=P.PLATE_Z,P.PLATE_Z+P.GUIDE_T
parts.append(blk(-XIN,XIN,6.0,46.0,GZ0,GZ1))
body=U(parts)
cuts=[]
# floor lightening under each pocket
for a,b in pockets:
    cuts.append(blk(-17.0,17.0,-1,P.FLOOR+1,a+4,b-4))
# rib windows: the servo is held at the edges of its face, the middle is dead material
for a,b in ribs:
    cuts.append(blk(-15.0,15.0,11.0,33.0,a-1,b+1))
# lighten the rib above the servo, keeping a 34 mm central band to guard the drum
for a,b in ribs:
    cuts.append(blk(-XBACK-1,-21.0,P.Y_LIP,P.Y_RIB+1,a-1,b+1))
# back-wall windows between ribs
for a,b in pockets:
    cuts.append(blk(-XBACK-1,-XIN+1,9.0,34.0,a+4.0,b-4.0))
# flange window
cuts.append(blk(-13.0,13.0,YC-11.0,YC+11.0,-P.FLANGE_T-1,1))
# flange bolt holes M4
for x in (-19.0,19.0):
    for y in (YC-16.0,YC+16.0):
        cuts.append(cylZ(2.2,-P.FLANGE_T-1,1,x,y))
# clamp-bar pilot holes, one per rib, 2.5 mm for M3 self-tapping
for a,b in ribs:
    cuts.append(cylX(1.25,XIN-11,XIN+1,20.0,(a+b)/2))
# tendon guide holes: 2 rows x 5
for y in (17.0,33.0):
    for i in range(5):
        x=-18.0+i*9.0
        cuts.append(cylZ(1.3,GZ0-1,GZ1+1,x,y))
spine=D(body,cuts)
spine=max(spine.split(only_watertight=False),key=lambda m:m.volume)
print(f"servo_plate: {spine.volume/1000:.1f} cm3  extents {np.round(spine.extents,1)}  watertight={spine.is_watertight}")
spine.export(os.path.join(OUT,"servo_plate.stl"))
# ---- clamp bar ----
cb=blk(XIN,XBACK,0,P.Y_TOP,0,P.PLATE_Z)
cuts=[]
for a,b in pockets:
    cuts.append(blk(XIN-1,XBACK+1,9.0,33.0,a+5.0,b-5.0))     # viewing / cooling windows
for a,b in ribs:
    cuts.append(cylX(1.7,XIN-1,XBACK+1,20.0,(a+b)/2))        # M3 clearance
    cuts.append(cylX(3.1,XBACK-2.2,XBACK+1,20.0,(a+b)/2))    # counterbore
clamp=D(cb,cuts)
print(f"clamp_bar : {clamp.volume/1000:.1f} cm3  extents {np.round(clamp.extents,1)}  watertight={clamp.is_watertight}")
clamp.export(os.path.join(OUT,"clamp_bar.stl"))
# ---- drum ----
def spline_hole(rt=3.01,rr=2.65,z=25,steps=6):
    pts=[]
    for i in range(z):
        a0=2*np.pi*i/z
        for j in range(steps+1): a=a0+(np.pi/z)*j/steps; pts.append((rt*np.cos(a),rt*np.sin(a)))
        for j in range(steps+1): a=a0+np.pi/z+(np.pi/z)*j/steps; pts.append((rr*np.cos(a),rr*np.sin(a)))
    return Polygon(pts)
d=P.DRUM
hub=CYL(radius=d["HUB_D"]/2,height=d["HUB_T"],sections=64); hub.apply_translation([0,0,d["HUB_T"]/2])
bodyc=CYL(radius=d["OD"]/2,height=d["T"]-d["HUB_T"],sections=96); bodyc.apply_translation([0,0,d["HUB_T"]+(d["T"]-d["HUB_T"])/2])
drum=U([hub,bodyc])
gz=d["HUB_T"]+(d["T"]-d["HUB_T"])/2
groove=trimesh.creation.annulus(r_min=d["OD"]/2-d["GROOVE_D"],r_max=d["OD"]/2+1,height=d["GROOVE_W"],sections=96)
groove.apply_translation([0,0,gz])
bore=extrude_polygon(spline_hole(),d["T"]+4); bore.apply_translation([0,0,-2])
cb2=CYL(radius=3.25,height=2.6,sections=48); cb2.apply_translation([0,0,d["T"]-1.3+0.001])
anch=[]
for s in (0,np.pi):
    h=CYL(radius=0.75,height=d["T"]+4,sections=20); h.apply_translation([7.5*np.cos(s),7.5*np.sin(s),d["T"]/2]); anch.append(h)
    sl=BOX(extents=[5.5,1.5,d["GROOVE_W"]]); sl.apply_transform(R(s,[0,0,1]))
    sl.apply_translation([9.3*np.cos(s),9.3*np.sin(s),gz]); anch.append(sl)
drum=D(drum,[groove,bore,cb2]+anch)
print(f"drum      : {drum.volume/1000:.2f} cm3 extents {np.round(drum.extents,1)} watertight={drum.is_watertight}")
drum.export(os.path.join(OUT,"tendon_drum.stl"))
coup=D(CYL(radius=9.0,height=4.0,sections=64),[extrude_polygon(spline_hole(),8).apply_translation([0,0,-2]) or None])
