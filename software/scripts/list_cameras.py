"""Find which camera number and backend give a usable colour picture.

    python scripts/list_cameras.py

Tries camera numbers 0 to 3 with three ways of opening each (default, DirectShow, Media
Foundation), reads a few frames, and saves one photo per working combination into
scripts/camera_test/. Open the photos to see which one is the colour camera.
Close the Windows Camera app first: only one program can use a camera at a time.
"""
import os
from pathlib import Path

# Must be set before OpenCV is imported (fixes cameras that fail to start streaming on Windows).
os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")

import cv2  # noqa: E402

OUT = Path(__file__).resolve().parent / "camera_test"
OUT.mkdir(exist_ok=True)

# Backend and camera number are added together: the form that works on every OpenCV 4.x.
BACKENDS = {"default": 0, "dshow": cv2.CAP_DSHOW, "msmf": cv2.CAP_MSMF}

print(f"OpenCV {cv2.__version__}. Close the Windows Camera app first.\n")
for index in range(4):
    for name, flag in BACKENDS.items():
        cap = cv2.VideoCapture(flag + index)
        frame = None
        if cap.isOpened():
            for _ in range(15):                 # first frames are often empty while the camera warms up
                ok, frame = cap.read()
                if ok and frame is not None:
                    break
                frame = None
        cap.release()
        if frame is None:
            print(f"camera {index}  {name:8s}  no picture")
            continue
        h, w = frame.shape[:2]
        b, g, r = (frame[..., c].astype(int) for c in range(3))
        colour = abs(b - g).mean() + abs(g - r).mean()
        kind = "colour" if colour > 3 else "grey (depth or infrared, not usable)"
        path = OUT / f"cam{index}_{name}.jpg"
        cv2.imwrite(str(path), frame)
        print(f"camera {index}  {name:8s}  {w}x{h}  {kind}  -> {path.name}")

print(f"\nPhotos are in {OUT}")
