"""HAEBOT Prototype C - 16_wrist_cuff. One smooth piece between the forearm shells and the hand.
The shells are cut square at Z_CUT (their pointed neck is removed); the cuff carries on from
the shell outline and narrows in an S-curve to the hand's two wrist prongs.
  spigot  - drops inside the shells          bar    - 2 x M3 down into the servo plate's top deck
  deck    - 10 tendon holes, two rows of five, either side of the wrist bolt (InMoov style)
  cheeks  - inside the prongs, M8 cross bolt; flat tops under the wrist body stop the hand nodding"""
import sys,json,pickle,shutil,os,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from util import U,Dif,Int,blk,ext,fix,report,cylZ
from loftlib import loft,resample,rrect
from shapely.ops import unary_union
from shapely.geometry import Polygon
from shapely import affinity
OUT="/root/work/v2/out"; C=P.CUFF; ZC=C["Z_CUT"]
for s in ("forearm_shell_left","forearm_shell_right"):
    if not os.path.exists(f"{OUT}/{s}_nowrist.stl"): shutil.copy(f"{OUT}/{s}.stl",f"{OUT}/{s}_nowrist.stl")
if not os.path.exists(f"{OUT}/servo_plate_nowrist.stl"): shutil.copy(f"{OUT}/servo_plate.stl",f"{OUT}/servo_plate_nowrist.stl")
SL=trimesh.load(f"{OUT}/forearm_shell_left_nowrist.stl"); SR=trimesh.load(f"{OUT}/forearm_shell_right_nowrist.stl"); PL=trimesh.load(f"{OUT}/servo_plate_nowrist.stl")
ZT=float(max(SL.bounds[1,2],SR.bounds[1,2])); ZTOP=ZT+4.0                      # prong tips stay where they were
def ring(z):
    ps=[]
    for m in (SL,SR):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); p,T=s.to_2D()
        for g in p.polygons_full:
            if g.area>5: ps.append(affinity.affine_transform(g,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]]))
    u=unary_union(ps).buffer(0.6,join_style=2).buffer(-0.6,join_style=2)
    u=max(u.geoms,key=lambda g:g.area) if u.geom_type=="MultiPolygon" else u
    return Polygon(u.exterior),max((Polygon(r) for r in u.interiors),key=lambda g:g.area)
cy=ring(ZT-0.3)[1].centroid.y
named=pickle.load(open('/root/work/hand_real.pkl','rb')); STAND=np.eye(4); STAND[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]]
wl=[m for n,m in named if n=="WristlargeV4"][0].copy(); wl.apply_transform(STAND)
HAND=np.eye(4); HAND[:3,3]=[0,cy-(wl.bounds[0,1]+18.9/2),ZTOP-wl.bounds[0,2]]; HAND=HAND@STAND
hand={n:m.copy().apply_transform(HAND) for n,m in named}; wl=hand["WristlargeV4"]; cov=hand["hand_cover"]
V=wl.vertices; pr=V[V[:,2]<ZTOP+10]; xl=pr[pr[:,0]<0][:,0]; xr=pr[pr[:,0]>0][:,0]; gap=(float(xl.max()),float(xr.min())); y0,y1=float(pr[:,1].min()),float(pr[:,1].max())
s=wl.section(plane_origin=[(xl.min()+xl.max())/2,0,0],plane_normal=[1,0,0]); p,T=s.to_2D()
for g in p.polygons_full:
    for r in g.interiors:
        c=np.array(r.coords); w=(T@np.c_[c,np.zeros(len(c)),np.ones(len(c))].T).T[:,:3]
        if w[:,2].min()<ZTOP+14: hole=(w.min(0)+w.max(0))/2
by,bz=float(hole[1]),float(hole[2]); xm=(gap[0]+gap[1])/2
# ---- shells cut square ----
keepbox=blk(-200,200,-200,200,-200,ZC); shells={}
for nm,m in (("left",SL),("right",SR)):
    q=trimesh.boolean.intersection([m,keepbox],engine="manifold"); report(f"forearm_shell_{nm} (cut at {ZC})",q); q.export(f"{OUT}/forearm_shell_{nm}.stl"); shells[nm]=q
# ---- cuff skin: shell outline -> rounded rectangle under the prongs ----
A,cavA=ring(ZC-0.3); Bp=rrect(float(xr.max()-xl.min())+7.0,(y1-y0)+5.0,9.0,(xl.min()+xr.max())/2,(y0+y1)/2)
N=200; cen=A.centroid.coords[0]
def blend(Pa,Pb,z0,z1,n):
    a=resample(Pa,N,cen); b=resample(Pb,N,cen); out=[]
    for i in range(n+1):
        t=i/n; sm=t*t*(3-2*t); out.append((z0+(z1-z0)*t,Polygon(a*(1-sm)+b*sm)))
    return out
