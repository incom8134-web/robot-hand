"""Prototype C - geometry shared by the 2+2+1 plate, the tendon paths and the assembly."""
import sys,numpy as np
sys.path.insert(0,'/root/work/v2'); import params as P
G=P.L221; TN=P.TENDON
ribs=[(r*(G["POCKET_Z"]+G["RIB"]), r*(G["POCKET_Z"]+G["RIB"])+G["RIB"]) for r in range(4)]
rows=[(ribs[r][1],ribs[r+1][0]) for r in range(3)]
def pocket(k):
    r,s=P.SERVOS221[k]; a,b=rows[r]; xc=s*G["XC"]; return xc-G["POCKET_X"]/2,xc+G["POCKET_X"]/2,a,b
def shaft(k):
    r,s=P.SERVOS221[k]; a,b=rows[r]; return np.array([s*G["XC"], b-0.5-G["SHAFT_FROM_END"]])      # (x,z)
# every line: (servo, which side of its drum, lane x, lane y, index of the first rib that guides it or None if it runs straight)
A,B=G["YA"],G["YB"]; r=TN["GROOVE_R"]+TN["LINE_D"]/2; SX=G["SIDE_X"]; CY=G["CENTRE_Y"]
# (servo, side of its drum, lane x, lane y, first rib that guides it (None = runs straight), exit point on top of the deck)
# Lanes at Y 49 come down to about Y 46.5 inside the last rib + deck, because the shell narrows toward the wrist.
LINES=[(0,"outer",-SX,A,1,(-SX,A)),            (0,"inner",0.0,CY[2],1,(-2.5,46.8)),
       (1,"outer", SX,A,1,( SX,A)),            (1,"inner",0.0,CY[1],1,(0.0,CY[1])),
       (2,"outer",-G["XC"]-r,A,None,(-G["XC"]-r,A)), (2,"inner",-G["XC"]+r,B,None,(-5.5,46.6)),
       (3,"outer", SX,B,2,(24.5,46.6)),        (3,"inner",0.0,CY[0],2,(0.0,CY[0])),
       (4,"outer", G["XC"]+r,B,None,(21.0,46.4)), (4,"inner",G["XC"]-r,A,None,(G["XC"]-r,A))]
GROOVE={(0,"outer"):A,(0,"inner"):B,(1,"outer"):A,(1,"inner"):B,(2,"outer"):A,(2,"inner"):B,(3,"outer"):B,(3,"inner"):A,(4,"outer"):B,(4,"inner"):A}
