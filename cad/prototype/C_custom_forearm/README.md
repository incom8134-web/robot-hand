# Prototype C — custom forearm, five STS3215 inline, rectangular base

Five Feetech **ST-3215-C018** servos lie across a purpose-built forearm on one ladder-frame
servo plate, under a two-half cosmetic shell, on a small rounded base holding only the
100 × 60 controller. Power is an external DC adapter — there is no mains supply inside. The classic InMoov 18939 right hand sits on top with
the InMoov engraving removed. No branding on the hand — the Jinie icon is on the base lid only.

Overall 186 × 92 × 450 mm (the hand is wider than the 132 × 92 base). Nothing has been printed.

---

## Departure from AGENTS.md rule 1 — read this

`AGENTS.md` §2 rule 1 says *"only modify the original InMoov files — no from-scratch designs.
Keep the InMoov look."* **Prototype C breaks that rule.** The forearm shells, servo plate,
clamp bar, drum and base are new parametric parts, not modified InMoov geometry.

This was the user's explicit direction on 2026-11-30 after measurement showed the classic
InMoov forearm cannot take five STS3215 in one section. The hand is still the stock classic
18939 hand apart from the branding swap. If rule 1 is to stand, Prototype C should be
reclassified rather than silently kept — that is a user decision.

## Why the layout changed from Prototype B

Measured against the assembled classic shells (`robpart4V4` + `robpart5V4`, mating offset
−48.0 mm found by closing the stepped lap joint):

| bank | z range | usable prismatic cross-section |
|---|---|---|
| elbow | 9 – 55 mm | 4,042 mm² |
| wrist | 57 – 103 mm | 4,493 mm² |

One STS3215 standing shaft-up needs 25.5 × 35.6 mm plus horn headroom. Three abreast misses
by about 0.5 mm on the bodies alone, and `robpart5V4`'s three longitudinal ribs (X ≈ −30, +1,
+27, hanging to Y ≈ 0) take the horn space. Tilting the outer servos 10–30° and dropping the
centre one was tried and does not recover it. InMoov's own 3-low-plus-2-above stack needs
about 71 mm of height against roughly 60 mm available.

The STS3215 is 24.7 mm wide against the 20.1 mm servo InMoov was laid out around. That 4.6 mm
is the whole problem.

## Servo plate

The STS3215 has no mounting ears and Feetech does not publish its screw-hole pattern, so
**nothing here depends on those holes.**

- Five pockets at 30.0 mm pitch, each 46.2 × 25.5 × 35.6 mm (body 45.2 × 24.7 × 35 plus fit
  clearance of 1.0 / 0.8 / 0.6 mm).
- Transverse ribs 4.5 mm thick carry the tendon reaction; windowed to save material.
- **Servos slide in along X**, not down from the top. Retaining lips 1.2 mm deep at the rib
  tops hold them down.
- `11_clamp_bar` closes the open side and locks all five axially — one M3 self-tapping screw
  per rib into 2.5 mm pilot holes, counterbored in the bar.
- The +X side is open above the servo top so the drum can overhang. **Fit every servo with
  its output shaft toward the clamp-bar side.** All five tendons then leave on the same side.
- Cable windows in the back wall, one per pocket; tendon guide block at the wrist end with
  ten Ø2.6 holes in two rows of five.
- Elbow flange, four M4 at X ±19, Y centre ±16, matching the base lid.

## Base — revised 2026-12-01, no SMPS, low box

Power comes from an **external DC adapter** through a panel-mount jack; no mains enters the
product.

**132 × 92 × 33 mm body, 35 mm at the arm pad** (third revision the same day: 41 mm, before
that 170 × 115 × 49, and 240 × 160 × 72 with the SMPS).

Height stack: 3 floor + 3 standoff + **21.6 board envelope** + 1.4 clearance + 4 lid. Only the
board is left to cut. 21.6 mm is the controller envelope taken from Prototype B's STEP, not a
measured board: every millimetre the real board's tallest part is under that comes straight
off `H` in `BASE4` (params). Footprint is likewise set by the 100 × 60 board.

