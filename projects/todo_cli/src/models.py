"""Task data models and validation exceptions."""

from dataclasses import dataclass, field
from typing import Tuple

VALID_PRIORITIES = ("low", "medium", "high")


class TodoError(ValueError):
    """Raised on invalid task attributes or missing task operations."""


@dataclass
class Task:
    """Represents a single to-do item managed by TaskManager."""

    id: int
    title: str
    priority: str = "medium"
    done: bool = False
    tags: Tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not isinstance(self.title, str) or not self.title.strip():
            raise TodoError("Task title must be a non-empty string.")
        self.title = self.title.strip()
        if self.priority not in VALID_PRIORITIES:
            raise TodoError(
                f"Invalid priority '{self.priority}'. Expected one of {VALID_PRIORITIES}."
            )
        self.tags = tuple(tag.strip() for tag in self.tags if tag and tag.strip())
