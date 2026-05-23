from typing import Dict, List, Optional
from app.schemas import TaskCreate, TaskResponse

class TaskStorage:
    def __init__(self):
        self.tasks: Dict[int, TaskResponse] = {}
        self.next_id = 1

    def create(self, data: TaskCreate, owner_id: int) -> TaskResponse:
        task = TaskResponse(
            id=self.next_id,
            title=data.title,
            description=data.description,
            status=data.status,
            priority=data.priority,
            owner_id=owner_id
        )
        self.tasks[self.next_id] = task
        self.next_id += 1
        return task

    def get_all(self, owner_id: int, status: Optional[str] = None,
                min_priority: Optional[int] = None) -> List[TaskResponse]:
        result = []
        for t in self.tasks.values():
            if t.owner_id != owner_id:
                continue
            if status is not None and t.status != status:
                continue
            if min_priority is not None and t.priority < min_priority:
                continue
            result.append(t)
        return result

    def get_by_id(self, task_id: int) -> Optional[TaskResponse]:
        return self.tasks.get(task_id)

    def update_status(self, task_id: int, new_status: str) -> Optional[TaskResponse]:
        task = self.tasks.get(task_id)
        if task:
            task.status = new_status
        return task

    def delete(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False

    def get_all_tasks_for_admin(self) -> List[TaskResponse]:
        return list(self.tasks.values())

storage = TaskStorage()
