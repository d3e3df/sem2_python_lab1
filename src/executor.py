"""Асинхронный исполнитель задач"""

import asyncio
import logging
from typing import List, Optional

from src.async_task_queue import AsyncTaskQueue
from src.handlers import TaskHandler
from src.logging_context import AsyncLoggingContext
from src.task import Task


class TaskExecutor:
    """Асинхронный исполнитель"""

    def __init__(
            self,
            queue: AsyncTaskQueue,
            handlers: List[TaskHandler],
            logger: Optional[logging.Logger] = None,
    ):
        self.queue = queue
        self.handlers = handlers
        self.logger = logger or logging.getLogger(__name__)

        self._tasks: List[asyncio.Task] = []
        self._processed_count = 0
        self._error_count = 0

    async def _find_handler(self, task: Task) -> Optional[TaskHandler]:
        """Находит первый подходящий обработчик для задачи"""
        for handler in self.handlers:
            if await handler.can_handle(task):
                return handler
        return None

    async def _process_one_task(self, task: Task) -> None:
        """
        Обрабатывает одну задачу.
        Запускается как отдельная корутина для каждой задачи.
        """
        async with AsyncLoggingContext(f"Task: {task.id}", self.logger):
            handler = await self._find_handler(task)

            if handler is None:
                self.logger.warning(f"Нет обработчика для задачи {task.id}")
                self._error_count += 1
                return

            try:
                await handler.handle(task)
                self._processed_count += 1
            except Exception as e:
                self.logger.error(f"Ошибка при обработке {task.id}: {e}")
                self._error_count += 1

    async def run(self) -> None:
        """Запускает асинхронную обработку всех задач из очереди"""
        self.logger.info("Запуск асинхронного исполнителя")

        tasks_to_process = []
        while not self.queue.empty():
            task = await self.queue.get()
            tasks_to_process.append(task)
            self.queue.task_done()

        if not tasks_to_process:
            self.logger.info("Нет задач для обработки")
            return

        self.logger.info(f"Найдено задач для обработки: {len(tasks_to_process)}")

        self._tasks = [
            asyncio.create_task(self._process_one_task(task))
            for task in tasks_to_process
        ]

        await asyncio.gather(*self._tasks, return_exceptions=True)

        self.logger.info(
            f"Исполнитель завершил работу. "
            f"Обработано: {self._processed_count}, Ошибок: {self._error_count}"
        )

    @property
    def processed_count(self) -> int:
        """Количество успешно обработанных задач"""
        return self._processed_count

    @property
    def error_count(self) -> int:
        """Количество ошибок при обработке"""
        return self._error_count