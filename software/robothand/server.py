"""Web layer: serves the panel, streams state over a WebSocket, takes commands."""
from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import mimetypes
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import Settings
from .controller import CommandError, Controller
from .devices import SimulatedHand
from .vision import DemoTracker
from .vision.base import TargetSource

log = logging.getLogger(__name__)

# Windows can map .js to text/plain, which makes browsers refuse ES modules.
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("font/woff2", ".woff2")

LOCAL_HOSTS = {"127.0.0.1", "localhost", "[::1]", "::1"}


def build_controller(settings: Settings, source: TargetSource | None = None) -> Controller:
    source = source or DemoTracker()
    devices = {
        name: SimulatedHand(connected=name in settings.demo_connected, seed=None)
        for name in ("left", "right")
    }
    return Controller(devices, source, settings.control_hz)


def _origin_allowed(ws: WebSocket) -> bool:
    """Only pages served from this computer may drive the hand.

    Without this, any website open in the same browser could connect to
    ws://127.0.0.1 and move the servos.
    """
    origin = ws.headers.get("origin")
    if origin is None:               # not a browser (scripts, tests)
        return True
    return urlparse(origin).hostname in {h.strip("[]") for h in LOCAL_HOSTS}


def create_app(settings: Settings | None = None, controller: Controller | None = None) -> FastAPI:
    settings = settings or Settings()
    controller = controller or build_controller(settings)
    clients: set[WebSocket] = set()
    broadcast_every = max(1, round(settings.control_hz / settings.broadcast_hz))
    ticks = 0

    async def push() -> None:
        nonlocal ticks
        ticks += 1
        if ticks % broadcast_every or not clients:
            return
        text = json.dumps(controller.snapshot())
        for ws in list(clients):
            try:
                await ws.send_text(text)
            except Exception:
                clients.discard(ws)

    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI):
        controller.source.start()
        task = asyncio.create_task(controller.run(on_tick=push))
        yield
        task.cancel()
        controller.source.stop()

    app = FastAPI(title="Robot Hand", version=__version__, lifespan=lifespan)

    @app.get("/api/status")
    def status() -> dict:
        return {"version": __version__, **controller.hello(), "source": controller.source.status()}

    @app.get("/camera.mjpg")
    async def camera() -> StreamingResponse:
        if controller.source.mode != "camera":
            raise HTTPException(404, "no camera configured; start with --camera 0")

        async def frames():
            while True:
                jpg = controller.source.jpeg()
                if jpg:
                    yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
                await asyncio.sleep(1 / 30)

        return StreamingResponse(frames(), media_type="multipart/x-mixed-replace; boundary=frame")

    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket) -> None:
        if not _origin_allowed(ws):
            await ws.close(code=1008)
            return
        await ws.accept()
        clients.add(ws)
        try:
            await ws.send_text(json.dumps(controller.hello()))
            while True:
                try:
                    msg = json.loads(await ws.receive_text())
                    if not isinstance(msg, dict):
                        raise CommandError("message must be a JSON object")
                    controller.apply(msg)
                except (json.JSONDecodeError, CommandError) as exc:
                    await ws.send_text(json.dumps({"type": "error", "message": str(exc)}))
        except WebSocketDisconnect:
            pass
        finally:
            clients.discard(ws)

    if settings.frontend_dir.is_dir():
        app.mount("/", StaticFiles(directory=settings.frontend_dir, html=True), name="frontend")
    return app
