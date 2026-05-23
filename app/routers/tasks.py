from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.schemas import TaskCreate, TaskUpdateStatus, TaskResponse, User
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    task_data: TaskCreate,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    return storage.create(task_data, owner_id=user.id)

@router.get("", response_model=list[TaskResponse])
def list_tasks(
    status: Optional[str] = Query(None),
    min_priority: Optional[int] = Query(None),
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    return storage.get_all(user.id, status=status, min_priority=min_priority)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_status(
    task_id: int,
    update: TaskUpdateStatus,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    task = storage.update_status(task_id, update.status)
    return task

@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id)
    if not task or task.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete(task_id)
