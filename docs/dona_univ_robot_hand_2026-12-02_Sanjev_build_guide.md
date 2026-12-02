# Build guide: print, then assemble

**Written from the CAD model. The arm has not been built yet**, so expect to adjust it. Design background
and open points are in the [design document](dona_univ_robot_hand_2026-12-02_Sanjev_design.md).

The hand itself (fingers, thumb, palm) is a third-party open design, built from its own public
instructions (source in [LICENSE.md](../LICENSE.md)). Its parts are not in this repository. This guide covers
our forearm, wrist and base.

![Full arm](../assets/Full_Arm.png)

## Part A. Printing

### Print these first

1. **`15_fit_test_spline_coupon.stl`**: a small ring with the 25-tooth servo spline. Press it on a real
   STS3215. If it is loose or will not go on, correct the drum bore before printing five drums.
2. **`14_tendon_drum_x1.stl`**: one drum, to check the two grooves and the knot holes print cleanly.

### Part by part

| Part | Orientation | Supports |
|---|---|---|
| `10_servo_plate` | as modelled, mounting flange on the bed | pocket roofs bridge between ribs; check the lane holes are open |
| `11_clamp_bar_left`, `_right` | flat | none |
| `12_`, `13_forearm_shell` | standing, cut end up | likely none; thin wall |
| `14_tendon_drum` (x5) | horn face down | grooves are small overhangs, print slowly |
| `16_wrist_cuff` | spigot down | **supports inside**, under the top deck |
| `20_base_pan` | open side up | none |
| `21_base_lid` | top face up | none |

![Servo plate](../assets/Servo_Plate.png)

### After printing

- Run a 1.8 mm drill through the tendon guide holes and an 8 mm drill through the wrist prong holes.
- **Before printing the plate**, check with a real STS3215 and its cable that the plug fits under the servo
  (about 8 mm of room, about 6 mm under the wrist-end servo).
- `20_base_pan` has the DC jack hole (Ø8) and USB slot in its rear wall. Check them against your parts
  **before** printing.

## Part B. Assembly

### 1. Hand

![Hand](../assets/Hand_Overview.png)

1. Glue each finger's six pieces in pairs, flat faces together, and pin the joints with 3 mm filament.
2. Hang index and middle on the large wrist part, ring and pinky on the two small wrist pieces.
3. Ring/pinky pieces go on the large wrist part with the **80 mm printed bolt**.
4. Thumb base goes in the wrist fork with a **53 mm printed bolt**.
5. Finger covers go on the back of the first segment of each finger, **round end toward the fingertip**.
   The thumb cover lies flat on the back of the hand beside the main cover, over the thumb mount, with one
   screw into the thumb base.
6. Leave the back-of-hand cover off until the tendons are in.

### 2. Servos and drums

1. The plate holds the servos **2 + 2 + 1**: two at the elbow end, two in the middle, one on the right at
   the wrist end. Each stands shaft up, long side along the arm, **horn end toward the wrist**.
2. Plug the cable into each servo first (the plugs are on the bottom face), then slide the servo in from its
   outer side under the two lips. Lead the cables out through the open floor.
3. Close the left pockets with `11_clamp_bar_left` and the right pockets with `11_clamp_bar_right`
   (M3 into each rib).
4. Press a drum on each servo spline and fix it with the horn screw.
5. Which servo drives which finger: elbow-left **thumb**, elbow-right **pinky**, middle-left **index**,
   middle-right **middle**, wrist-end **ring**.

### 3. Tendons

![Tendon system](../assets/Tendon_System.png)

1. Each finger has two lines. Tie one in each drum groove: knot in the top-face hole, clamp with the small screw.
2. Wind them **opposite ways** round the drum, so one leaves from each side, both toward the wrist.
3. Lines from the two elbow-end servos and the middle-right servo go through the guide hole in the next rib,
   which steps them sideways clear of the drums ahead. The other lines run straight.
4. Every line then passes through its own hole in the last rib and the top deck.

### 4. Wrist

![Wrist cuff](../assets/Wrist_Cuff.png)

1. Close the two forearm shells round the plate.
2. Thread the ten lines through the ten holes in the wrist cuff: closing lines to the palm-side row.
3. Seat the cuff on the shells and fix it with two M3 × 12 down into the plate (through the two access holes).
4. Stand the hand's two wrist prongs over the cuff cheeks and push the wrist bolt through (printed 53 mm bolt
   glued, or better a metal M8 × 60 with a nut).
5. Run the lines through the hand to the fingertips as in the hand's own instructions, then fit the
   back-of-hand cover.

### 5. Base

![Base](../assets/Base.png)

1. Fit the controller board on its four standoffs, the DC jack and the USB lead in the rear wall.
2. Bolt the forearm flange to the lid (4 × M4), pass the servo cable through the lid hole, close the lid.
3. **Screw the base to the bench or a larger plate** through the two M5 holes. It tips over at about 17° otherwise.

![Base lid](../assets/Base_Lid_Logo.png)
