# Robot Hand: design

The current design, as it stands on 2026-12-02. This replaces the earlier dated engineering diary. What
changed along the way is in the table below, and the old versions are in git history.

**Status: designed and checked in the model only. Nothing has been printed, assembled or tested.** The
control software is the one part that has run (see [Control software](#control-software)).

## What it is

An educational five-finger robot hand for physical-AI and Python classes.

- Five Feetech **ST-3215-C018** (STS3215, 12 V) smart servos, one per finger, lie in a purpose-built
  forearm on one servo plate under a two-half cosmetic shell.
- Each finger is pulled by two tendons (one closes, one opens) from a two-groove drum on its servo.
- The hand, fingers and thumb come from a third-party open hand design (credited in
  [LICENSE.md](../LICENSE.md)). The forearm, wrist cuff, base, electronics and software are ours.
- The back-of-hand cover carries the Robot Hand logo, engraved 0.6 mm deep.
- A small rounded base holds only the 100 × 60 mm controller board. Power is an external 12 V DC adapter.
- Overall 186 × 92 × 450 mm (the hand is wider than the 132 × 92 base). About 1.1 kg. The centre of mass
  is 147 mm up.

## What changed from the original plan

| Was | Is now | Why |
|---|---|---|
| Servos in the stock hand's own forearm servo bed | Our own forearm: servo plate, two shells, drum | The STS3215 is 24.7 mm wide against the 20.1 mm servo that bed was made for. Three do not fit side by side. It also has no mounting ears. |
| Five servos in one row | **2 + 2 + 1**: two at the elbow end, two in the middle, one at the wrist end | A single row sent tendons over the drums ahead of it, with bends up to 80°. Now at most 22° leaving a drum. |
| One groove per drum | **Two grooves**: one line closes the finger, one opens it | Tendons run the way the original hand does. |
| Hand rested on the forearm, pointed neck | **Smooth wrist cuff**, two M3 into the plate, one M8 bolt through the hand | Something has to hold the hand, and the neck was pointed. |
| Base 240 × 160 × 72 mm with a mains supply and ballast | Base **132 × 92 × 33 mm** (35 at the arm pad), external DC adapter, no ballast | No mains inside the product. The box got smaller in steps: 240 × 160 × 72, 170 × 115 × 49, 41 mm high, then 33 mm. |
| Palm cover with the original engraving | Engraving removed, **Robot Hand logo engraved** | Our own mark on the hand. |
| Controller: Raspberry Pi 5 board with MG996R servos and a stepper base (earlier concept) | **Current board**: custom ATmega328PB board, one servo bus, five STS3215; the PC runs the tracking | Version 1 was never built. See [electronics](../electronics/README.md). |
| No control software | Python controller and browser panel in [`software/`](../software/) | Simulated hand now. Webcam tracking tested. The real hand is not connected yet. |
| Third-party CAD files published in this repository | Not published; kept locally | See [LICENSE.md](../LICENSE.md). |

## Servo plate and layout

- The STS3215 has no mounting ears and Feetech does not publish its screw-hole pattern, so **nothing
  depends on those holes**. Each servo sits in a pocket 46.2 × 25.5 × 35.6 mm (body 45.2 × 24.7 × 35 mm
  plus 1.0 / 0.8 / 0.6 mm clearance).
- Inside the shell is 64 mm wide over the servo height (62 mm at the elbow end). Two pockets (25.5 each),
  a 3 mm centre wall and two 2.5 mm clamp bars need 59 mm. Three abreast would need about 76 mm.
- Each servo slides in from its outer side under two hold-down lips and is closed by a clamp bar
  (`11_clamp_bar_left`, `11_clamp_bar_right`), one M3 self-tapping screw per rib.
- **Fit every servo with its output shaft toward the clamp-bar side**, horn end toward the wrist.
- Cable windows in the back wall. Elbow flange: four M4 at X ±19, Y ±16, matching the base lid.
- Which servo drives which finger: elbow-left thumb, elbow-right pinky, middle-left index, middle-right
  middle, wrist-end ring.

## Tendons

- Ten lines, two per finger. A drum's two lines leave from its two sides, both toward the wrist.
- Lines from the elbow-end servos step sideways about 3.5 mm into lanes that pass the next drums: outside
  them at X ±27.5, and three lanes in the 4.5 mm gap between the two columns. Guide holes are Ø1.8 mm
  (the centre lanes are too close together for Ø2.2 PTFE liners).
- Ten holes in the plate deck, ten in the wrist cuff, two rows of five. Closing lines go to the palm-side
  row, opening lines to the back row, in the order they arrive, so no two lines of a row cross.
- Drum groove radius 9.9 mm to the line centre: 31 mm of line per half turn. Each groove has a slot and a
  Ø1.5 mm hole to the top face for the knot, and an M2 pilot beside it for a clamp screw.
- There is no spring tensioner. Tension is set at the drum knot and by re-zeroing the servo.

## Wrist cuff

`16_wrist_cuff` (41.6 cm³, 69 × 50 × 54 mm) starts flush on the shell outline and narrows in one curve to
the hand. A 4 mm spigot drops inside the shells and a cross-bar is held by 2 × M3 × 12 into pilot holes in
the plate deck, reached through two Ø6.5 mm holes in the cuff top. Two cheeks stand inside the hand's two
wrist prongs, and one **M8 × 60 bolt and nut** goes through prong, cheek, cheek, prong. The cheeks are
flat-topped 0.2 mm under the wrist body so the hand cannot nod. Print the cuff spigot down with supports
inside.

## Base

- `20_base_pan`: one solid body. Four M3 standoffs, four lid posts, Ø4 side vents, two Ø5.5 bolt-down
  holes at X ±58, a Ø8.0 DC jack hole and a 14 × 11 mm USB/cable slot in the rear wall.
- `21_base_lid`: arm mount pad (four M4), Ø18 cable pass-through, 56.8 × 50.8 seat 1.8 deep for the arm
  flange, the Jinie icon 16 mm wide. The M4 nuts sit above the board: keep tall parts away from X ±19, Y ±16.
- Height stack: 3 floor + 3 standoff + 21.6 board envelope + 1.4 clearance + 4 lid. The 21.6 mm is the
  controller envelope from an earlier model, **not a measured board**.
- **The base must be bolted down.** The arm tips over at 17° on the short axis. Screw it to the bench or a
  larger plate through the two M5 holes.
- Size the adapter from the servo stall current: five STS3215 at 12 V, 5 A is realistic for finger loads and
  10 A is comfortable. A 5.5 × 2.1 mm barrel jack is good for about 5 A, so above that fit a larger
  connector. DC in and USB give two ground paths: tie them at one point.

## Hand

The hand parts are not in this repository (see [LICENSE.md](../LICENSE.md)). How they are placed in the
model:

- Every piece is placed from measured holes. The back-of-hand cover sits on the large wrist part's three
  screw holes. Finger covers go on the back of the first segment of each finger, round end toward the
  fingertip.
- The thumb sits in the wrist's 33 mm fork on its hinge bolt and points out sideways and forward. It is
  clear from 0° to 45° toward the palm, collides by 15 mm³ at 60° and 51 mm³ at 75°, and has a hard stop by
  90°.
- The thumb cover lies flat on the back of the hand beside the main cover, with one screw into the thumb base.
- Printed bolts: a 53 mm bolt for the thumb hinge, a second 53 mm bolt (or a metal M8 × 60 bolt and nut,
  stronger) through the wrist, and an 80 mm bolt for the ring and pinky hinge.

## Electronics (version 2)

Python, OpenCV and MediaPipe run on the PC. Only a few finger values travel over one USB cable to a custom
ATmega328PB board, which turns them into servo commands on one half-duplex TTL bus for the five servos
(IDs 1 to 5). A 12 V DC jack feeds the servos. Details, open points and the wiring diagrams are in
[`electronics/`](../electronics/README.md). Firmware notes are in [`firmware/`](../firmware/README.md).

## Control software

[`software/`](../software/README.md): a Python (FastAPI) controller running a 50 Hz loop and a browser panel
with the 3D hand, finger bars and a camera view. It runs with a simulated hand. Camera tracking was tested
with a webcam on 2026-12-02 and works. The real hand is not connected: the board protocol is not decided.

## Checks done in the model

All against each other, in the final 2 + 2 + 1 layout:

| Checked | Result |
|---|---|
| Servo plate, clamp bars, servos, drums, shells, wrist cuff, base lid | 0.0 mm³ interference |
| Ten tendon lines against all parts | 0.0 mm³, at least 1.2 mm apart |
| Wrist cuff against shells, plate, clamp bars, servos, drums, wrist, hand cover, hand | 0.0 mm³ |
| Fingers, thumb, wrist, hand cover, forearm against each other | 0.0 mm³ (joint clearances up to 0.6 mm³, thumb tongue joint 2.8 mm³) |
| Every part fits a 256 mm print bed in one piece | Yes. About 465 cm³ solid in total |

These numbers come from the generator scripts in `cad/scripts/`. The raw result files are not kept in the
repository (they are generated).

## Weak points, not tested

1. **Servo plugs.** The STS3215 has its two connectors on the bottom face. About 8 mm is left between servo
   and shell for the plug and the bend of the wire, and only about 6 mm under the wrist-end servo, where the
   shell narrows. This is an estimate from the Feetech model. Check it with a real servo and cable before
   printing the plate.
2. **Wrist cuff.** Held by two M3 screws in 6.5 mm of PLA plus the spigot. Fine for moving fingers. Do not
   lift the arm by the hand. If it works loose, use heat-set inserts in the plate.
3. **Tendon wear.** The opening lines turn 37 to 48° where they leave the plate deck toward the cuff. Fit
   PTFE liners in the first guide holes if the bare PLA wears.
4. **Outer tendon lanes** sit in thin ears on the ribs, about 0.7 mm of wall at the wrist-end rib.
5. **Thumb cover.** It overlaps the thumb tongue piece by 114 mm³ in the model. Check against printed parts.
6. **Tendon paths inside the hand** are the original hand's own and are not modelled.
7. **Travel.** 31 mm of line per half turn has not been compared with real finger travel.

## To decide or measure

- Print the `15_fit_test_spline_coupon` and try it on a real servo before printing five drums. Tight: scale
  XY 100.5 to 101 %. Loose: 99.5 %.
- Servo retaining screw size (the drum counterbore takes M2.5 or M3). Check what shipped.
- Controller board hole pattern: standoffs are at ±44 / ±24 mm as an assumption. Measure the real board.
- DC jack and USB cut-outs against the parts you buy. They cannot be changed by reprinting a small panel.
- Servo bus IDs: set and label them before assembly. The servos are unreachable once the shells are on.
- Print settings are not decided. Suggested start: PLA or PETG, 0.2 mm layers, 3 perimeters, 20 % infill;
  the servo plate at 4 perimeters and 30 %, drums and the coupon at 0.12 mm with 5 perimeters. If your
  printer runs large, use −0.05 mm horizontal expansion on the two shell halves (zero nominal clearance on
  the lap joint).
