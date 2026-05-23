"""Контракты и реализации обработчиков задач"""

import asyncio
import logging
from typing import Protocol

from src.task import Task


class TaskHandler(Protocol):
    """Контракт обработчика задач"""

    async def can_handle(self, task: Task) -> bool:
        """Определяет, может ли обработчик обработать задачу"""
        ...

    async def handle(self, task: Task) -> None:
        """Обрабатывает задачу"""
        ...


class PrintHandler:
    """Обработчик, выводящий информацию о задаче в консоль"""

    @staticmethod
    async def can_handle(_task: Task) -> bool:
        """Может обработать любую задачу"""
        return True

    @staticmethod
    async def handle(task: Task) -> None:
        """Выводит информацию и имитирует обработку"""
        print(f"[ОБРАБОТКА] Задача {task.id}: {task.description}")
        await asyncio.sleep(0.1)
        print(f"[ГОТОВО] Задача {task.id} обработана")


class PriorityHandler:
    """Обработчик только для задач с высоким приоритетом"""

    @staticmethod
    async def can_handle(task: Task) -> bool:
        """Обрабатывает только high приоритет"""
        return task.priority == "high"

    @staticmethod
    async def handle(task: Task) -> None:
        """Особая обработка для важных задач"""
        print(f"[ВАЖНО] Обработка высокоприоритетной задачи {task.id}")
        await asyncio.sleep(0.2)
        print(f"[ВАЖНО] Задача {task.id} выполнена")


class LoggingHandler:
    """Обработчик с логированием всех действий"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    @staticmethod
    async def can_handle(_task: Task) -> bool:
        """Обрабатывает любые задачи"""
        return True

    async def handle(self, task: Task) -> None:
        """Логирует начало и конец обработки"""
        self.logger.info(f"Начало обработки: {task.id}")
        await asyncio.sleep(0.05)
        self.logger.info(f"Завершение обработки: {task.id}")
