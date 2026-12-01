> **Engineering notes for the current design.** Moved here from `cad/prototype/C_custom_forearm/README.md` when the repository was reorganised on 2026-12-01. Part files are in `cad/stl/`, pictures in `assets/`, scripts and reports in `cad/scripts/` and `cad/reports/`. Entries are in the order the work was done, so later sections correct earlier ones.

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

- `20_base_pan` — **one solid body** (the separate rear panel is gone). Four M3 standoffs,
  four lid posts, Ø4 side vents, two Ø5.5 bolt-down holes at X ±58, and in the rear wall a
  Ø8.0 DC jack hole and a 14 × 11 USB/cable slot. **Check both against the jack and connector
  you actually buy before printing** — they can no longer be changed by reprinting a small panel.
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
so above that the jack becomes the weak point — fit a larger connector in the rear wall.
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

Every part fits the Bambu P1S 256 mm envelope in one piece. Total about 466 cm³ solid.

## Wrist — smooth cuff, 2026-12-01

The hand used to rest on the forearm with nothing holding it, and the top of the two shells
ended in a pointed neck. Both are fixed by one new part,
**`cad/stl/16_wrist_cuff.stl`** (41.6 cm³, 69 × 50 × 54 mm):

- The two shells are now **cut square 30 mm lower** (the pointed neck is gone). The cuff
  starts on exactly the shell outline, flush, and narrows in one smooth curve to the hand.
- **Fixing to the forearm:** a 4 mm spigot drops inside the shells, and a cross-bar is held
  by **2 × M3 × 12** screwed down into two new pilot holes in the top deck of
  `10_servo_plate`. You reach them with a driver through two Ø6.5 holes in the cuff top,
  before the hand goes on.
- **Tendon guide, as on the InMoov:** ten Ø2.4 holes in the cuff top, two rows of five,
  one row each side of the wrist bolt; the ten lines come up from the lane holes in the
  servo plate deck (see the tendon section).
- **Fixing the hand:** two cheeks stand inside the hand's two wrist prongs; one
  **M8 × 60 bolt + nut** goes through prong, cheek, cheek, prong on the hand's own wrist hole.
- **Lock:** the cheeks are flat-topped 0.2 mm under the flat underside of the wrist body,
  on both sides of the bolt, so the hand cannot nod. In the model, rocking it collides from
  1–2° either way; the M8 nut clamps out the rest.

**Changed parts — reprint if already printed:** `10_servo_plate` (two extra Ø2.5 pilot holes
in the top deck, nothing else), `12_` and `13_forearm_shell` (30 mm shorter).

Checked (`cad/reports/..._C_report_wrist.json`): cuff against shells, plate, clamp, servos,
drums, wrist, hand cover and the whole hand, all 0.0 mm³.
**Weak point, not tested:** the cuff is held to the forearm by two M3 screws in 6.5 mm of
PLA plus the spigot. Fine for moving fingers; do not lift the arm by the hand. If it works
loose, use heat-set inserts in the plate. Run an 8 mm drill through the prong holes.
Print the cuff as modelled (spigot down) with supports inside.

**Why not the InMoov servo bed and wrist:** the InMoov bed holds servos by their screw ears;
the STS3215 has no ears and is 24.7 mm wide against 20 mm, so three do not fit abreast in
that bed (measured earlier). The clamp-pocket plate does the same job for this servo. The
InMoov gear wrist in the video is its rotating-wrist kit, whose files are not in this
project; `robcap3V2` (the plain InMoov wrist cap) fits the InMoov shells, not this forearm.

## Thumb cover — corrected 2026-12-02

The thumb cover (largest body of `coverfinger1`) was drawn on the thumb's first segment, where
it stuck out like a fin. That was a guess and it was wrong. In the InMoov build video
(Xander DIY, 52:05 and 52:30) it lies **flat on the back of the hand, beside the hand cover**,
over the thumb mount, held by one screw.

It is now placed that way: bed face on the thumb base's bed face, which is level with the back
of the wrist part, its Ø2.5 countersunk hole on the Ø2.5 hole in the thumb base. The thumb is
drawn at its rest position again (straight out).

- Measured: the cover's screw hole and the thumb-base hole are both Ø2.5; the cover spans
  hand Z −6.3 … 0.0, the same side and level as the hand cover; 0.0 mm³ against the hand
  cover, wrist, thumb base, fingers and everything else, **except** the thumb's tongue piece.
- **Not resolved:** it overlaps the thumb tongue piece by 114 mm³. The tongue piece stands
  2.5 mm proud of the back plane where the cover lies, so either the tongue piece sits
  slightly differently on the base than I worked out, or the cover's angle about its screw
  is off (it was chosen as the angle that clears the hand cover and overlaps the thumb
  least; nothing on the parts fixes it). Check both against the printed parts.
