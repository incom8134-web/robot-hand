# Electronics version 1 (archived)

**Archived 2026-12-02. Replaced by version 2, see [`../README.md`](../README.md).** Version 1 stayed a concept:
pre-schematic, with an unapproved bill of materials. It was never built.

This one document replaces a folder of 24 files. Its own file names called it "controller v2", so do not
confuse it with the current version 2.

## What it was

A custom board that carried a Raspberry Pi 5 on top (4 layers, 115 × 56 mm, preliminary).

- The **Raspberry Pi 5** ran MediaPipe hand tracking and sent joint targets over UART.
- An **ATmega328P** (5 V) turned them into I²C commands to a **PCA9685**, which drove 6 × MG996R hobby servos
  (5 fingers and a wrist), and into STEP/DIR for a **TMC2209**, which drove a NEMA 17 base stepper.
- One 12 V **Mean Well LRS-350-12** supplied everything. Regulators: TPSM41625 (12 V to 6 V servo rail),
  TPS56837 (5.1 V for the Pi and logic), TLV75533P (3.3 V). The TMC2209 ran from 12 V through a 2 A fuse.
- CH340C USB-C for firmware and a 7-pin locking link to the Pi (2 × 5.1 V, 3 × GND, TX, RX).

What version 2 does differently: smart serial STS3215 servos on one bus replace the MG996R, PCA9685 and
TMC2209. The PC replaces the Raspberry Pi. An external DC adapter replaces the 350 W mains supply.

## Key numbers (calculated, never measured)

| | Typical | Worst |
|---|---|---|
| 6 V servo rail | 4.2 A, 25 W | 15.0 A, 89 W (all six stalled at 2.5 A) |
| 5.1 V Pi rail | 2.43 A, 12.4 W | 5.19 A, 26.5 W |
| 12 V input | 3.74 A, 44.9 W | 11.2 A, 134.6 W |
| Supply load | | 39 % of the LRS-350-12 (29 A) |
| Fuses | AC 4 A T, 20 A blade on the board, 2 A slow on the stepper branch | |

## Open issues it ended with

1. The TPSM41625 is rated about 20 A at 6 V, not 25 A. Six stalled servos (15 A) were thermally marginal.
2. Input transients against the 17 V absolute maximum of the 6 V regulator.
3. 2.54 mm servo header pins carrying up to 2.5 A at stall.
4. Pi header 5 V pins and crimps unrated at 5 A.
5. PCA9685 3.3 V PWM into an MG996R signal input: usually works, not specified.
6. MG996R clones may exceed the 2.5 A datasheet stall current (budgeted as an 18 A case).
7. The supply (215 × 115 × 30 mm with a fan) had to be checked against the base size.
8. Several parts out of stock at LCSC, and some resistors without a part number.
9. The Pi could not reflash the MCU (reset line dropped from the 7-pin link).
10. The layout was a placement concept, not a real PCB.

## What the removed files were

They are no longer in the current tree. They are in git history, last present in commit `3ed73bb`. Show one
with `git show 3ed73bb:electronics/version_1/<file>`.

| Removed from the tree | What it was |
|---|---|
| `README.md` | Component choices, board zones, MCU pin map, Raspberry Pi settings, open issues (summarised above) |
| `..._power_budget.md`, `.csv`, `concept/..._power_budget_calc.py` | Power, thermal, fuse, copper, connector and capacitor analysis, and the script that computed it |
| `..._bom_controller_v2.csv` | Bill of materials, about 95 lines: reference, value, part number, package, LCSC number, rail, purpose |
| `concept/` (3 more scripts) | Placement, 2D drawings and 3D model generators for the board |
| `renders/` (7 PNG) | Wiring (bottom view, colour-coded), power tree, to-scale layout, 3D mock-ups |
| `..._concept.step`, `..._concept_step_full.zip` | STEP model of the board, with and without the Pi |
| `..._blueprint_en.docx`, `..._blueprint_kr.docx` | The blueprint document in English and Korean |
