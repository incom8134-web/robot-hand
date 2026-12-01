"""HAEBOT Prototype C - 16_wrist_block. Joins the InMoov hand (WristlargeV4's two prongs,
dia 8 cross hole) to the forearm. Forearm frame (same as the servo plate and shells).
  plug   - fills the shell-top opening; the two shell halves close around it, 4 x M3 radial
  collar - sits on the shell rim; the flat prong tips seat on it
  cheeks - two tongues inside the prongs, M8 bolt through prongs + cheeks; centre left open for tendons
  pockets- the collar is cut to the prong tips, so the hand cannot rock on the bolt"""
import sys,json,pickle,shutil,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import U,Dif,Int,blk,ext,fix,report
from loftlib import loft
from shapely.ops import unary_union
from shapely.geometry import Polygon,box
from shapely import affinity
OUT="/root/work/v2/out"; W=P.WRIST
for s in ("left","right"):
    if not os.path.exists(f"{OUT}/forearm_shell_{s}_nowrist.stl"): shutil.copy(f"{OUT}/forearm_shell_{s}.stl",f"{OUT}/forearm_shell_{s}_nowrist.stl")
SL=trimesh.load(f"{OUT}/forearm_shell_left_nowrist.stl"); SR=trimesh.load(f"{OUT}/forearm_shell_right_nowrist.stl")
ZT=float(max(SL.bounds[1,2],SR.bounds[1,2]))                      # shell rim
def ring(z):
    ps=[]
    for m in (SL,SR):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); p,T=s.to_2D()
        for g in p.polygons_full:
            if g.area>5: ps.append(affinity.affine_transform(g,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]]))
    u=unary_union(ps).buffer(0.6,join_style=2).buffer(-0.6,join_style=2)
    u=max(u.geoms,key=lambda g:g.area) if u.geom_type=="MultiPolygon" else u
    cav=max((Polygon(r) for r in u.interiors),key=lambda g:g.area); return Polygon(u.exterior),cav
outer,cavT=ring(ZT-0.3); cy=cavT.centroid.y
# plug: lofted to the shell cavity, FIT smaller all round
secs=[(z,ring(z)[1].buffer(-W["FIT"])) for z in np.linspace(ZT-W["PLUG"],ZT-0.3,6)]; secs[-1]=(ZT,secs[-1][1])
plug=fix(loft(secs,N=160)); collar=ext(outer,W["COLLAR"],ZT)
# hand position: prong mid-thickness on the shell-top centre, prong tips on the collar
named=pickle.load(open('/root/work/hand_real.pkl','rb')); STAND=np.eye(4); STAND[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]]
wl=[m for n,m in named if n=="WristlargeV4"][0].copy(); wl.apply_transform(STAND)
HAND=np.eye(4); HAND[:3,3]=[0,cy-(wl.bounds[0,1]+18.9/2), ZT+W["COLLAR"]-wl.bounds[0,2]]; HAND=HAND@STAND
hand={n:m.copy().apply_transform(HAND) for n,m in named}; wl=hand["WristlargeV4"]
# prongs, measured on the placed part
zt=ZT+W["COLLAR"]; V=wl.vertices; pr=V[V[:,2]<zt+10]
xl=pr[pr[:,0]<0][:,0]; xr=pr[pr[:,0]>0][:,0]; gap=(float(xl.max()),float(xr.min())); y0,y1=float(pr[:,1].min()),float(pr[:,1].max())
s=wl.section(plane_origin=[(xl.min()+xl.max())/2,0,0],plane_normal=[1,0,0]); p,T=s.to_2D(); hole=None
for g in p.polygons_full:
    for r in g.interiors:
        c=np.array(r.coords); w=(T@np.c_[c,np.zeros(len(c)),np.ones(len(c))].T).T[:,:3]
        if w[:,2].min()<zt+14: hole=(w.min(0)+w.max(0))/2
by,bz=float(hole[1]),float(hole[2])
cheeks=[blk(gap[0]+W["FIT"],gap[0]+W["FIT"]+W["CHEEK"],y0+0.3,y1-0.3,zt-0.1,zt+W["TONGUE_H"]+8.0),
        blk(gap[1]-W["FIT"]-W["CHEEK"],gap[1]-W["FIT"],y0+0.3,y1-0.3,zt-0.1,zt+W["TONGUE_H"]+8.0)]
# pocket walls round the prong tips (palm side and outer sides), 7 mm high
wallz=7.0; pock=[blk(xl.min()-4,gap[0]+W["FIT"]+1.5,y0-0.2,y1+3.5,zt-0.1,zt+wallz), blk(gap[1]-W["FIT"]-1.5,xr.max()+4,y0-0.2,y1+3.5,zt-0.1,zt+wallz)]
body=U([plug,collar]+cheeks+pock)
cuts=[]
for dx in (-0.35,0.35):
    for dy in (-0.35,0.35):
        q=wl.copy(); q.apply_translation([dx,dy,0]); cuts.append(q); q=wl.copy(); q.apply_translation([dx,dy,-0.3]); cuts.append(q)
