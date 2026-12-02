<p align="center">
  <img src="assets/Robot_Hand_Logo.png" alt="Robot Hand" width="720">
</p>

InMoov files and parts derived from them are under
[CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) (non-commercial).
Everything else: see [LICENSE.md](LICENSE.md).

# HAEBOT Hand project

![Full arm](assets/Full_Arm.png)

HAEBOT Hand is an educational five-finger robot hand by 지니에듀테크(주) / Genie EduTech (Busan),
for physical-AI and Python classes. The hand is the open-source
[InMoov](https://inmoov.fr/build-yours/hand-and-forarm) hand by Gaël Langevin. The forearm, wrist and
base are our own design, built around five Feetech STS3215 serial-bus servos.

> **Status: CAD only. Nothing has been printed, assembled or tested yet.**
> Every fit and clearance below was checked in the model, not on real parts.

HAEBOT Hand is:
- 5 fingers, each driven by its own servo through two tendons (one closes, one opens)
- 5 × Feetech STS3215 (12 V serial bus), all in the forearm, arranged 2 + 2 + 1
- stock InMoov hand, fingers and thumb; custom forearm, wrist cuff and base
- 450 mm tall on a 132 × 92 × 33 mm base
- powered from an external 12 V DC adapter; USB for data
- 3D printable, every part fits a 256 mm bed
- for non-commercial, educational use

![Hand overview](assets/Hand_Overview.png)

Each servo carries a two-groove drum. The two lines of a finger leave from the two sides of the drum,
pass the drums ahead of them through guide holes, and go through the wrist cuff into the hand —
the same principle as the InMoov forearm.

![Tendon system](assets/Tendon_System.png)

## Table of contents

- [Build resources](#build-resources)
    - [BOM (Bill of materials)](#bom-bill-of-materials)
    - [CAD files](#cad-files)
    - [3D printing](#3d-printing)
    - [Assembly guide](#assembly-guide)
    - [Electronics and control](#electronics-and-control)
- [Disclaimer](#disclaimer)
- [Project updates](#project-updates)
    - [To do list](#to-do-list)
    - [Repository layout](#repository-layout)
    - [Thank you](#thank-you)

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

Screw lengths and counts are not final. An older controller BOM is in
[`electronics/version_1/`](electronics/version_1/).

## CAD files

STL and STEP files are [here](cad/). The parts to print are listed with sizes in the
[CAD README](cad/README.md).

![Servo plate](assets/Servo_Plate.png)

The full assembly opens in Fusion 360 from
[`cad/step/Robot_Hand_Full_Arm.step.zip`](cad/step/) (unzip first).

![Wrist cuff](assets/Wrist_Cuff.png)

## 3D printing

[=> 3D printing tips](docs/dona_univ_robot_hand_2026-12-01_Sanjev_3d_printing_tips.md)

![Base](assets/Base.png)

## Assembly guide

[=> Assembly guide](docs/dona_univ_robot_hand_2026-12-01_Sanjev_assembly_guide.md)

The hand itself is assembled as in the official InMoov tutorial; the guide covers what is different
in this arm.

![Palm cover](assets/Palm_Cover.png)

## Electronics and control

The controller board, wiring and power notes are in [`electronics/`](electronics/). The board is not
built yet and there is no firmware in [`firmware/`](firmware/) yet.

# Disclaimer

Nothing here has been printed or run. The design has known weak points, listed honestly in the
[design notes](docs/dona_univ_robot_hand_2026-12-01_Sanjev_design_notes.md): the base tips easily and must be screwed down, the wrist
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
- [ ] Firmware and a Python demo
- [ ] Photos of the real build to replace the renders

## Repository layout

| Folder | What is in it |
|---|---|
| [`assets/`](assets/) | every picture used in the README and guides |
| [`cad/`](cad/) | `stl/` parts to print, `step/` assembly, generators, InMoov originals, older designs |
| [`docs/`](docs/) | assembly guide, printing tips, design notes, benchmark report, brand files |
| [`electronics/`](electronics/) | controller board versions |
| [`firmware/`](firmware/), [`bom/`](bom/) | empty for now |
| [`prompts/`](prompts/) | project brief |

The layout follows the [Amazing Hand](https://github.com/pollen-robotics/AmazingHand) project.

## Thank you

- Gaël Langevin for [InMoov](https://inmoov.fr), whose hand this is
- Pollen Robotics, whose Amazing Hand repository this one is organised after
- Xander DIY, whose step-by-step InMoov build video showed how the tendons are meant to run

![Company logo](assets/Company_Logo.png)
