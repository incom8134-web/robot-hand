"""Start the control panel:  python -m robothand"""
from __future__ import annotations

import argparse
import logging
import os
import threading
import webbrowser
from dataclasses import replace

from .config import Settings

# Must be set before OpenCV is imported. Without it, some Windows cameras take very long to open
# or fail to start streaming.
os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")


def main() -> None:
    ap = argparse.ArgumentParser(prog="robothand", description="Robot Hand control panel")
    ap.add_argument("--port", type=int, default=Settings.port)
    ap.add_argument("--camera", type=int, metavar="INDEX", help="use this webcam for tracking (default: demo tracking)")
    ap.add_argument("--backend", choices=["dshow", "msmf"], help="how OpenCV opens the camera on Windows (try dshow if the default shows no picture)")
    ap.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    ap.add_argument("--log-level", default="info")
    args = ap.parse_args()

    logging.basicConfig(level=args.log_level.upper(), format="%(asctime)s %(levelname)-7s %(name)s: %(message)s")
    settings = replace(Settings(), port=args.port, camera_index=args.camera, camera_backend=args.backend)

    from .server import build_controller, create_app
    import uvicorn

    source = None
    if settings.camera_index is not None:
        from .vision.tracker import CameraTracker
        source = CameraTracker(settings.camera_index, settings.hand_model, backend=settings.camera_backend)

    app = create_app(settings, build_controller(settings, source))
    url = f"http://{settings.host}:{settings.port}/"
    print(f"Robot Hand panel: {url}   (Ctrl+C to stop)")
    if not args.no_browser:
        threading.Timer(1.0, webbrowser.open, args=(url,)).start()
    uvicorn.run(app, host=settings.host, port=settings.port, log_level=args.log_level)


if __name__ == "__main__":
    main()