skin=fix(loft(blend(A,Bp,ZC,ZTOP,14),N=N))
sp_o=cavA.buffer(-C["FIT"]); sp_i=cavA.buffer(-C["FIT"]-C["WALL"])
bore=fix(loft(blend(sp_i,Bp.buffer(-C["WALL"]),ZC-0.01,ZTOP-C["DECK"],12),N=N))        # starts at the spigot bore so wall and spigot are one
spig=Dif(ext(sp_o,C["SPIGOT"]+0.2,ZC-C["SPIGOT"]),[ext(sp_i,C["SPIGOT"]+2,ZC-C["SPIGOT"]-1)])
bar=trimesh.boolean.intersection([blk(-60,60,21.5,28.5,ZC-C["SPIGOT"],ZC+0.5),ext(sp_o,C["SPIGOT"]+1,ZC-C["SPIGOT"])],engine="manifold")
cheeks=[blk(gap[0]+C["FIT"],gap[0]+C["FIT"]+C["CHEEK"],y0+0.3,y1-0.3,ZTOP-0.1,ZTOP+C["CHEEK_H"]),
        blk(gap[1]-C["FIT"]-C["CHEEK"],gap[1]-C["FIT"],y0+0.3,y1-0.3,ZTOP-0.1,ZTOP+C["CHEEK_H"])]
body=U([Dif(skin,[bore]),spig,bar]+cheeks)
cuts=[]
for d in ((0,0,0),(0,0.5,0),(0,0,-0.6),(0.5,0,0),(-0.5,0,0)): q=cov.copy(); q.apply_translation(d); cuts.append(q)
for dx in (-0.35,0.35):
    for dy in (-0.35,0.35): q=wl.copy(); q.apply_translation([dx,dy,-0.15]); cuts.append(q)
bolt=trimesh.creation.cylinder(radius=C["BOLT_D"]/2,height=90,sections=48); bolt.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); bolt.apply_translation([xm,by,bz]); cuts.append(bolt)
TEND=[(xm+(i-2)*C["PITCH"],by+sgn*C["ROW"]) for sgn in (-1,1) for i in range(5)]
cuts+=[cylZ(C["TENDON_D"]/2,ZTOP-C["DECK"]-1,ZTOP+1,x,y) for x,y in TEND]
for x,y in C["SCREWS"]:
    cuts.append(cylZ(1.7,ZC-C["SPIGOT"]-1,ZC+2,x,y)); cuts.append(cylZ(3.25,ZTOP-C["DECK"]-1,ZTOP+1,x,y))    # M3 clearance in the bar, driver access through the deck
cuff=Dif(body,[U(cuts)]); bodies=sorted(cuff.split(only_watertight=False),key=lambda m:-abs(m.volume)); print("bodies:",[round(abs(b.volume),1) for b in bodies]); cuff=bodies[0]
report("wrist_cuff",cuff); cuff.export(f"{OUT}/wrist_cuff.stl")
# ---- servo plate: two M3 pilots in the top deck ----
pl=fix(Dif(PL,[cylZ(1.25,PL.bounds[1,2]-6.5,PL.bounds[1,2]+1,x,y) for x,y in C["SCREWS"]])); report("servo_plate (+2 pilots)",pl); pl.export(f"{OUT}/servo_plate.stl")
pickle.dump(dict(HAND=HAND,ZT=ZT),open('/root/work/v2/wrist_place.pkl','wb'))
# ---- checks ----
s=PL.section(plane_origin=[0,0,PL.bounds[1,2]-2],plane_normal=[0,0,1]); p,T=s.to_2D(); PH=[]
for g in p.polygons_full:
    for r in g.interiors:
        c=np.array(r.coords); w=(T@np.c_[c,np.zeros(len(c)),np.ones(len(c))].T).T[:,:2]; PH.append(w.mean(0))
PH=sorted(PH,key=lambda q:(round(q[1]),q[0])); TD=sorted(TEND,key=lambda q:(round(q[1]),q[0])); rub=0.0
for a,b in zip(PH,TD):
    p0=np.array([a[0],a[1],PL.bounds[1,2]]); p1=np.array([b[0],b[1],ZTOP-C["DECK"]]); seg=trimesh.creation.cylinder(radius=0.5,segment=[p0,p1],sections=10); rub+=float(Int(seg,cuff).volume)
handall=trimesh.util.concatenate(list(hand.values())); sh=trimesh.util.concatenate(list(shells.values()))
rep=dict(part="16_wrist_cuff",z_cut=ZC,prong_tips_z=ZTOP,bolt=dict(thread="M8",hole=C["BOLT_D"],y=round(by,2),z=round(bz,2),length_mm=round(float(xr.max()-xl.min())+12)),
  tendon_holes=[[round(x,1),round(y,1)] for x,y in TEND],plate_screws=[list(q) for q in C["SCREWS"]],wall=C["WALL"],
  interference_mm3=dict(cuff_vs_shells=round(float(Int(cuff,sh).volume),2),cuff_vs_plate=round(float(Int(cuff,pl).volume),2),cuff_vs_wrist=round(float(Int(cuff,wl).volume),2),
    cuff_vs_hand_cover=round(float(Int(cuff,cov).volume),2),cuff_vs_whole_hand=round(float(Int(cuff,handall).volume),2),hand_vs_shells=round(float(Int(handall,sh).volume),2),tendons_vs_cuff=round(rub,2)),
  volume_cm3=round(float(cuff.volume)/1000,2),extents=[round(float(e),1) for e in cuff.extents],watertight=bool(cuff.is_watertight))
json.dump(rep,open(f"{OUT}/wrist_report.json","w"),indent=1); print(json.dumps(rep["interference_mm3"]),rep["volume_cm3"],rep["extents"],rep["watertight"])
