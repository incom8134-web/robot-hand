# Electronics (version 2)

Version 2 is the only version in development. **Status: pre-schematic. The board is not production-approved
and nothing has been built.**

## What it is

One custom board: USB mini-B, ATmega328PB, a half-duplex TTL circuit for one servo bus, and a 12 V input.
It drives five Feetech STS3215 (12 V) smart servos, one per finger, in the forearm. The 12 V adapter and the
servos are outside the board. A DC jack feeds the servos directly.

Python, OpenCV and MediaPipe run on the PC (see [`software/`](../software/README.md)). Only a few finger
values travel over the USB cable.

| Step | Part | What it does |
|---|---|---|
| 1 | PC | Python, OpenCV and MediaPipe find the hand and compute five finger values |
| 2 | USB cable | Carries the values, firmware uploads and 5 V logic power |
| 3 | CH340C | Converts USB to serial for UART0 of the ATmega328PB |
| 4 | ATmega328PB | Reads the values on UART0, applies limits, sends servo commands on UART1 |
| 5 | Half-duplex TTL circuit | A tri-state buffer joins UART1 TX and RX onto the single servo data wire |
| 6 | Servo bus (two connectors in parallel) | Carries DATA and GND |
| 7 | 5 × STS3215 (12 V) | Move the fingers, bus IDs 1 to 5 |

An ICSP header loads the bootloader onto a blank chip, after which firmware uploads over USB. Serial
assignments: UART0 to the PC at 115200 baud, UART1 to the servo bus at 1,000,000 baud. Firmware notes are in
[`firmware/`](../firmware/README.md).

## Open points (with the board developer)

- Servo bus connector pinout: DATA and GND are settled. Whether 12 V shares that connector or has its own is open.
- The 5 V rail has two sources (USB and an on-board 12 V to 5 V regulator). It needs a diode or power-path
  switch, otherwise the regulator back-feeds the PC's USB port.
- Five STS3215 can draw about 13.5 A when stalled (2.7 A each). Whether that current crosses board copper is
  open. Typical use is far lower.
- A reported VCC-to-GND short on the previous board revision: do not power a board the developer has not
  inspected.

## Files

| File | What it is |
|---|---|
| [`dona_univ_robot_hand_2026-11-16_Sanjev_wiring_diagrams.docx`](dona_univ_robot_hand_2026-11-16_Sanjev_wiring_diagrams.docx) | Wiring, block and power diagrams, and why each choice was made (English) |
| [`동아대_robot_hand_2026-11-16_산지브_wiring_diagrams.docx`](동아대_robot_hand_2026-11-16_산지브_wiring_diagrams.docx) | The same in Korean |
| [`archive/`](archive/) | Version 1 (Raspberry Pi 5 board), archived in one document |

There is no schematic or PCB layout in the repository yet.
