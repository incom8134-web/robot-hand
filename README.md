<p align="center">
  <img src="assets/Robot_Hand_Logo.png" alt="Robot Hand" width="720">
</p>

Copyright © 2026 지니에듀테크(주) / Genie EduTech. All rights reserved. See [LICENSE.md](LICENSE.md),
including the notice for third-party parts.

# Robot Hand

![Full arm](assets/Full_Arm.png)

Robot Hand is the Donga University (동아대) five-finger robot hand, an educational hand for physical-AI
and Python classes. The forearm, wrist, base, electronics and control software are our own design,
built around five Feetech STS3215 serial-bus servos.

> **Status: CAD and a simulated control panel only. Nothing has been printed, assembled or tested yet.**
> Every fit and clearance below was checked in the model, not on real parts.

Robot Hand is:
- 5 fingers, each driven by its own servo through two tendons (one closes, one opens)
- 5 × Feetech STS3215 (12 V serial bus), all in the forearm, arranged 2 + 2 + 1
- hand, fingers and thumb from a third-party open design (see [LICENSE.md](LICENSE.md)); custom forearm, wrist cuff and base
- 450 mm tall on a 132 × 92 × 33 mm base
- powered from an external 12 V DC adapter; USB for data
- 3D printable, every part fits a 256 mm bed
- for non-commercial, educational use

![Hand overview](assets/Hand_Overview.png)

Each servo carries a two-groove drum. The two lines of a finger leave from the two sides of the drum,
pass the drums ahead of them through guide holes, and go through the wrist cuff into the hand.

![Tendon system](assets/Tendon_System.png)

## Table of contents

- [Build resources](#build-resources)
    - [BOM (Bill of materials)](#bom-bill-of-materials)
    - [CAD files](#cad-files)
    - [3D printing](#3d-printing)
    - [Assembly guide](#assembly-guide)
    - [Electronics and control](#electronics-and-control)
    - [Control software](#control-software)
- [Disclaimer](#disclaimer)
- [Project updates](#project-updates)
    - [To do list](#to-do-list)
    - [Repository layout](#repository-layout)

# Build resources

## BOM (Bill of materials)

The mechanical BOM is not written yet ([`bom/`](bom/) is empty). What the design needs so far:

| Item | Qty | Note |
|---|---|---|
| Feetech STS3215 (ST-3215-C018, 12 V) | 5 | one per finger |
| Controller board, 100 × 60 mm | 1 | our own board, see [`electronics/`](electronics/) |
| 12 V DC adapter + panel DC jack | 1 | jack hole in the base is Ø8, check against the part you buy |
| M8 × 60 bolt + nut | 1 | wrist (or the printed 53 mm bolt, glued) |
| M5 screws | 2 | to screw the base down |
| M4 screws + nuts | 4 | arm to base lid |
| M3 screws | several | lid, board, clamp bar, wrist cuff |
| Braided fishing line, about 0.8 mm | — | ten tendons |

Screw lengths and counts are not final. The older Raspberry Pi board (version 1) is summarised in
[`electronics/archive/`](electronics/archive/dona_univ_robot_hand_2026-12-02_Sanjev_version_1_summary.md).

## CAD files

STL files are [here](cad/). The parts to print are listed with sizes in the
[CAD README](cad/README.md).

![Servo plate](assets/Servo_Plate.png)

The full assembly is kept locally and is not published in this repository.

![Wrist cuff](assets/Wrist_Cuff.png)

## Build guide: printing and assembly

[=> Build guide](docs/dona_univ_robot_hand_2026-12-02_Sanjev_build_guide.md)

![Base](assets/Base.png)

The guide covers what to print first, print orientation, and assembling the hand and this arm.

![Palm cover](assets/Palm_Cover.png)

## Electronics and control

The controller board, wiring and power notes are in [`electronics/`](electronics/). Firmware notes and a
first bring-up sketch are in [`firmware/`](firmware/).

### Control software

The PC control software is in [`software/`](software/): a Python (FastAPI) controller and a browser panel with the
3D hand model, finger bars and a camera view, in Korean and English, light and dark. It runs today with a
simulated hand. Camera tracking (OpenCV and MediaPipe) has been tested with a webcam and works.
Nothing is connected to the real hand yet. Start it with `python -m robothand` from the `software/` folder;
details in the [software README](software/README.md).

# Disclaimer

Nothing here has been printed or run. The design has known weak points, listed honestly in the
[design document](docs/dona_univ_robot_hand_2026-12-02_Sanjev_design.md): the base tips easily and must be screwed down, the wrist
cuff is held by two M3 screws, and the room for the servo plugs under the servos is tight.
Build it expecting to adjust it.

# Project updates

## To do list

- [ ] Print the spline test coupon and check the drum fit on a real STS3215
- [ ] Check that the servo plug and cable fit under the servo (8 mm of room, 6 mm at the wrist-end servo)
- [ ] Measure the real controller board: the base height depends on its tallest part
- [ ] Check the DC jack and USB cut-outs against the bought parts
- [ ] Check finger travel against 31 mm of tendon per half turn
- [ ] Mechanical BOM with screw lengths
- [ ] Make the CAD scripts run from this repository
- [ ] Connect the control panel to the camera and to the board
- [ ] Firmware and a Python demo
- [ ] Photos of the real build to replace the renders

## Repository layout

| Folder | What is in it |
|---|---|
| [`assets/`](assets/) | every picture used in the README and guides |
| [`cad/`](cad/) | `stl/` parts to print and the `scripts/` that made them |
| [`docs/`](docs/) | design document, build guide, reference study |
| [`electronics/`](electronics/) | version 2 controller board and wiring (version 1 archived) |
| [`software/`](software/) | PC control software: Python controller and browser panel |
| [`firmware/`](firmware/) | board firmware and notes |
| [`bom/`](bom/) | empty for now |

![Company logo](assets/Company_Logo.png)
