# CAD files

Everything here is the current design: InMoov hand + custom forearm for five Feetech STS3215 + small base.
**Nothing has been printed yet.** Before printing, read the
[3D printing tips](../docs/dona_univ_robot_hand_2026-12-01_Sanjev_3d_printing_tips.md).

![Full arm](../assets/Full_Arm.png)

| Folder | What it holds |
|---|---|
| [`stl/`](stl/) | Every custom part to print |
| [`step/`](step/) | Full assembly as STEP (zipped) for Fusion 360 / SolidWorks. View and measure only |
| [`assembly/`](assembly/) | Full assembly as GLB and STL, and the InMoov hand assembled on its hinges (reference) |
| [`scripts/`](scripts/) | Python generators and checks that made the parts |
| [`reports/`](reports/) | Check results (interference, wrist, thumb, tendons, bolts, base) |
| [`original/`](original/) | Unmodified InMoov source files. Read-only |
| [`archive/`](archive/) | Older designs: Prototype A (servos in the palm) and the 3-servo palm |

## Parts to print

| File | Group | Qty | Size mm | cm³ | What it is |
|---|---|---|---|---|---|
| [`01_palm_top_clean.stl`](stl/01_palm_top_clean.stl) | Hand | 1 | 95 × 108 × 14 | 48.9 | Back-of-hand cover, InMoov `topsurface6` with the engraving removed |
| [`02_bolt_53mm_print_2.stl`](stl/02_bolt_53mm_print_2.stl) | Hand | 2 | 11 × 11 × 53 | 2.9 | InMoov printed bolt, 53 mm: thumb hinge and wrist |
| [`03_bolt_80mm_print_1.stl`](stl/03_bolt_80mm_print_1.stl) | Hand | 1 | 11 × 11 × 80 | 4.2 | InMoov printed bolt, 80 mm: ring/pinky hinge |
| [`10_servo_plate.stl`](stl/10_servo_plate.stl) | Forearm | 1 | 60 × 52 × 168 | 96.0 | Carries the five STS3215 in a 2 + 2 + 1 arrangement; tendon guide holes |
| [`11_clamp_bar_left.stl`](stl/11_clamp_bar_left.stl) | Forearm | 1 | 2 × 42 × 154 | 9.8 | Closes the two left servo pockets |
| [`11_clamp_bar_right.stl`](stl/11_clamp_bar_right.stl) | Forearm | 1 | 2 × 42 × 154 | 9.8 | Closes the three right servo pockets |
| [`12_forearm_shell_left.stl`](stl/12_forearm_shell_left.stl) | Forearm | 1 | 35 × 62 × 172 | 57.0 | Outer shell, left half |
| [`13_forearm_shell_right.stl`](stl/13_forearm_shell_right.stl) | Forearm | 1 | 38 × 62 × 172 | 60.2 | Outer shell, right half |
| [`14_tendon_drum_x1.stl`](stl/14_tendon_drum_x1.stl) | Forearm | 5 | 24 × 24 × 10 | 3.0 | Two-groove tendon drum on the 25T servo spline |
| [`15_fit_test_spline_coupon.stl`](stl/15_fit_test_spline_coupon.stl) | Forearm | 1 | 18 × 18 × 4 | 0.9 | Test piece: print first and try it on a servo spline |
| [`16_wrist_cuff.stl`](stl/16_wrist_cuff.stl) | Forearm | 1 | 69 × 50 × 54 | 41.0 | Smooth wrist piece: holds the hand, guides the ten tendons |
| [`20_base_pan.stl`](stl/20_base_pan.stl) | Base | 1 | 132 × 92 × 29 | 67.8 | Base box for the 100 x 60 controller board, DC jack and USB in the rear wall |
| [`21_base_lid.stl`](stl/21_base_lid.stl) | Base | 1 | 132 × 92 × 6 | 49.1 | Lid with the arm mount and the Jinie mark |

Total about 465 cm³ of plastic (solid volume). Every part fits a 256 mm bed in one piece.

The fingers, thumb, finger covers, `WristlargeV4` and `WristsmallV4` are the **stock InMoov files**
(Thingiverse thing 18939, right hand). Print those as they come; they are not copied here.

![Hand](../assets/Hand_Overview.png)

## Forearm and tendons

![Servo plate](../assets/Servo_Plate.png)
![Tendon system](../assets/Tendon_System.png)

## Wrist

![Wrist cuff](../assets/Wrist_Cuff.png)

## Base

![Base](../assets/Base.png)
![Base lid](../assets/Base_Lid_Logo.png)

## Scripts

The generators in `scripts/` were run in a build sandbox and still contain that sandbox's
paths (`/root/work/...`). They document exactly how each part was made, but **they do not run
from this folder as they are**. Making them run in place is on the to-do list.
