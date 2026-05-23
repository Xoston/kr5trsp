import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_connect_and_receive_join_message():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "system"
        assert "alice" in data["detail"]

def test_send_message_and_echo():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Hello"})
        reply = ws.receive_json()
        assert reply["type"] == "message"
        assert reply["text"] == "Hello"
        assert reply["username"] == "alice"
        assert reply["room_id"] == "python"

def test_two_clients_same_room():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1, \
         client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
        ws1.receive_json()
        ws2.receive_json()
        ws1.receive_json()
        ws1.send_json({"type": "message", "text": "Hi Bob"})
        msg1 = ws1.receive_json()
        msg2 = ws2.receive_json()
        assert msg1["text"] == "Hi Bob"
        assert msg2["text"] == "Hi Bob"
        assert msg1["username"] == "alice"
        assert msg2["username"] == "alice"

def test_different_rooms_isolation():
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1, \
         client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
        ws1.receive_json()
        ws2.receive_json()
        ws1.send_json({"type": "message", "text": "Room1"})
        msg1 = ws1.receive_json()
        assert msg1["text"] == "Room1"
        resp = client.get("/rooms/room2/users")
        assert resp.json()["users"] == ["bob"]
        resp = client.get("/rooms/room1/users")
        assert resp.json()["users"] == ["alice"]

def test_long_message_error():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        error = ws.receive_json()
        assert error["type"] == "error"
        assert "too long" in error["detail"]

def test_user_list_after_disconnect():
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        resp = client.get("/rooms/python/users")
        assert "alice" in resp.json()["users"]
    resp = client.get("/rooms/python/users")
    assert "alice" not in resp.json()["users"]

def test_empty_username():
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python?username=   ") as ws:
            pass
