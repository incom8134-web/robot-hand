"""Camera hand tracking with OpenCV and MediaPipe.

UNVERIFIED ON REAL HARDWARE: this file was written against the MediaPipe Tasks API but has
not been run with a webcam, a hand, or the model file. Expect to adjust it. The curl maths it
relies on (``curl.py``) is unit-tested.

Needs, besides the packages in requirements.txt, the model file ``models/hand_landmarker.task``
(run ``python scripts/download_models.py``).

Left and right: MediaPipe names a hand as seen in the image. The frame is mirrored before
detection so the panel behaves like a mirror, which swaps the two names back to the person's
own hands. Check this once with a real hand.
"""
from __future__ import annotations

import logging
import threading
import time
from pathlib import Path

from .base import TargetSource
from .curl import hand_curl

log = logging.getLogger(__name__)


class CameraTracker(TargetSource):
    mode = "camera"

    def __init__(self, camera_index: int, model_path: Path, width: int = 960, height: int = 540,
                 backend: str | None = None) -> None:
        self.camera_index, self.model_path = camera_index, Path(model_path)
        self.width, self.height, self.backend = width, height, backend
        self._lock = threading.Lock()
        self._curl: dict[str, tuple[list[float], float]] = {}   # hand -> (values, timestamp)
        self._jpeg: bytes | None = None
        self._latency: float | None = None
        self._error: str | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    # -- lifecycle ---------------------------------------------------------
    def start(self) -> None:
        if not self.model_path.is_file():
            self._error = f"model file missing: {self.model_path} (run scripts/download_models.py)"
            log.error(self._error)
            return
        self._thread = threading.Thread(target=self._run, name="camera-tracker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)

    # -- TargetSource ------------------------------------------------------
    def targets(self, hand: str) -> list[float] | None:
        with self._lock:
            item = self._curl.get(hand)
        if item is None or time.monotonic() - item[1] > 0.5:   # stale: hand left the view
            return None
        return item[0]

    def status(self) -> dict:
        return {"mode": self.mode, "error": self._error, "running": bool(self._thread and self._thread.is_alive())}

    def latency_ms(self) -> float | None:
        return self._latency

    def jpeg(self) -> bytes | None:
        with self._lock:
            return self._jpeg

    # -- capture loop ------------------------------------------------------
    def _run(self) -> None:
        try:
            import cv2
            import mediapipe as mp
            from mediapipe.tasks.python import BaseOptions, vision
        except ImportError as exc:       # optional dependencies
            self._error = f"missing package: {exc.name}"
            log.error(self._error)
            return

        # Backend and index are combined as one number (cv2.CAP_DSHOW + index), which every OpenCV 4.x accepts.
        flag = {None: 0, "dshow": cv2.CAP_DSHOW, "msmf": cv2.CAP_MSMF}[self.backend]
        cap = cv2.VideoCapture(flag + self.camera_index)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        if not cap.isOpened():
            self._error = f"cannot open camera {self.camera_index}"
            log.error(self._error)
            return

        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(self.model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
        )
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            t0 = time.monotonic()
            while not self._stop.is_set():
                ok, frame = cap.read()
                if not ok:
                    self._error = "camera stopped delivering frames"
                    break
                started = time.monotonic()
                frame = cv2.flip(frame, 1)                              # mirror view
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = landmarker.detect_for_video(image, int((started - t0) * 1000))

                seen: dict[str, tuple[list[float], float]] = {}
                for points, handed in zip(result.hand_landmarks, result.handedness):
                    # mirrored image: MediaPipe's "Left" is the person's right hand
                    name = "right" if handed[0].category_name == "Left" else "left"
                    seen[name] = (hand_curl([(p.x, p.y, p.z) for p in points]), time.monotonic())
                    h, w = frame.shape[:2]
                    for p in points:
                        cv2.circle(frame, (int(p.x * w), int(p.y * h)), 3, (255, 255, 255), -1)

                ok_jpg, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                with self._lock:
                    self._curl.update(seen)
                    if ok_jpg:
                        self._jpeg = buf.tobytes()
                    self._latency = (time.monotonic() - started) * 1000
        cap.release()