- The tongue piece was also moved 0.65 mm so its edge is flush with the base's bed face.

## Servo layout 2 + 2 + 1 — 2026-12-01 (replaces the single row of five)

The five servos now stand two side by side, like the InMoov bed, instead of in one row:
two at the elbow end, two in the middle, one (right side) at the wrist end. Long side of each
servo along the arm, shaft up, horn end toward the wrist. **The outer shell is unchanged.**

- Measured first: the shell is 64 mm wide inside over the servo height (62 mm at the elbow
  end). Two pockets (25.5 each), a 3 mm centre wall and two 2.5 mm clamp bars need 59 mm.
  Three side by side would need about 76 mm and do not fit.
- `10_servo_plate` is new. Each servo slides in from its outer side under two hold-down lips
  and is closed by a clamp bar: `11_clamp_bar_left` and `11_clamp_bar_right` (the old single
  `11_clamp_bar` is gone). Plate and bars are trimmed to stay 0.8 mm inside the shell cavity.
- **Tendons run the InMoov way now:** the two lines of a drum leave from its two sides, both
  toward the wrist. Lines from the elbow-end servos step sideways by about 3.5 mm into lanes
  that pass the next drums: outside them at X ±27.5, and three lanes in the 4.5 mm gap
  between the two columns. Bend leaving a drum is at most 22° (it was 80° on the opening
  lines of the single-row layout). Lanes at Y 49 come down to Y 46.5 inside the last rib and
  deck because the shell narrows toward the wrist.
- Servo to finger: elbow-left thumb, elbow-right pinky, middle-left index, middle-right
  middle, wrist-end ring. In each row of the wrist cuff the five holes are taken in the order
  the lines arrive, so no two lines of a row cross.
- Checked (`cad/reports/..._C_report_layout.json`, `..._C_report_tendons.json`): plate, clamp
  bars, servos, drums, shells, cuff and base lid against each other, all 0.0 mm³; all ten
  lines 0.0 mm³ against everything and at least 1.2 mm from each other.
- **Fixed on the way:** the arm flange had been overlapping the base lid by 1.7 cm³ since the
  base was shrunk (the lid seat was smaller than the flange). `21_base_lid` now has a
  56.8 × 50.8 seat, 1.8 deep. The four flange corners also touched the shell by 2.5 mm³
  each and are relieved. Neither had been reported before.

**Weak points, not tested:**
- **Servo plugs.** The STS3215 has its two connectors on the bottom face. The servos now sit
  6 mm above the plate bottom with the floor open under them, which leaves about 8 mm between
  the servo and the shell for the plug and the bend of the wire, and only about 6 mm under
  the wrist-end servo, where the shell is already narrowing. That is tight and is only an
  estimate from the Feetech model. Check it with a real servo and cable before printing.
- The opening lines turn 37–48° where they leave the plate deck toward the wrist cuff.
- The outer lanes sit in thin ears on the ribs (about 0.7 mm of wall at the wrist-end rib).
- Guide holes are Ø1.8 here (the centre lanes are too close together for Ø2.2 PTFE liners).

The section below describes the earlier single-row routing and is kept for the record; the
drum, the knot-and-clamp anchoring and the palm/back rows in the cuff are unchanged.

## Tendon system — InMoov principle, 2026-12-01

Studied from the video "Inmoov hand and forarm (STEP BY STEP tutorial)" by Xander DIY
(frames sampled through the whole 59 minutes; the spoken track could not be read, so this
rests on what is shown). What the InMoov does, and what this arm now does the same way:

| InMoov, as built in the video | This arm |
|---|---|
| One servo per finger, each with a pulley carrying **two lines** wound opposite ways: one closes the finger, one opens it | `14_tendon_drum` now has **two grooves** (was one): flex and extend |
| Lines are tied through holes in the pulley and held by a screw | each groove has a slot + Ø1.5 hole to the top face for the knot, and an M2 pilot beside it for a clamp screw |
| Servos sit in staggered rows so no line runs over another pulley; a guide bar collects the lines | servos stay in line (the shell is unchanged), so every line is led sideways into its own **lane** of guide holes through the ribs, clear of every other drum |
| Ten lines pass through ten holes at the wrist | ten holes in the plate deck, ten in the wrist cuff |
| Flex line runs on the palm side of the finger, extend line on the back | flex lanes lead to the palm-side row in the cuff, extend lanes to the back row |

Details (`cad/scripts/..._C_tendons.py`, `..._C_check_tendons.py`, `cad/reports/..._C_report_tendons.json`,
`assets/Tendon_System.png`):

- Servo order from the elbow: **thumb, index, middle, ring, pinky**. The servo nearest the
  wrist uses the lane nearest the drums, so a line never crosses a lane already in use.
