"""Prototype C - tendon paths. InMoov principle: each servo drives one finger with two lines
(flex + extend) wound opposite ways on one drum; each line is led through its own guide holes."""
import sys,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
TN=P.TENDON
def tangents(E,C,r):
    """the two tangent points on circle (C,r) seen from point E, in the X-Z plane"""
    d=C-E; L=np.linalg.norm(d); a=np.arctan2(d[1],d[0]); b=np.arcsin(r/L); out=[]
    for s in (1,-1):
        ang=a+s*b; u=np.array([np.cos(ang),np.sin(ang)]); out.append(E+u*np.sqrt(L*L-r*r))
    return out
def paths(xm,by,ztop,deck_t,cuff_row,cuff_pitch):
    """returns {name: [3D points]} in the forearm frame, from the drum to the top of the wrist cuff"""
    out={}; zdeck=P.PLATE_Z+P.GUIDE_T
    for k in range(P.NS):
        zc=k*P.PITCH+P.RIB+P.POCKET["Z"]/2; C=np.array([TN["DRUM_X"],zc]); xl=P.LANE(k); ze=(k+1)*P.PITCH
        E=np.array([xl,ze]); t=sorted(tangents(E,C,TN["GROOVE_R"]+TN["LINE_D"]/2),key=lambda p:p[0])   # near side first
        xc=xm+(k-2)*cuff_pitch
        for nm,y,tp,yc in (("flex",TN["YB"],t[0],by+cuff_row),("extend",TN["YA"],t[1],by-cuff_row)):
            out[f"tendon_{TN['FINGER'][k]}_{nm}"]=[np.array([tp[0],y,tp[1]]),np.array([xl,y,ze]),np.array([xl,y,zdeck]),
                                                    np.array([xc,yc,ztop-deck_t]),np.array([xc,yc,ztop+2.0])]
    return out
def tubes(pts,r):
    return trimesh.util.concatenate([trimesh.creation.cylinder(radius=r,segment=[a,b],sections=8) for a,b in zip(pts[:-1],pts[1:]) if np.linalg.norm(b-a)>1e-6])
