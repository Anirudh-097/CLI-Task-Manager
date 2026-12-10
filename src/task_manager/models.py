"""Data model for tasks managed by the application."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import ClassVar, Mapping


@dataclass
class Task:
    """A single task and its persisted attributes."""

    id: int
    title: str
    description: str
    status: str
    created_at: str

    VALID_STATUSES: ClassVar[frozenset[str]] = frozenset(
        {"pending", "completed"}
    )

    def __post_init__(self) -> None:
        """Validate task fields after creating a task."""
        if isinstance(self.id, bool) or not isinstance(self.id, int):
            raise ValueError("Task id must be an integer.")
        if self.id <= 0:
            raise ValueError("Task id must be positive.")

        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Task title must be a non-empty string.")
        if not isinstance(self.description, str):
            raise ValueError("Task description must be a string.")
        if not isinstance(self.status, str) or self.status not in self.VALID_STATUSES:
            raise ValueError("Task status must be 'pending' or 'completed'.")
        if not isinstance(self.created_at, str):
            raise ValueError("Task created_at must be an ISO 8601 timestamp.")

        try:
            datetime.fromisoformat(self.created_at)
        except ValueError as error:
            raise ValueError(
                "Task created_at must be an ISO 8601 timestamp."
            ) from error

    @classmethod
    def create(cls, id: int, title: str, description: str = "") -> "Task":
        """Create a new pending task with the current UTC timestamp."""
        return cls(
            id=id,
            title=title,
            description=description,
            status="pending",
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_dict(self) -> dict[str, object]:
        """Return the task in a JSON-serializable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, object]) -> "Task":
        """Create and validate a task from persisted dictionary data."""
        required_fields = {"id", "title", "description", "status", "created_at"}
        missing_fields = required_fields - data.keys()
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"Task data is missing required field(s): {missing}.")

        return cls(
            id=data["id"],  # type: ignore[arg-type]
            title=data["title"],  # type: ignore[arg-type]
            description=data["description"],  # type: ignore[arg-type]
            status=data["status"],  # type: ignore[arg-type]
            created_at=data["created_at"],  # type: ignore[arg-type]
        )
