import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage

@pytest.fixture(autouse=True)
def clear_storage():
    storage.tasks.clear()
    storage.next_id = 1

client = TestClient(app)

def test_users_me_returns_user():
    resp = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 10
    assert data["role"] == "user"

def test_missing_user_id_returns_401():
    resp = client.get("/users/me")
    assert resp.status_code == 401

def test_regular_user_forbidden_to_admin_stats():
    resp = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert resp.status_code == 403

def test_admin_can_get_stats():
    # Исправлено: title длиной >= 3
    client.post("/tasks", json={"title": "Task1", "priority": 1}, headers={"X-User-Id": "1"})
    client.post("/tasks", json={"title": "Task2", "priority": 1}, headers={"X-User-Id": "2", "X-User-Role": "user"})
    resp = client.get("/admin/stats", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 2

def test_regular_user_cannot_delete_foreign_task():
    r = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = r.json()["id"]
    del_resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert del_resp.status_code == 404

def test_admin_can_delete_any_task():
    r = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = r.json()["id"]
    del_resp = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "99", "X-User-Role": "admin"})
    assert del_resp.status_code == 204
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert get_resp.status_code == 404

def test_swagger_tags_routers():
    resp = client.get("/openapi.json")
    paths = resp.json()["paths"]
    assert "/tasks" in str(paths)
    assert "/users/me" in str(paths)
    assert "/admin/stats" in str(paths)
