"""Prototype C - tendon paths for the 2 + 2 + 1 layout. InMoov principle: each servo drives one finger with
two lines wound opposite ways on a two-groove drum; both leave toward the wrist, one from each side of the drum."""
import sys,itertools,numpy as np,trimesh
sys.path.insert(0,'/root/work/v2'); import params as P
from layout221 import G,ribs,shaft,LINES,GROOVE
TN=P.TENDON; FING=("thumb","index","middle","ring","pinky")
def tangent(E,C,r,side):
    """tangent point on circle (C,r) for a line arriving at E; side = sign of (tangent x - C x)"""
    d=C-E; L=np.linalg.norm(d); a=np.arctan2(d[1],d[0]); b=np.arcsin(min(1,r/L)); c=[]
    for s in (1,-1):
        ang=a+s*b; u=np.array([np.cos(ang),np.sin(ang)]); c.append(E+u*np.sqrt(max(L*L-r*r,0)))
    return max(c,key=lambda p:side*(p[0]-C[0]))
def segdist(p1,q1,p2,q2,n=40):
    best=1e9; d=q2-p2
    for t in np.linspace(0,1,n):
        a=p1+(q1-p1)*t; u=np.clip(((a-p2)@d)/(d@d),0,1); best=min(best,float(np.linalg.norm(a-(p2+d*u))))
    return best
def forearm_part():
    """per line: points from the drum to the top of the plate deck"""
    out={}; zdeck=P.PLATE_Z+P.GUIDE_T; r=TN["GROOVE_R"]+TN["LINE_D"]/2
    for (k,side,lx,ly,first,(ex,ey)) in LINES:
        C=shaft(k); sgn=(1 if C[0]>0 else -1)*(1 if side=="outer" else -1); yg=GROOVE[(k,side)]; zl=ribs[3][0]; end=[np.array([lx,ly,zl]),np.array([ex,ey,zdeck])]
        if first is None: pts=[np.array([C[0]+sgn*r,yg,C[1]])]+end
        else:
            ze=ribs[first][0]; tp=tangent(np.array([lx,ze]),C,r,sgn); pts=[np.array([tp[0],yg,tp[1]]),np.array([lx,ly,ze])]+end
        out[(k,side)]=pts
    return out
SERVO_FINGER={0:"thumb",2:"index",3:"middle",4:"ring",1:"pinky"}
def paths(xm,by,ztop,deck_t,cuff_row,cuff_pitch):
    """full paths. In each cuff row the five holes are taken in the same left-to-right order as the lines arrive,
    so no two lines of a row cross; which side of each drum is the flex line is chosen for the largest gap."""
    fp=forearm_part(); best=None
    for bits in range(32):
        rows={True:[],False:[]}
        for k in range(5):
            for side in ("outer","inner"): rows[((bits>>k)&1)==(side=="outer")].append((k,side))
        segs={}
        for flex,lst in rows.items():
            lst=sorted(lst,key=lambda ks:fp[ks][-1][0])
            for i,ks in enumerate(lst): segs[ks]=(flex,np.array([xm+(i-2)*cuff_pitch,by+(cuff_row if flex else -cuff_row),ztop-deck_t]))
        keys=list(segs); dmin=min(segdist(fp[a][-1],segs[a][1],fp[b][-1],segs[b][1],16) for i,a in enumerate(keys) for b in keys[i+1:])
        if best is None or dmin>best[0]: best=(dmin,segs)
    dmin,segs=best; out={}
    for (k,side),(flex,end) in segs.items():
        out[f"tendon_{SERVO_FINGER[k]}_{'flex' if flex else 'extend'}"]=dict(servo=k,side=side,pts=fp[(k,side)]+[end,end+np.array([0,0,deck_t+2.0])])
    return out,dict(min_gap_in_cuff_mm=round(dmin-TN["LINE_D"],2),servo_to_finger=SERVO_FINGER)
def tubes(pts,r):
    return trimesh.util.concatenate([trimesh.creation.cylinder(radius=r,segment=[a,b],sections=8) for a,b in zip(pts[:-1],pts[1:]) if np.linalg.norm(b-a)>1e-6])
