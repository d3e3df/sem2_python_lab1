"""Дескрипторы для валидации атрибутов Task"""

from typing import Any

from src.exceptions import (InvalidDescriptionError, InvalidIdError,
                            InvalidPriorityError, InvalidStatusError)


class IdDescriptor:
    """Data descriptor для id задачи"""

    def __set_name__(self, owner: Any, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.private_name)

    def __set__(self, obj: Any, value: str) -> None:
        # Проверка: можно ли менять id
        if hasattr(obj, self.private_name):
            raise InvalidIdError("Нельзя изменить id после создания задачи")

        # Валидация
        if not isinstance(value, str):
            raise InvalidIdError("ID должен быть строкой")
        if not value.strip():
            raise InvalidIdError("ID не может быть пустым")
        if len(value.strip()) < 3:
            raise InvalidIdError("ID должен содержать минимум 3 символа")

        setattr(obj, self.private_name, value.strip())


class NonEmptyStringDescriptor:
    """Data descriptor для непустых строк"""

    def __set_name__(self, owner: Any, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.private_name)

    def __set__(self, obj: Any, value: str) -> None:
        if not isinstance(value, str):
            raise InvalidDescriptionError(f"{self.private_name} должен быть строкой")
        if not value or not value.strip():
            raise InvalidDescriptionError(f"{self.private_name} не может быть пустым")
        setattr(obj, self.private_name, value.strip())


class PriorityDescriptor:
    """Data descriptor для приоритета задачи"""

    ALLOWED_PRIORITIES = {"low", "medium", "high"}

    def __set_name__(self, owner: Any, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.private_name)

    def __set__(self, obj: Any, value: str) -> None:
        if not isinstance(value, str):
            raise InvalidPriorityError("Приоритет должен быть строкой")
        if value not in self.ALLOWED_PRIORITIES:
            raise InvalidPriorityError(
                f"Приоритет должен быть одним из {self.ALLOWED_PRIORITIES}, получено {value}"
            )
        setattr(obj, self.private_name, value)


class StatusDescriptor:
    """Data descriptor для статуса задачи"""

    ALLOWED_STATUSES = {"pending", "in_progress", "done"}

    def __set_name__(self, owner: Any, name: str) -> None:
        self.private_name = f"_{name}"

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.private_name)

    def __set__(self, obj: Any, value: str) -> None:
        if not isinstance(value, str):
            raise InvalidStatusError("Статус должен быть строкой")
        if value not in self.ALLOWED_STATUSES:
            raise InvalidStatusError(
                f"Статус должен быть одним из {self.ALLOWED_STATUSES}, получено {value}"
            )
        setattr(obj, self.private_name, value)
