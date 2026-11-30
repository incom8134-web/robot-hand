# Prototype C — custom forearm, five STS3215 inline, rectangular base

Five Feetech **ST-3215-C018** servos lie across a purpose-built forearm on one ladder-frame
servo plate, under a two-half cosmetic shell, on a rounded rectangular base holding the
LRS-350-12 and the 100 × 60 controller. The classic InMoov 18939 right hand sits on top with
the InMoov engraving removed. No branding on the hand — the Jinie icon is on the base lid only.

Overall 240 × 160 × 460 mm. Nothing has been printed.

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

## Base

240 × 160 × 65 mm, 14 mm plan corner radius, 3 mm bullnose on the top and bottom edges.

- Ventilation is a staggered Ø4.0 grid on both long sides and in the floor, replacing the
  earlier large slots.
- Rear panel: IEC C14 inlet cutout 28 × 47.5 (same figure Prototype A used — set it to the
  bought part) and a rocker switch cutout 19.2 × 13.2, sized for a KCD1-101. **Verify both
  against the parts you actually buy.**
- `22_pcb_tray` sits on ledges with an 8 mm air gap over the PSU and carries the 100 × 60
  controller on four M3 standoffs.
- Jinie icon engraved 0.6 mm deep, 22 mm wide, on the lid top at X −88. This is the only
  logo on the product; the hand and forearm carry none.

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

Every part fits the Bambu P1S 256 mm envelope in one piece. Total about 794 cm³ solid,
roughly 410 g of PLA at 20 % infill.

## Hand placement — cross-referenced against Prototype B

`reference/ref_classic_hand_placed_C.stl` is built by
`scripts/..._C_build_hand_ref.py`, which is Prototype B's `build_fingers_ref.py` logic with
the digit and cover positions mirrored in X for the right hand. Checked against
`B/reference/ref_classic_hand_placed.stl` mirrored in X:

| | bounds |
|---|---|
| C right hand | [[−106.1, −128.4, −17.8], [49.0, 59.4, 32.3]] |
| B left, mirrored | [[−106.1, −128.4, −17.8], [46.6, 59.4, 32.3]] |

Maximum delta **2.36 mm**, entirely in X max, and it is the right palm's own geometry —
`topsurface6` runs to X 49.0 where mirrored `lefttopsurface4` runs to 46.6. Every digit and
cover position matches B exactly.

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
