# Robot Hand control software

PC software for the Donga University (동아대) Robot Hand: a Python control server and a browser panel with the camera in the middle and the 3D hand model beside it.

> **Status: runs in demo mode.** The panel, the server and the control loop work and are tested. The hand and the camera are **not connected yet**: the hand is simulated, and camera tracking has been tested with a webcam and works. See [What works and what does not](#what-works-and-what-does-not).

## Stack

| Part | Language and libraries |
|---|---|
| Control server (`robothand/`) | **Python 3.10+**: FastAPI and uvicorn (web server, WebSocket), OpenCV and MediaPipe (camera tracking), pyserial (hand link, not used yet) |
| Panel (`frontend/`) | **HTML, CSS and JavaScript** (ES modules, no build step). three.js r160 for the 3D hand, bundled in `frontend/vendor/` |
| Tests (`tests/`) | pytest |

The browser only displays and sends button presses. All control logic runs in Python, so the same server can later be driven by something other than this panel.

## Quick start (Windows, from this folder)

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m robothand
```

The panel opens at `http://127.0.0.1:8000/`. In demo mode the right hand moves through rock, scissors, paper and open by itself. Options: `--port 9000`, `--no-browser`, `--camera 0` (see below), `--log-level debug`.

The server listens on this computer only. The WebSocket also refuses pages that are not served from this computer, so a website open in another tab cannot move the hand.

If you only want the demo and not the camera packages, install just the first two lines of `requirements.txt` (`fastapi`, `uvicorn[standard]`).

### With a camera

```
python scripts/download_models.py
python -m robothand --camera 0
```

The first command downloads the MediaPipe hand model (about 8 MB) into `models/`. `0` is the camera number; try `1` if you have more than one. Camera tracking was tested with a webcam on 2026-12-02 and works.

### Tests

```
pytest
```

22 tests: the curl maths on synthetic hands, the simulator, the controller and its commands, and the server including the WebSocket and the origin check.

## How it fits together

```
 browser panel (frontend/)                 Python server (robothand/)
 ┌──────────────────────┐   WebSocket     ┌───────────────────────────────────────────┐
 │ cards, 3D, camera,   │ ◄── state 25 Hz │ server.py   web + WebSocket + MJPEG video │
 │ dock                 │ ── commands ──► │ controller.py  50 Hz loop, all state      │
 └──────────────────────┘                 │   ├─ vision/   TargetSource: camera|demo  │
                                          │   │    curl.py  landmarks -> 5 curls      │
                                          │   └─ devices/  HandDevice: sim | serial   │
                                          └───────────────────────────────────────────┘
```

One number per finger travels through the whole system: **curl, 0 (open) to 1 (closed)**. The camera produces it, the controller passes it on, the device turns it into servo positions, and the panel shows commanded and measured curl on the same bar. Mapping curl to servo ticks belongs to the device class, because it depends on the measured travel of each joint.

Messages and module details are in [`docs/dona_univ_robot_hand_20261202_Sanjev_architecture.md`](docs/dona_univ_robot_hand_20261202_Sanjev_architecture.md). The reasoning behind the interface is in [`docs/dona_univ_robot_hand_20261202_Sanjev_design_notes.md`](docs/dona_univ_robot_hand_20261202_Sanjev_design_notes.md).

## Folder layout

```
software/
├── robothand/                 Python package
│   ├── __main__.py            command line: python -m robothand
│   ├── config.py              settings (port, rates, camera, which hands start connected)
│   ├── models.py              fingers, servo IDs, gesture presets, state objects
│   ├── controller.py          control loop and command handling
│   ├── server.py              FastAPI app: panel, /ws, /camera.mjpg, /api/status
│   ├── devices/
│   │   ├── base.py            HandDevice: what any hand must do
│   │   ├── simulator.py       invented hand for development
│   │   └── serial_device.py   the real hand over USB serial (stub, see below)
│   └── vision/
│       ├── base.py            TargetSource: where finger targets come from
│       ├── demo.py            demo movement, no camera
│       ├── curl.py            21 landmarks -> five curl values (tested)
│       └── tracker.py         OpenCV + MediaPipe camera tracking
├── frontend/
│   ├── index.html             markup only
│   ├── css/                   tokens.css (colours, spacing), base.css, stage.css
│   ├── js/                    main, transport, hand-card, hand-view (3D), camera-view, layout, theme, i18n, dom
│   ├── assets/                hand model, rig data, Outfit font
│   └── vendor/three/          three.js and its MIT licence
├── tests/                     pytest
├── scripts/download_models.py fetches the MediaPipe model
├── models/                    hand_landmarker.task goes here (not committed)
└── docs/
```

## What works and what does not

| Part | State |
|---|---|
| Panel: layout, light and dark, Korean and English, minimize and expand hand cards | Works, checked in Chrome |
| Control loop, commands (gestures, torque, connect, zero, stop all) | Works, tested |
| Demo mode with a simulated hand | Works. The numbers are invented, not a model of the STS3215 |
| Finger curl from hand landmarks | Tested on synthetic hands and with a webcam. The scale constants are first guesses: tune them if a fist does not read near 1 or an open hand near 0 |
| Camera tracking (`vision/tracker.py`) | Works with a webcam (tested 2026-12-02). The frame is mirrored; if the wrong hand card moves, the left/right swap is in `tracker.py` |
| Real hand (`devices/serial_device.py`) | **Not implemented.** The PC-to-board message format is not decided. It belongs to the firmware in `firmware/`; this class lists what it has to do |
| Joint travel in the 3D view | Estimated (fingers 78, 92 and 62 degrees; thumb 42, 46 and 34). Measure on the real hand |
| Tendon drums in the 3D view | Static, they do not rotate |
| Korean and mono fonts | Load from Google Fonts. Outfit is bundled. Bundle the other two for use without internet |
| Warning thresholds (temperature, current, gap) | Placeholders in `hand-card.js` until real limits are known |

## Roadmap

1. Run the camera path with a real webcam: check the model download, hand labels, frame rate, then tune `curl.py`.
2. Agree the PC-to-board message format with the firmware, then implement `SerialHand`.
3. Measure joint limits and the stored zero point; add per-finger torque limits.
4. Bundle the remaining fonts.

## Licence

Copyright © 2026 Genie EduTech. All rights reserved, see the repository `LICENSE.md`. Bundled third-party: three.js (MIT, `frontend/vendor/three/LICENSE`); Outfit, Noto Sans KR and IBM Plex Mono typefaces (SIL Open Font License).
