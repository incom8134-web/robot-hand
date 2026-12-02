import pytest
from fastapi.testclient import TestClient

from robothand.config import Settings
from robothand.server import create_app


@pytest.fixture()
def client(tmp_path):
    (tmp_path / "index.html").write_text("<h1>panel</h1>")
    app = create_app(Settings(frontend_dir=tmp_path, control_hz=50, broadcast_hz=50))
    with TestClient(app) as c:
        yield c


def test_status(client):
    body = client.get("/api/status").json()
    assert body["hands"] == ["left", "right"] and body["mode"] == "demo" and body["simulated"] is True


def test_serves_panel(client):
    assert "panel" in client.get("/").text


def test_camera_404_in_demo(client):
    assert client.get("/camera.mjpg").status_code == 404


def test_ws_hello_state_and_command(client):
    with client.websocket_connect("/ws") as ws:
        assert ws.receive_json()["type"] == "hello"
        state = ws.receive_json()
        while state["type"] != "state":
            state = ws.receive_json()
        assert state["hands"]["right"]["connected"] is True
        assert state["hands"]["left"]["connected"] is False
        ws.send_json({"type": "stop"})
        for _ in range(20):
            msg = ws.receive_json()
            if msg["type"] == "state" and msg["system"]["fault"] == "user_stop":
                break
        else:
            pytest.fail("stop was not reflected in state")


def test_ws_reports_bad_command(client):
    with client.websocket_connect("/ws") as ws:
        ws.receive_json()
        ws.send_json({"type": "gesture", "name": "wave"})
        for _ in range(20):
            msg = ws.receive_json()
            if msg["type"] == "error":
                assert "wave" in msg["message"]
                return
        pytest.fail("no error message")


def test_ws_rejects_foreign_origin(client):
    from starlette.websockets import WebSocketDisconnect
    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws", headers={"origin": "https://evil.example"}):
            pass
