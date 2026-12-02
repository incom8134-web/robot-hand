# Control panel: design notes

Why the panel looks and behaves the way it does, and what was changed after review. Panel version 10, 2 December 2026. The panel now runs from a Python server instead of in-page simulation.

## Goal

A modern, clean, minimal control panel with the camera in the middle and the hand model beside it, following two references supplied by the project owner: a white drone-app screen for the light theme and a purple glass app for the dark theme. Product name on screen is "Robot Hand".

## Layout

Three columns: left hand, camera, right hand, above a dock of gesture buttons and system readouts.

- Column widths are one CSS variable (`--cols`) on `.stage`, set from `frontend/js/layout.js`. A minimized hand is 72 px wide, an open one shares the remaining width, and the camera takes a larger share when a hand is minimized. The grid animates between states. Below 1240 px wide the cards stack and a minimized card becomes a horizontal bar.
- A minimized hand stops drawing its 3D view. The camera card keeps drawing every connected hand.

## Visual system

| | Light | Dark |
|---|---|---|
| Page | pale blue-grey | near-black violet with a radial glow |
| Surface | white glass, 66% opaque, blur 26 px | white at 4 to 9% opacity, blur 26 px |
| Accent | teal `#0E8F99` | violet `#B98CFF` |
| Main button | teal to green | violet `#8B4DF5` to `#6D28D9` |

- Radii: 28 px cards, 22 px image wells, 20 px tiles, full pills for chips and buttons.
- Type: Outfit for text, Noto Sans KR for Korean, IBM Plex Mono for small technical labels.
- Spacing steps: 4, 8, 12, 16, 24, 32.
- Contrast was measured, not estimated: all muted text is at least 5.2:1 in light and 7:1 in dark.
- The 3D view is lit with a generated studio environment (no image file), a clearcoat shell material, soft tone mapping and a coloured rim light, on a transparent canvas so the page glass shows through.

## Review findings, version 8 to 9

| Finding | Change |
|---|---|
| The panel assumed two hands, but only the right hand exists | The left hand starts minimized and disconnected. The header reads 1 / 2 connected. Gesture and zero buttons act only on connected hands. |
| Titles and button text said "both hands" | Reworded to apply to however many hands are connected |
| A large "Robot Hand" watermark used gradient text and carried no information | Removed |
| Small all-caps labels above headings repeated the heading | Removed |
| The camera skeleton kept two-hand spacing with one hand | Centred and scaled for the number of connected hands |

## Rules kept from the project brief

- No invented facts: nothing on screen claims a real measurement. The banner at the top says the numbers are simulated.
- No fake testimonials, prices or contact details. There are none.
- Decorative effects were removed rather than replaced.

## Open design questions

- What the camera card should show when no camera is found, and when tracking is lost.
- Whether per-finger torque limits belong on the hand card or on a separate calibration screen.
- Which readings should raise a visible warning, once real thresholds are known from the servo datasheet and testing.