- `20_base_pan` — four M3 standoffs, four lid posts, Ø4 side vents, rear panel opening, and
  **two Ø5.5 bolt-down holes** at X ±58.
- `22_rear_panel` — Ø8.0 DC jack hole and a 14 × 11 USB/cable slot. Redrill for the parts
  you actually buy.
- `21_base_lid` — arm mount pad (four M4 at X ±19, Y ±16, unchanged), Ø18 cable
  pass-through, Jinie icon 16 mm wide. The M4 nuts sit under the lid, above the board: keep
  tall components away from X ±19, Y ±16.

### The base must be bolted down

To get the height down the ballast recess is gone. The whole arm is about 1.1 kg with its
centre of mass 147 mm up, on a 92 mm deep foot: it tips at **17°** on the short axis (41 mm
box with ballast: 21°; 170 × 115 box: 29°). That is not a free-standing object. Screw it to
the bench or to a larger plate through the two M5 holes.

### Current and the jack

Size the adapter from the servo stall current: five STS3215 at 12 V, 5 A is realistic for
finger loads and 10 A is comfortable. A 5.5 × 2.1 mm barrel jack is only good for about 5 A,
so above that the jack becomes the weak point — fit a larger connector in the rear panel.
With DC in and USB for data there are two ground paths; tie them at one point.

## Verification (digital only, nothing printed)

Boolean interference, all against each other:

| pair | mm³ |
|---|---|
| shells vs servo plate | 0.000 |
| shells vs clamp bar | 0.000 |
| shells vs five servo bodies | 0.000 |
| shells vs drums, shaft swept X 0…18 | 0.409 |
| servo plate vs servo bodies | 0.000 |
| servo plate vs drums | 0.000 |
| shell left vs shell right | 0.625 (coincident lap face, not interference) |

Every part fits the Bambu P1S 256 mm envelope in one piece. Total about 445 cm³ solid.

## Wrist joint — added 2026-12-01

Before this the hand only rested on top of the forearm; nothing held it. New part
**`print/2_forearm/16_wrist_block.stl`** (10.5 cm³) joins them:

- **Plug** fills the opening at the top of the two forearm shells. It is wider at the bottom
  than the opening, so once the shell halves are closed around it, it cannot pull out
  (1 mm of lift already collides with the shells). Four M3 × 16 screws, two per shell half,
  go through new counterbored holes in `12_`/`13_forearm_shell` into pilot holes in the plug.
  **The two shells have changed — reprint them if already printed, or drill the four holes.**
- **Collar** sits on the shell rim; the hand's two wrist prongs stand on it.
- **Two cheeks** go up inside the prongs. One **M8 bolt, about 60 mm, with a nut** passes
  through prong, cheek, cheek, prong on the hand's own Ø8 wrist hole. The middle is left
  open (19 mm wide) so the five tendons pass around the bolt into the hand.
- **Lock:** the prong tips are round, so a bolt alone would let the hand nod. The underside
  of the wrist body between the prongs is flat, 16.5 mm above the tips; the two cheeks are
  flat-topped 0.2 mm below it, on both sides of the bolt. Rocking the hand on the bolt in
  the model collides from about ±2° either way; tightening the M8 nut clamps out the rest.

To seat it, the hand moved 4 mm up and is now centred on the forearm top
(it used to hang 13 mm off the back). Overall height 450 mm.

Checked (`reports/..._C_report_wrist.json`): block against shells, plate, servos, wrist,
hand cover and the whole hand, all 0.0 mm³; M8 bolt against the block 0.0 mm³.
**Not checked:** strength. The joint is PLA carrying the whole hand; the bolt hole in the
prongs is an exact Ø8.0, run an 8 mm drill through it. Print the block plug-down with
support under the collar.

## Hand — rebuilt on its real hinges, 2026-12-01

Until now the thumb, fingers and finger covers in the assembly were stacked at rough positions
copied from Prototype B. They floated off their hinges and the covers sat beside the fingers.
That is replaced. `scripts/..._C_build_hand_real.py` places every piece from measured holes:

