"""Контекстные менеджеры для логирования и управления ресурсами"""

import logging
import time
from types import TracebackType
from typing import Optional, Type


class LoggingContext:
    """Контекстный менеджер для логирования времени выполнения"""

    def __init__(self, operation_name: str, logger: Optional[logging.Logger] = None):
        self.operation_name = operation_name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time: Optional[float] = None

    def __enter__(self):
        """Вход в контекст"""
        self.start_time = time.time()
        self.logger.info(f"Начало: {self.operation_name}")
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ):
        """Выход из контекста"""
        elapsed = time.time() - self.start_time
        if exc_type is None:
            self.logger.info(f"Успешно: {self.operation_name} ({elapsed:.3f}с)")
        else:
            self.logger.error(
                f"Ошибка в {self.operation_name}: {exc_val} ({elapsed:.3f}с)"
            )
        return False


class AsyncLoggingContext:
    """Асинхронный контекстный менеджер для логирования"""

    def __init__(self, operation_name: str, logger: Optional[logging.Logger] = None):
        self.operation_name = operation_name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time: Optional[float] = None

    async def __aenter__(self):
        """Асинхронный вход в контекст"""
        self.start_time = time.time()
        self.logger.info(f"[ASYNC] Начало: {self.operation_name}")
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ):
        """Асинхронный выход из контекста"""
        elapsed = time.time() - self.start_time
        if exc_type is None:
            self.logger.info(f"[ASYNC] Успешно: {self.operation_name} ({elapsed:.3f}с)")
        else:
            self.logger.error(f"[ASYNC] Ошибка: {self.operation_name} - {exc_val}")
        return False
