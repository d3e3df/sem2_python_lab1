"""Специализированные исключения для модели Task"""


class TaskValidationError(Exception):
    """Базовое исключение для ошибок валидации задачи"""

    pass


class InvalidIdError(TaskValidationError):
    """Исключение для некорректного идентификатора"""

    pass


class InvalidDescriptionError(TaskValidationError):
    """Исключение для некорректного описания"""

    pass


class InvalidPriorityError(TaskValidationError):
    """Исключение для некорректного приоритета"""

    pass


class InvalidStatusError(TaskValidationError):
    """Исключение для некорректного статуса"""

    pass
