"""Асинхронная очередь задач"""

import asyncio

from src.task import Task


class AsyncTaskQueue:
    """Асинхронная очередь задач"""

    def __init__(self, maxsize: int = 0):
        self._queue: asyncio.Queue[Task] = asyncio.Queue(maxsize=maxsize)
        self._total_added: int = 0

    async def put(self, task: Task) -> None:
        """Добавляет задачу в очередь"""
        await self._queue.put(task)
        self._total_added += 1

    def put_nowait(self, task: Task) -> None:
        """Добавляет задачу без ожидания (бросает QueueFull если переполнена)"""
        self._queue.put_nowait(task)
        self._total_added += 1

    async def get(self) -> Task:
        """Извлекает задачу из очереди"""
        return await self._queue.get()

    def task_done(self) -> None:
        """Отмечает задачу как обработанную"""
        self._queue.task_done()

    async def join(self) -> None:
        """Ожидает завершения обработки всех задач"""
        await self._queue.join()

    def qsize(self) -> int:
        """Текущий размер очереди"""
        return self._queue.qsize()

    def empty(self) -> bool:
        """Проверяет, пуста ли очередь"""
        return self._queue.empty()

    @property
    def total_added(self) -> int:
        """Общее количество добавленных задач"""
        return self._total_added
