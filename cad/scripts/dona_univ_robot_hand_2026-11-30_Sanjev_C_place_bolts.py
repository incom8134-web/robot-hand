"""Prototype C - InMoov printed bolts (Bolt_entretoise7) placed on the three dia-8 hinges.
Returns [(name, mesh in forearm frame)] and writes the two print files."""
import sys,pickle,json,numpy as np,trimesh
sys.path.insert(0,'/root/work'); sys.path.insert(0,'/root/work/v2')
from util import Int
from holes3d import L
OUT="/root/work/v2/out"
def head_h(b):
    for z in np.arange(3,12,0.25):
        s=b.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        if np.ptp(s.vertices[:,:2],axis=0).max()<8.6: return float(z)
def on_axis(b,p_head,d):
    """bolt printed along +Z, head at the bottom: put the underside of the head at p_head, shaft along d"""
    q=b.copy(); c=q.bounds.mean(0); q.apply_translation([-c[0],-c[1],-head_h(b)])
    d=d/np.linalg.norm(d); M=trimesh.geometry.align_vectors([0,0,1],d); q.apply_transform(M); q.apply_translation(p_head); return q
def build():
    B=list(L("Bolt_entretoise7").split(only_watertight=False)); b80,b53=B[3],B[5]
    WP=pickle.load(open('/root/work/v2/wrist_place.pkl','rb')); H=WP["HAND"]; rep=json.load(open(f"{OUT}/wrist_report.json"))
    named=pickle.load(open('/root/work/hand_real.pkl','rb')); hand=trimesh.util.concatenate([m.copy().apply_transform(H) for n,m in named])
    cuff=trimesh.load(f"{OUT}/wrist_cuff.stl"); world=trimesh.util.concatenate([hand,cuff]); out=[]; log={}
    def best(name,b,p0,p1):
        cands=[]
        for a,c in ((p0,p1),(p1,p0)):
            q=on_axis(b,a,c-a); cands.append((float(Int(q,world).volume),q))
        v,q=min(cands,key=lambda t:t[0]); out.append((name,q)); log[name]=dict(span_mm=round(float(np.linalg.norm(p1-p0)),1),overlap_mm3=round(v,1))
    tf=lambda p:(H@np.array([p[0],p[1],p[2],1.0]))[:3]
    n85=np.array([np.cos(np.radians(85)),np.sin(np.radians(85)),0]); pt=np.array([-32.1,2.8,9.5])
    best("bolt_thumb_53",b53,tf(pt+n85*-13.2),tf(pt+n85*30.3))
    n50=np.array([np.cos(np.radians(50)),np.sin(np.radians(50)),0]); pd=np.array([7.6,-6.4,9.5])
    best("bolt_ring_pinky_80",b80,tf(pd+n50*-19.3),tf(pd+n50*47.9))
    wl=[m for n,m in named if n=="WristlargeV4"][0].copy().apply_transform(H); V=wl.vertices; pr=V[V[:,2]<rep["prong_tips_z"]+10]
    y,z=rep["bolt"]["y"],rep["bolt"]["z"]; best("bolt_wrist_53",b53,np.array([pr[:,0].min(),y,z]),np.array([pr[:,0].max(),y,z]))
    for nm,b in (("02_bolt_53mm_print_2",b53),("03_bolt_80mm_print_1",b80)):
        q=b.copy(); c=q.bounds.mean(0); q.apply_translation([-c[0],-c[1],-q.bounds[0,2]]); q.export(f"{OUT}/{nm}.stl")
    json.dump(log,open(f"{OUT}/bolts_report.json","w"),indent=1); print(log); return out
if __name__=="__main__": build()
