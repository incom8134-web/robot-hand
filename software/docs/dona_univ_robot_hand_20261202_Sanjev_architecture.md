# Architecture and message reference

## Responsibilities

| Module | Job | Knows about |
|---|---|---|
| `controller.py` | Runs the 50 Hz loop. Owns the hands, applies commands, builds state snapshots | devices, target source |
| `devices/` | Talk to one hand. `update(dt)` advances or polls and returns a `HandState` | the hardware only |
| `vision/` | Produce finger targets: `targets(hand)` returns five curl values or `None` | camera or demo only |
| `server.py` | HTTP, WebSocket, video stream. Translates JSON to controller calls | the controller |
| `frontend/js/` | Draw state, send commands. No hand logic | the WebSocket messages |

Each loop tick, for every hand: if tracking is on and the hand is connected, take targets from the vision source; send them to the device; call `device.update(dt)`.

## WebSocket `/ws`

The server sends `hello` once, then `state` at 25 Hz. The panel sends commands. A bad command gets an `error` message back; nothing else changes.

### Server to panel

```json
{"type": "hello", "fingers": ["thumb","index","middle","ring","pinky"], "servo_ids": [1,2,3,4,5],
 "hands": ["left","right"], "gestures": ["open","paper","rock","scissors"],
 "control_hz": 50.0, "mode": "demo", "simulated": true}
```
`mode` is `demo` or `camera`. `simulated` is true if any hand is simulated; the panel then shows a notice.

```json
{"type": "state",
 "hands": {"right": {"connected": true, "torque": true, "tracking": true,
   "fingers": [{"cmd": 0.31, "act": 0.29, "load": 0.12, "temp": 34.2}, "... five entries"]}},
 "system": {"volts": 11.9, "amps": 0.61, "fault": null, "latency_ms": null}}
```
`cmd` and `act` are curl 0..1. `load` is amperes per servo, `temp` is degrees C. `fault` is `null` or a short code (`"user_stop"`). `latency_ms` is `null` unless a camera is running.

```json
{"type": "error", "message": "unknown gesture: 'wave'"}
```

### Panel to server

| Message | Effect |
|---|---|
| `{"type":"gesture","name":"rock"}` | Sets all connected hands to a preset and turns their tracking off |
| `{"type":"tracking","hand":"right","on":true}` | Follow the camera (or demo) again |
| `{"type":"torque","hand":"right","on":false}` | Servo torque on or off |
| `{"type":"connect","hand":"left","on":true}` | Connect or disconnect a hand |
| `{"type":"zero"}` | Connected hands open to zero, tracking off, fault cleared |
| `{"type":"stop"}` | Tracking off and torque off on every hand, fault `user_stop` |

## Other endpoints

| Path | What |
|---|---|
| `GET /api/status` | The `hello` message plus the vision source status |
| `GET /camera.mjpg` | Camera video as MJPEG, only in `--camera` mode (404 in demo) |
| `GET /` | The panel (`frontend/`) |

## Adding the real hand

1. Agree the message format with the firmware (`firmware/`).
2. Implement `SerialHand` in `devices/serial_device.py`: connect, convert curl to servo ticks per finger, one write per tick for all five servos, read back position, temperature and current, report `connected = False` on any timeout.
3. In `server.build_controller`, create a `SerialHand` for the physical hand instead of a `SimulatedHand`.

Nothing in the controller or the panel changes.