cov=hand["hand_cover"]
for d in ((0,0,0),(0,0.5,0),(0,0,-0.6),(0.5,0,0),(-0.5,0,0)): q=cov.copy(); q.apply_translation(d); cuts.append(q)
bolt=trimesh.creation.cylinder(radius=W["BOLT_D"]/2,height=90,sections=48); bolt.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); bolt.apply_translation([(gap[0]+gap[1])/2,by,bz]); cuts.append(bolt)
tx0,tx1=gap[0]+W["FIT"]+W["CHEEK"],gap[1]-W["FIT"]-W["CHEEK"]
cuts.append(blk(tx0,tx1,y0+2.0,y1-2.0,ZT-W["PLUG"]-1,zt+30))              # tendon passage, open to the hand
from shapely.geometry import LineString
def cylx(r,x0,x1,y,z):
    c=trimesh.creation.cylinder(radius=r,height=abs(x1-x0),sections=32); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); c.apply_translation([(x0+x1)/2,y,z]); return c
SZ=ZT+W["SCREW_Z"]; ro,rc=ring(SZ); SCR=[]
for sx in (-1,1):
    for yy in (cy-6.0,cy+6.0):
        ln=LineString([(0,yy),(sx*80,yy)]); xo=abs(ro.exterior.intersection(ln).bounds[0 if sx<0 else 2]); xi=abs(rc.exterior.intersection(ln).bounds[0 if sx<0 else 2])
        cuts.append(cylx(1.25,sx*(xi-13.0),sx*(xi+1.0),yy,SZ)); SCR.append((sx,yy,xo,xi))      # M3 pilot, 12 mm into the plug
blkm=Dif(body,[U(cuts)]); parts_=sorted(blkm.split(only_watertight=False),key=lambda m:-abs(m.volume))
print("bodies after cut:",[round(abs(q.volume),1) for q in parts_]); blkm=parts_[0]; blkm=blkm if blkm.is_volume else fix(blkm)
report("wrist_block",blkm); blkm.export(f"{OUT}/wrist_block.stl")
# shells: 2 x M3 each, clearance hole + counterbore so an M3 x 16 reaches the plug
for nm,m,sx in (("left",SL,-1),("right",SR,1)):
    hs=[]
    for s2,yy,xo,xi in SCR:
        if s2!=sx: continue
        hs.append(cylx(1.7,sx*(xi-1.0),sx*(xo+1.0),yy,SZ)); hs.append(cylx(3.1,sx*(xi+4.0),sx*(xo+1.0),yy,SZ))
    q=fix(Dif(m,hs)); report(f"forearm_shell_{nm} (+wrist screws)",q); q.export(f"{OUT}/forearm_shell_{nm}.stl")
pickle.dump(dict(HAND=HAND,ZT=ZT),open('/root/work/v2/wrist_place.pkl','wb'))
SLh=trimesh.load(f"{OUT}/forearm_shell_left.stl"); SRh=trimesh.load(f"{OUT}/forearm_shell_right.stl"); pl=trimesh.load(f"{OUT}/servo_plate.stl")
handall=trimesh.util.concatenate(list(hand.values()))
rep=dict(shell_rim_z=ZT,prong_gap_x=[round(g,2) for g in gap],prong_y=[round(y0,2),round(y1,2)],bolt=dict(dia=W["BOLT_D"],y=round(by,2),z=round(bz,2),length_needed_mm=round(float(xr.max()-xl.min())+10,0)),
  hand_shift_from_previous=dict(y=round(float(HAND[1,3]),2),z_raise=W["COLLAR"]),screws=[dict(side=s,y=round(y,1),z=round(SZ,1),shell_wall_mm=round(xo-xi,1),wall_under_head_mm=4.0,thread_in_plug_mm=12.0) for s,y,xo,xi in SCR],
  interference_mm3=dict(block_vs_shells=round(float(Int(blkm,SLh).volume+Int(blkm,SRh).volume),2),block_vs_plate=round(float(Int(blkm,pl).volume),2),
     block_vs_wrist=round(float(Int(blkm,wl).volume),2),block_vs_hand_cover=round(float(Int(blkm,cov).volume),2),block_vs_all_hand=round(float(Int(blkm,handall).volume),2),
     hand_vs_shells=round(float(Int(handall,SLh).volume+Int(handall,SRh).volume),2)),
  volume_cm3=round(float(blkm.volume)/1000,2),extents=[round(float(e),1) for e in blkm.extents])
json.dump(rep,open(f"{OUT}/wrist_report.json","w"),indent=1); print(json.dumps(rep,indent=1))
