from typing import Protocol, runtime_checkable

from src.task import Task


@runtime_checkable
class TaskSource(Protocol):
    """Контракт: любой источник задач должен иметь метод get_tasks()"""

    def get_tasks(self) -> list[Task]:
        """Получить список задач"""
        ...
