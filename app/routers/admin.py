from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import require_admin, get_storage
from app.schemas import StatsResponse, User
from app.storage import TaskStorage

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats", response_model=StatsResponse)
def get_stats(
    admin: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    tasks = storage.get_all_tasks_for_admin()
    by_status = {"todo": 0, "in_progress": 0, "done": 0}
    for t in tasks:
        by_status[t.status] = by_status.get(t.status, 0) + 1
    return StatsResponse(total_tasks=len(tasks), by_status=by_status)

@router.delete("/tasks/{task_id}", status_code=204)
def delete_task_admin(
    task_id: int,
    admin: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    if not storage.delete(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
