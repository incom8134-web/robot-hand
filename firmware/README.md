# Robot Hand firmware

This folder contains firmware for the custom ATmega328PB Robot Hand driver board.

## Bring-up firmware

Open `robot_hand_bringup/robot_hand_bringup.ino` in Arduino IDE 2.

Required software:

- MiniCore 3.1.3 or later
- FTServo 2.0.0 (`SCServo.h`)

Arduino board settings matching the board information available on 2026-12-01:

- Board: **ATmega328** (MiniCore)
- Variant: **328PB**
- Clock: **External 16 MHz**
- Bootloader: **Yes (UART0)**
- Upload baud: **115200**
- EEPROM: **Retained**
- BOD: **2.7 V**
- Programmer: not required for normal upload; all four boards already have bootloaders

The verified serial assignments are:

- `Serial` / USART0: PC and Arduino Serial Monitor at 115200 baud
- `Serial1` / USART1: STS3215 bus at 1,000,000 baud
- PB3 / package pin 15: TXD1
- PB4 / package pin 16: RXD1

## Safety before the 2026-12-02 visit

The board developer reported a VCC-to-GND short in the previous board revision. Do not
power that board. Use only a board that the developer has inspected and approved after
rework.

Bring-up order:

1. Board developer checks VCC-to-GND resistance, power rails and current draw.
2. Connect one loose servo, with no tendon or mechanical load.
3. Open Serial Monitor at 115200 baud with **Newline** line ending.
4. Run `scan`, then `read 1`.
5. Run `arm`, followed by `jog 1 100`.
6. Confirm `stop` removes torque.
7. Only after one-servo success, connect the five-servo daisy chain and run `scan`.
8. Use `armall` and `syncjog 50 50 50 50 50` only with the servos unloaded.

The bring-up program never moves a servo automatically, never changes an ID or baud
rate, and disables torque at startup and after a short timeout.

