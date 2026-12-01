"""HAEBOT Prototype C - shared parameters. Units mm. Frame: X across arm, Y up, Z elbow->wrist."""
SERVO   = dict(L=45.2, W=24.7, H=35.0)      # Feetech STS3215, published
FIT     = dict(x=1.0, z=0.8, y=0.6)          # clearance around the servo body
POCKET  = dict(X=SERVO["L"]+FIT["x"], Z=SERVO["W"]+FIT["z"], Y=SERVO["H"]+FIT["y"])  # 46.2 x 25.5 x 35.6
NS      = 5
RIB     = 4.5
PITCH   = POCKET["Z"] + RIB                  # 30.0
FLOOR   = 4.0
WALL    = 3.5                                # back wall / clamp bar thickness
LIP     = 1.2                                # retaining lip overhang at the pocket top
DRUM    = dict(OD=24.0, T=10.0, HUB_D=18.0, HUB_T=1.5, GROOVE_W=3.0, GROOVE_D=2.5)
PLATE_X = POCKET["X"]/2 + WALL               # 26.6 -> half width of the spine
Y_FLOOR = 0.0
Y_SERVO = FLOOR                              # 4.0  servo underside
Y_TOP   = Y_SERVO + POCKET["Y"]              # 39.6 servo top face
Y_LIP   = Y_TOP + LIP                        # 40.8
Y_RIB   = Y_TOP + DRUM["T"] + 2.0            # 51.6 rib height, guards the drums
Z0      = 0.0
PLATE_Z = NS*PITCH + RIB                     # 154.5
FLANGE_T = 6.0                               # elbow mounting flange thickness
GUIDE_T  = 7.0                               # tendon guide block at the wrist end
# base
BASE = dict(X=240.0, Y=160.0, H=65.0, WALL=3.0, FLOOR=4.0, CHAMFER=8.0, LID=4.0)
PSU  = dict(X=210.0, Y=110.0, Z=30.0)        # MeanWell LRS-350-12 envelope from the STEP
CTRL = dict(X=100.0, Y=60.0, Z=21.6)         # controller envelope from the STEP
P1S  = 256.0                                 # Bambu P1S build volume

# --- v2 base: no SMPS, external DC adapter, PCB only (user decision 2026-12-01) ---
BASE2 = dict(X=170.0, Y=115.0, H=42.0, WALL=3.0, FLOOR=10.0, CORNER=12.0, EDGE=3.0, LID=4.0, PAD=3.0)
BALLAST = dict(X=130.0, Y=78.0, Z=6.0)     # recess in the underside for a steel plate, ~490 g
STANDOFF = 6.0                              # PCB sits this high off the floor
DCJACK_D = 8.0                              # panel-mount barrel jack - SET TO YOUR PART
VENT2_D  = 4.0

# --- v3 base: smaller footprint + height (user request 2026-12-01) ---
BASE3 = dict(X=132.0, Y=92.0, H=35.0, WALL=3.0, FLOOR=8.0, CORNER=10.0, EDGE=3.0, LID=4.0, PAD=2.0)
BALLAST3 = dict(X=100.0, Y=62.0, Z=5.0)   # recess in the underside, ~245 g of steel
STANDOFF3 = 4.0
BOLTDOWN = 5.5                            # thru-holes so the base can be screwed to the bench

# --- v4 base: lowest box the 21.6 mm board envelope allows (user request 2026-12-01) ---
BASE4 = dict(X=132.0, Y=92.0, H=29.0, WALL=3.0, FLOOR=3.0, CORNER=10.0, EDGE=3.0, LID=4.0, PAD=2.0)
STANDOFF4 = 3.0                           # no ballast recess: the base MUST be bolted down

# --- wrist block (2026-12-01): joins the hand's two wrist prongs to the forearm ---
WRIST = dict(COLLAR=4.0, PLUG=11.0, FIT=0.4, CHEEK=6.0, TONGUE_H=16.3, BOLT_D=8.4, SCREW_Z=-5.5)

# --- wrist cuff (2026-12-01, replaces the first wrist block): smooth one-piece transition forearm -> hand ---
CUFF = dict(Z_CUT=166.0, WALL=3.0, DECK=6.0, SPIGOT=4.0, FIT=0.4, CHEEK=6.0, CHEEK_H=16.3, BOLT_D=8.4,
            TENDON_D=2.4, ROW=8.0, PITCH=3.8, SCREWS=((-3.0,25.0),(10.5,25.0)))

# --- tendon system (2026-12-01), InMoov principle: two lines per servo on a two-groove drum,
#     every line led through guide holes ("lanes") clear of the other drums ---
TENDON = dict(DRUM_X=12.6, GROOVE_R=9.5, GROOVE_W=2.6, YA=43.4, YB=47.0,      # A = extend (back of hand), B = flex (palm)
              LANE_X0=-2.5, LANE_PITCH=-3.5, EYE_D=2.2, LINE_D=0.8,
              FINGER=("thumb","index","middle","ring","pinky"))                # servo 0 (elbow end) .. servo 4 (wrist end)
# lane of servo k: the servo nearest the wrist takes the lane nearest the drums, so a line never crosses a lane in use
LANE = lambda k: TENDON["LANE_X0"]+(NS-1-k)*TENDON["LANE_PITCH"]

# --- servo layout 2 + 2 + 1 (2026-12-01, replaces the single row). Long side of the servo along the arm,
#     two side by side, horn end toward the wrist. Outer shell unchanged. ---
L221 = dict(Y_SERVO=6.0, POCKET_X=25.5, POCKET_Z=46.2, POCKET_Y=35.6, MID=3.0, SIDE=2.5, FLOOR=6.0, SHAFT_FROM_END=10.2,
            NROW=3, EYE_D=1.8, CENTRE_Y=(43.6,46.2,48.8), SIDE_X=27.5)
L221["XC"]   = L221["POCKET_X"]/2+L221["MID"]/2                        # 14.25 pocket centre
L221["HALF"] = L221["XC"]+L221["POCKET_X"]/2+L221["SIDE"]             # 29.5 plate half width (clamp bars outside pockets)
L221["RIB"]  = (PLATE_Z-3*L221["POCKET_Z"])/4.0
L221["Y_TOP"]= L221["Y_SERVO"]+L221["POCKET_Y"]                        # 41.6 horn face
L221["YA"]   = L221["Y_TOP"]+3.8; L221["YB"]=L221["Y_TOP"]+7.4         # groove levels
# servo index -> (row, side): side -1 left, +1 right
SERVOS221 = ((0,-1),(0,1),(1,-1),(1,1),(2,1))
