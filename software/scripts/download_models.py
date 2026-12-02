"""Download the MediaPipe hand landmark model into models/ (needs internet, run once).

    python scripts/download_models.py
"""
import urllib.request
from pathlib import Path

URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
DEST = Path(__file__).resolve().parent.parent / "models" / "hand_landmarker.task"

DEST.parent.mkdir(exist_ok=True)
if DEST.exists():
    print(f"already there: {DEST}")
else:
    print(f"downloading {URL}")
    urllib.request.urlretrieve(URL, DEST)
    print(f"saved {DEST} ({DEST.stat().st_size // 1024} KB)")
