"""HAEBOT Prototype C - 10_servo_plate for the 2 + 2 + 1 layout, and the clamp bar (print two).
Servos stand shaft-up with their long side along the arm, two side by side, horn end toward the wrist.
Each is slid in from its outer side and closed by a clamp bar; lips over the two ends hold it down."""
import sys,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from layout221 import G,ribs,rows,pocket,shaft,LINES
from trimesh.creation import box as BOX, cylinder as CYL
from trimesh.transformations import rotation_matrix as R
OUT="/root/work/v2/out"
U=lambda ms: trimesh.boolean.union(ms,engine="manifold"); D=lambda a,ms: trimesh.boolean.difference([a]+ms,engine="manifold")
def blk(x0,x1,y0,y1,z0,z1):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1)); m=BOX(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def cylX(r,x0,x1,y,z,s=32):
    c=CYL(radius=r,height=abs(x1-x0),sections=s); c.apply_transform(R(np.pi/2,[0,1,0])); c.apply_translation([(x0+x1)/2,y,z]); return c
def cylY(r,y0,y1,x,z,s=48):
    c=CYL(radius=r,height=abs(y1-y0),sections=s); c.apply_transform(R(np.pi/2,[1,0,0])); c.apply_translation([x,(y0+y1)/2,z]); return c
def cylZ(r,z0,z1,x,y,s=32):
    c=CYL(radius=r,height=abs(z1-z0),sections=s); c.apply_translation([x,y,(z0+z1)/2]); return c
H=G["HALF"]; XP=H-G["SIDE"]; YT=G["Y_TOP"]; YL=YT+P.LIP; YR=P.Y_RIB; PZ=P.PLATE_Z; GZ1=PZ+P.GUIDE_T
parts=[blk(-XP,XP,0,G["FLOOR"],0,PZ),                                 # floor
       blk(-G["MID"]/2-0.3,G["MID"]/2+0.3,0,YL,0,PZ)]                 # centre wall, to the top of the lips (overlaps them: no edge-only contact)
for a,b in ribs: parts.append(blk(-XP,XP,0,YR,a,b))                   # ribs
for k in range(5):
    x0,x1,a,b=pocket(k)
    parts.append(blk(x0,x1,YT,YL,a,a+P.LIP)); parts.append(blk(x0,x1,YT,YL,b-P.LIP,b))      # hold-down lips
x0,x1,a,b=-G["XC"]-G["POCKET_X"]/2,-G["XC"]+G["POCKET_X"]/2,*rows[2]   # row 3, left: no servo -> closed bay keeps the plate stiff
parts.append(blk(x0,x0+3.0,0,YT,a,b))
FX,FY=28.0,50.0; YC=YR/2.0
parts.append(blk(-FX,FX,YC-FY/2,YC+FY/2,-P.FLANGE_T,0))               # elbow flange, unchanged
parts.append(blk(-XP,XP,6.0,YR,PZ,GZ1))                               # top deck
for a,b in ribs[1:]+[(PZ,GZ1)]:                                       # rib ears above the clamp bars carry the outer tendon lanes
    for s_ in (-1,1): parts.append(blk(s_*(XP-0.5),s_*30.2,YT+0.8,YR,a,b))
body=U(parts); cuts=[]
for k in range(5):
    x0,x1,a,b=pocket(k); cuts.append(blk(x0+3.5,x1-3.5,-1,G["FLOOR"]+1,a+4,b-4))            # floor open under the servo: plugs are on its bottom face
cuts.append(blk(-G["XC"]-9,-G["XC"]+9,-1,G["FLOOR"]+1,rows[2][0]+4,rows[2][1]-4))
for a,b in ribs:
    for s in (-1,1): cuts.append(blk(s*G["XC"]-8,s*G["XC"]+8,13.0,34.0,a-1,b+1))            # rib windows (cables, weight)
for k in range(5):                                                                          # ribs cleared round each drum
    sx,sz=shaft(k); cuts.append(cylY(P.DRUM["OD"]/2+1.2,YT-0.01,YR+2,sx,sz))
for r_,(a,b) in enumerate(rows):                                                            # centre wall windows
    cuts.append(blk(-3,3,14.0,32.0,a+6,b-6))
cuts.append(blk(-13.0,13.0,YC-11.0,YC+11.0,-P.FLANGE_T-1,1))
for sx_ in (-1,1):
    for sy_ in (-1,1): cuts.append(blk(sx_*(FX-2.2),sx_*(FX+1),YC+sy_*(FY/2-2.2),YC+sy_*(FY/2+1),-P.FLANGE_T-1,0.0))   # flange corners relieved: they touched the shell
for x in (-19.0,19.0):
    for y in (YC-16.0,YC+16.0): cuts.append(cylZ(2.2,-P.FLANGE_T-1,1,x,y))
for a,b in ribs:                                                                            # clamp-bar pilots, both sides
    for s in (-1,1): cuts.append(cylX(1.25,s*(XP-11),s*(XP+1),22.0,(a+b)/2))
# tendon guide holes
for (k,side,lx,ly,first,(ex,ey)) in LINES:
    z0=(ribs[first][0] if first is not None else ribs[P.SERVOS221[k][0]+1][0]); zl=ribs[3][0]
    cuts.append(cylZ(G["EYE_D"]/2,z0-1,zl+0.5,lx,ly,20))
    cuts.append(trimesh.creation.cylinder(radius=G["EYE_D"]/2,segment=[[lx,ly,zl-0.3],[ex+(ex-lx)*0.15,ey+(ey-ly)*0.15,GZ1+1.5]],sections=20))   # last rib + deck: straight or slanted bore
    cone=trimesh.creation.cone(radius=1.9,height=2.0,sections=20); cone.apply_transform(R(np.pi,[1,0,0])); cone.apply_translation([lx,ly,z0+2.0-0.01]); cuts.append(cone)
spine=D(body,cuts)
# trim to the shell cavity: intersect with a clean loft of the cavity shrunk 0.5 mm (flange below z=0 is left alone)
from shapely.ops import unary_union
from shapely.geometry import Polygon
from shapely import affinity
sys.path.insert(0,'/root/work/v2'); from loftlib import loft
sh=[trimesh.load(f"{OUT}/forearm_shell_{s_}.stl") for s_ in ("left","right")]
def cavity(z):
    ps=[]
    for m in sh:
        sec=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        if sec is None: continue
        p,T=sec.to_2D()
        for g in p.polygons_full:
            if g.area>5: ps.append(affinity.affine_transform(g,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]]))
    u=unary_union(ps).buffer(2.5,join_style=1).buffer(-2.5,join_style=1); u=max(u.geoms,key=lambda g:g.area) if u.geom_type=="MultiPolygon" else u
    if not u.interiors: return None
    return max((Polygon(r_) for r_ in u.interiors),key=lambda g:g.area)
