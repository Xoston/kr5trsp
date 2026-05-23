import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import storage

@pytest.fixture(autouse=True)
def clear_storage():
    storage.tasks.clear()
    storage.next_id = 1

client = TestClient(app)

def test_create_task_success():
    resp = client.post("/tasks", json={
        "title": "Test task",
        "description": "desc",
        "status": "todo",
        "priority": 3
    }, headers={"X-User-Id": "10"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10
    assert "id" in data

def test_create_task_title_too_short():
    resp = client.post("/tasks", json={
        "title": "ab",
        "priority": 1
    }, headers={"X-User-Id": "10"})
    assert resp.status_code == 422

def test_missing_user_id_header():
    resp = client.post("/tasks", json={
        "title": "Test",
        "priority": 1
    })
    assert resp.status_code == 401

def test_user_sees_only_own_tasks():
    client.post("/tasks", json={"title": "User10 task", "priority": 1}, headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "User20 task", "priority": 1}, headers={"X-User-Id": "20"})
    resp = client.get("/tasks", headers={"X-User-Id": "10"})
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "User10 task"

def test_filter_by_status_and_min_priority():
    client.post("/tasks", json={"title": "Task1", "status": "todo", "priority": 2}, headers={"X-User-Id": "1"})
    client.post("/tasks", json={"title": "Task2", "status": "done", "priority": 5}, headers={"X-User-Id": "1"})
    client.post("/tasks", json={"title": "Task3", "status": "todo", "priority": 4}, headers={"X-User-Id": "1"})
    resp = client.get("/tasks?status=todo", headers={"X-User-Id": "1"})
    tasks = resp.json()
    assert len(tasks) == 2
    resp = client.get("/tasks?min_priority=4", headers={"X-User-Id": "1"})
    tasks = resp.json()
    assert len(tasks) == 2
    resp = client.get("/tasks?status=todo&min_priority=4", headers={"X-User-Id": "1"})
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task3"

def test_update_status_success():
    resp = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    patch_resp = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers={"X-User-Id": "10"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "done"

def test_get_other_user_task_returns_404():
    resp = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert resp.status_code == 404

def test_delete_task_success():
    resp = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    del_resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert del_resp.status_code == 204
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert get_resp.status_code == 404

def test_delete_other_user_task_returns_404():
    resp = client.post("/tasks", json={"title": "Task", "priority": 1}, headers={"X-User-Id": "10"})
    task_id = resp.json()["id"]
    del_resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert del_resp.status_code == 404