- **Hand cover** — `topsurface6` on the back of the hand, on `WristlargeV4`'s three screw
  holes (0.10 mm residual). Ring and pinky wrist pieces under its two segments, on the Ø8
  diagonal bore.
- **Fingers** — each is six pieces glued bed face to bed face in pairs: fork 5 + fork 4,
  tongue 3 + fork 2, tongue 1 + tip 0. Knuckle forks sit on the lugs (index and middle on
  `WristlargeV4`, ring and pinky on the two `WristsmallV4` pieces). Each joint's opening side
  was found by sweeping it: 0 mm³ toward the palm, blocked toward the back.
- **Finger covers** — on the back of the first phalanx, matched by length
  (38.7 middle, 36.7 index, 35.1 ring, 33.4 pinky).
- **Thumb** — base on the Ø8 bolt in the wrist's 33 mm fork; tongue piece glued onto the
  base's side wall, the two matching windows centred; then fork 0 + fork 1, tongue 5 + tip 4.
  It points out sideways and forward and curls toward the palm.

Checked: fingers, thumb, wrist, hand cover and forearm against each other, all 0.0 mm³
(joint clearances up to 0.6 mm³, thumb tongue joint 2.8 mm³).
Whole thumb swept on its bolt: clear from 0° to 45° toward the palm, 15 mm³ at 60°,
51 mm³ at 75°, hard stop by 90°; the hand cover stops it going backward.
See `images/..._C_img_12_hand_on_real_hinges.png` and `reports/..._C_report_thumb.json`.

**Inferred, not measured:** which end of each finger cover faces the knuckle (chosen by
deepest seating); rotation of the fingertip domes about their own axis. **Not placed:** the
thumb cover (`coverfinger1`, largest body). **Not checked:** tendon paths.
An earlier thumb note had the base the wrong way round on the bolt; this section replaces it.

## Palm

`01_palm_top_clean.stl` is `topsurface6` with the InMoov engraving removed. The removal lifts
1,158 existing upper-surface vertices to a morphologically closed version of the measured
dome (max lift 2.23 mm) with a 7 mm feathered margin. No patch mesh is added, so there is no
seam and no rectangular witness mark, and the part's extents are unchanged at
94.84 × 108.33 × 13.73 mm. Nothing is engraved in its place.

## Still to do — not done in this pass

1. **Forearm-to-palm blend.** The shells taper to the exact InMoov upper-forearm top rim
   (68.3 × 28.0 mm, extracted from `robpart2V4`/`robpart3V4`) so `WristlargeV4` seats on it,
   but the transition has not been smoothed and the **wrist bolt pattern is not replicated**.
   Measure the hole centres on a printed wrist and they can be added.
2. **Tendon routing.** The five drums sit in a line at the same X and height, so a tendon from
   an elbow-end servo runs tangent to the drums in front of it and would rub on a rotating
   surface. The fix is to turn each tendon outboard into the ~4 mm gap between the plate and
   the shell immediately after it leaves the drum. Guide eyelets are **not yet modelled.**
   This determines the plate layout — resolve before printing `10_servo_plate`.

## Physical / TBD

- 25T spline fit — print `15_fit_test_spline_coupon` and try it on a real servo before
  printing five drums. Tight: scale XY 100.5–101 %. Loose: 99.5 %.
- Servo retaining screw size — the drum counterbore takes M2.5 or M3; check what shipped.
- Controller PCB hole pattern — standoffs are at ±44 / ±24 as an assumption. **TBD.**
- IEC and rocker cutouts against the bought parts.
- Servo bus IDs — set and label before assembly; the servos are unreachable once the shells
  are on.
- Mains wiring by a qualified person; set the PSU input selector correctly.

## Print notes

PLA or PETG, 0.2 mm layers, 3 perimeters, 20 % infill. Give `10_servo_plate` 4 perimeters and
30 % — it carries all the tendon load. Drums and the spline coupon at 0.12 mm with 5
perimeters. Shells print split-face down with no supports. The shell lap joint has zero
nominal clearance on its curved face; if your printer runs large use −0.05 mm horizontal
expansion on the two halves.
