"""In-memory task manager for creating, completing, and listing tasks."""

from typing import Dict, Iterable, List, Optional

from src.models import VALID_PRIORITIES, Task, TodoError


class TaskManager:
    """Manages a collection of Task instances with incremental integer IDs."""

    def __init__(self) -> None:
        """Initialize an empty task manager."""
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

    def add_task(
        self,
        title: str,
        priority: str = "medium",
        tags: Optional[Iterable[str]] = None,
    ) -> Task:
        """Create a new task, assign a unique ID, and return it."""
        task = Task(
            id=self._next_id,
            title=title,
            priority=priority,
            done=False,
            tags=tuple(tags) if tags is not None else (),
        )
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get_task(self, task_id: int) -> Task:
        """Return the task matching task_id or raise TodoError if missing."""
        if task_id not in self._tasks:
            raise TodoError(f"Task {task_id} does not exist.")
        return self._tasks[task_id]

    def mark_done(self, task_id: int) -> Task:
        """Mark the given task as completed and return it."""
        task = self.get_task(task_id)
        task.done = True
        return task

    def reopen_task(self, task_id: int) -> Task:
        """Mark a completed task as open again and return it."""
        task = self.get_task(task_id)
        task.done = False
        return task

    def delete_task(self, task_id: int) -> Task:
        """Delete and return the task with task_id, or raise TodoError if missing."""
        task = self.get_task(task_id)
        del self._tasks[task_id]
        return task

    def list_tasks(
        self,
        done: Optional[bool] = None,
        priority: Optional[str] = None,
    ) -> List[Task]:
        """List tasks optionally filtered by completion state and/or priority."""
        if priority is not None and priority not in VALID_PRIORITIES:
            raise TodoError(
                f"Invalid priority filter '{priority}'. Expected one of {VALID_PRIORITIES}."
            )
        result = list(self._tasks.values())
        if done is not None:
            result = [t for t in result if t.done is done]
        if priority is not None:
            result = [t for t in result if t.priority == priority]
        return result

    def summary(self) -> Dict[str, int]:
        """Return counts of total, open, and done tasks."""
        total = len(self._tasks)
        done_count = sum(1 for t in self._tasks.values() if t.done)
        return {"total": total, "done": done_count, "open": total - done_count}
