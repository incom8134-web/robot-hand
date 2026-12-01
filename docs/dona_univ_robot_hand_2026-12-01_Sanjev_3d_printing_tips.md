# 3D printing tips

Nothing has been printed yet, so these come from the model, not from experience.
Layer height, infill and material are **not decided** — TODO after the first test prints.

![Parts](../assets/Servo_Plate.png)

## Print these first

1. **`15_fit_test_spline_coupon.stl`** — a small ring with the 25-tooth servo spline. Press it on a real
   STS3215. If it is loose or will not go on, the drum bore must be corrected before printing five drums.
2. **`14_tendon_drum_x1.stl`** — one drum, to check the two grooves and the knot holes print cleanly.

## Part by part

| Part | Orientation | Supports |
|---|---|---|
| `10_servo_plate` | as modelled, mounting flange on the bed | pocket roofs bridge between ribs; check the lane holes are open |
| `11_clamp_bar_left`, `_right` | flat | none |
| `12_`, `13_forearm_shell` | standing, cut end up | likely none; thin wall |
| `14_tendon_drum` | horn face down | grooves are small overhangs, print slowly |
| `16_wrist_cuff` | spigot down | **supports inside**, under the top deck |
| `20_base_pan` | open side up | none |
| `21_base_lid` | top face up | none |
| `01_palm_top_clean`, bolts | as the InMoov originals | as InMoov |

![Wrist cuff](../assets/Wrist_Cuff.png)

## After printing

- Run a 1.8 mm drill through the tendon guide holes and an 8 mm drill through the wrist prong holes.
- **Before printing the plate**, check with a real STS3215 and its cable that the plug fits under the servo (about 8 mm of room, about 6 mm under the wrist-end servo).
- `20_base_pan` has the DC jack hole (Ø8) and USB slot in its rear wall. Check them against your parts
  **before** printing.