secs=[]
for z in np.arange(0.5,165.6,2.5):
    c=cavity(z)
    if c is not None and c.area>1500: secs.append((float(z),c.buffer(-0.8)))
secs[0]=(-0.02,secs[0][1]); print("cavity sections used:",len(secs))
cav=loft(secs,N=240); before=spine.volume
flange=trimesh.boolean.intersection([spine,blk(-100,100,-100,100,-50,0.0)],engine="manifold")
spine=U([trimesh.boolean.intersection([spine,cav],engine="manifold"),flange]); bodies=sorted(spine.split(only_watertight=False),key=lambda m:-abs(m.volume)); spine=bodies[0]
print(f"servo_plate: {spine.volume/1000:.1f} cm3 ext {np.round(spine.extents,1)} watertight={spine.is_watertight} trimmed_by_shell={before-spine.volume-sum(abs(b.volume) for b in bodies[1:]):.0f} mm3 dropped={[round(abs(b.volume),1) for b in bodies[1:]]}")
spine.export(f"{OUT}/servo_plate.stl"); chk=trimesh.load(f"{OUT}/servo_plate.stl"); print("reloaded: volume",chk.is_volume,"watertight",chk.is_watertight)
cb=blk(XP,H,0,YT,0,PZ); c2=[]
for a,b in rows: c2.append(blk(XP-1,H+1,11.0,33.0,a+6.0,b-6.0))
for a,b in ribs: c2.append(cylX(1.7,XP-1,H+1,22.0,(a+b)/2)); c2.append(cylX(3.1,H-1.4,H+1,22.0,(a+b)/2))
clamp=trimesh.boolean.intersection([D(cb,c2),cav],engine="manifold"); mir=clamp.copy(); mir.apply_transform(np.diag([-1,1,1,1.0])); mir.invert(); clamp=trimesh.boolean.intersection([clamp,trimesh.boolean.intersection([mir,cav],engine="manifold").apply_transform(np.diag([-1,1,1,1.0]))],engine="manifold") if False else clamp; print(f"clamp_bar: {clamp.volume/1000:.1f} cm3 ext {np.round(clamp.extents,1)} watertight={clamp.is_watertight}"); clamp.export(f"{OUT}/clamp_bar.stl")

# the left bar is the mirror image, trimmed to the cavity on its own side
lb=D(blk(-H,-XP,0,YT,0,PZ),[blk(-H-1,-XP+1,11.0,33.0,a+6.0,b_-6.0) for a,b_ in rows]+[cylX(1.7,-H-1,-XP+1,22.0,(a+b_)/2) for a,b_ in ribs]+[cylX(3.1,-H-1,-H+1.4,22.0,(a+b_)/2) for a,b_ in ribs])
lb=trimesh.boolean.intersection([lb,cav],engine="manifold"); print(f"clamp_bar_left: {lb.volume/1000:.1f} cm3 watertight={lb.is_watertight}"); lb.export(f"{OUT}/clamp_bar_left.stl")
