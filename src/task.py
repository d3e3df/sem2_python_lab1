"""Модель задачи с валидацией через дескрипторы и property"""

from datetime import datetime

from src.descriptors import (IdDescriptor, NonEmptyStringDescriptor,
                             PriorityDescriptor, StatusDescriptor)


class Task:
    """
    Задача с валидацией атрибутов.

    Атрибуты:
        id (str): уникальный идентификатор
        description (str): описание задачи
        priority (str): приоритет low/medium/high
        status (str): статус pending/in_progress/done
        created_at (datetime): время создания
    """

    # Data descriptors
    id = IdDescriptor()
    description = NonEmptyStringDescriptor()
    priority = PriorityDescriptor()
    status = StatusDescriptor()

    def __init__(
        self,
        task_id: str,
        description: str,
        priority: str = "medium",
        status: str = "pending",
    ) -> None:
        self.id = task_id
        self.description = description
        self.priority = priority
        self.status = status
        self._created_at = datetime.now()

    @property
    def created_at(self) -> datetime:
        """Время создания"""
        return self._created_at

    @property
    def is_ready(self) -> bool:
        """Задача готова, если статус pending"""
        return self.status == "pending"

    @property
    def is_overdue(self) -> bool:
        """Задача просрочена, если создана более 7 дней назад и не завершена"""
        if self.status == "done":
            return False
        days_old = (datetime.now() - self._created_at).days
        return days_old > 7

    def __repr__(self) -> str:
        return (
            f"Task(id={self.id}, description={self.description}, "
            f"priority={self.priority}, status={self.status}, "
            f"created_at={self._created_at})"
        )