- Lanes are 3.5 mm apart at X −2.5 … −16.5, flex at Y 47.0, extend at Y 43.4. Holes are
  Ø2.2, which takes a 2 mm PTFE liner if the bare PLA wears.
- Checked for all ten lines: 0.00 mm³ against the plate, clamp bar, servos, other drums,
  shells and cuff; nearest other line 2.4 mm away.
- Drum groove radius 9.9 mm to the line centre: 31 mm of line per half turn.

**Weak points, not tested:**
- The extend line leaves the far side of its drum and turns about 80° into its first guide
  hole; the flex line turns 20–48°. The hole mouths are rounded to a 4 mm radius there, but
  this is the place that will wear. Fit PTFE liners in those first holes.
- Paths inside the hand (through the wrist part's own channels to each fingertip) are the
  InMoov's own and are not modelled.
- There is no spring tensioner. Tension is set at the drum knot and by re-zeroing the servo.
- Nothing has been printed; 31 mm per half turn is not yet compared with real finger travel.

`10_servo_plate` changed again (lane holes, raised deck; pockets and clamp untouched),
`14_tendon_drum` and `16_wrist_cuff` changed. The STEP and GLB show the ten lines
(red = flex, blue = extend).

## STEP assembly and the printed bolts — 2026-12-01

- **`cad/step/HAEBOT_Hand_Full_Arm.step.zip`** — unzip (113 MB) and open in Fusion 360. 70 named,
  coloured solids in their assembled positions. They are faceted copies of the STLs for
  looking and measuring; print from the STLs, not from this file.
- **InMoov printed bolts** (from `Bolt_entretoise7`, unmodified) are now in the assembly and
  the print list:
  - `cad/stl/02_bolt_53mm_print_2.stl` — print two: one is the **thumb** hinge
    (43.5 mm through the wrist fork), one is the **wrist** bolt through prongs and cuff cheeks
    (46.4 mm; the shaft is 47 mm, so it ends flush with nothing to retain it — glue it, or
    use a metal M8 × 60 bolt and nut there instead, which is stronger).
  - `cad/stl/03_bolt_80mm_print_1.stl` — the **ring/pinky** hinge, 67.2 mm through
    both small wrist pieces and the wrist arm.
  All holes are Ø8.2–8.4 against a Ø8.0 bolt. Model overlap 27–72 mm³ per bolt is the head
  seating on unchamfered faces, not the shaft.
  **Not placed:** InMoov's 68 mm bolt, the two snap-on spacers (20 and 25.5 mm) and the clip.
  The 68 mm bolt and spacers belong to InMoov's own wrist cap, which this forearm replaces.

## Hand — rebuilt on its real hinges, 2026-12-01

Until now the thumb, fingers and finger covers in the assembly were stacked at rough positions
copied from Prototype B. They floated off their hinges and the covers sat beside the fingers.
That is replaced. `cad/scripts/..._C_build_hand_real.py` places every piece from measured holes:

- **Hand cover** — `topsurface6` on the back of the hand, on `WristlargeV4`'s three screw
  holes (0.10 mm residual). Ring and pinky wrist pieces under its two segments, on the Ø8
  diagonal bore.
- **Fingers** — each is six pieces glued bed face to bed face in pairs: fork 5 + fork 4,
  tongue 3 + fork 2, tongue 1 + tip 0. Knuckle forks sit on the lugs (index and middle on
  `WristlargeV4`, ring and pinky on the two `WristsmallV4` pieces). Each joint's opening side
  was found by sweeping it: 0 mm³ toward the palm, blocked toward the back.
- **Finger covers** — on the back of the first phalanx, matched by length
  (38.7 middle, 36.7 index, 35.1 ring, 33.4 pinky), **rounded end toward the fingertip,
  square end at the knuckle** (three were the wrong way round before; fixed and asserted
  in the script).
- **Thumb cover** — see "Thumb cover — corrected 2026-12-02" above; the placement first
  written here was wrong.
- **Thumb** — base on the Ø8 bolt in the wrist's 33 mm fork; tongue piece glued onto the
  base's side wall, the two matching windows centred; then fork 0 + fork 1, tongue 5 + tip 4.
  It points out sideways and forward and curls toward the palm.

Checked: fingers, thumb, wrist, hand cover and forearm against each other, all 0.0 mm³
(joint clearances up to 0.6 mm³, thumb tongue joint 2.8 mm³).
Whole thumb swept on its bolt: clear from 0° to 45° toward the palm, 15 mm³ at 60°,
51 mm³ at 75°, hard stop by 90°; the hand cover stops it going backward.
See `assets/Hand_Overview.png` and `cad/reports/..._C_report_thumb.json`.

**Inferred, not measured:** how far along the thumb its cover sits (nothing on the parts
fixes it); rotation of the fingertip domes about their own axis. **Not checked:** tendon paths
inside the hand.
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
