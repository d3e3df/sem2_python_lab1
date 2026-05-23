"""Асинхронный исполнитель задач"""

import asyncio
import logging
from typing import List, Optional

from src.async_task_queue import AsyncTaskQueue
from src.handlers import TaskHandler
from src.logging_context import AsyncLoggingContext
from src.task import Task


class TaskExecutor:
    """Асинхронный исполнитель с пулом воркеров"""

    def __init__(
        self,
        queue: AsyncTaskQueue,
        handlers: List[TaskHandler],
        num_workers: int = 3,
        logger: Optional[logging.Logger] = None,
    ):
        self.queue = queue
        self.handlers = handlers
        self.num_workers = num_workers
        self.logger = logger or logging.getLogger(__name__)

        self._workers: List[asyncio.Task] = []
        self._stop_event = asyncio.Event()

        self._processed_count = 0
        self._error_count = 0

    async def _find_handler(self, task: Task) -> Optional[TaskHandler]:
        """Находит первый подходящий обработчик для задачи"""
        for handler in self.handlers:
            if await handler.can_handle(task):
                return handler
        return None

    async def _process_task(self, task: Task, worker_id: int) -> None:
        """Обрабатывает одну задачу"""
        async with AsyncLoggingContext(f"Worker-{worker_id}: {task.id}", self.logger):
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

    async def _worker(self, worker_id: int) -> None:
        """Воркер, постоянно извлекающий и обрабатывающий задачи"""
        self.logger.info(f"Воркер {worker_id} запущен")

        while not self._stop_event.is_set():
            try:
                task = await asyncio.wait_for(self.queue.get(), timeout=0.5)
                await self._process_task(task, worker_id)
                self.queue.task_done()
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                self.logger.info(f"Воркер {worker_id} отменён")
                break
            except Exception as e:
                self.logger.error(f"Критическая ошибка в воркере {worker_id}: {e}")

        self.logger.info(f"Воркер {worker_id} остановлен")

    async def start(self) -> None:
        """Запускает всех воркеров"""
        self.logger.info(f"Запуск исполнителя с {self.num_workers} воркерами")
        self._stop_event.clear()

        self._workers = [
            asyncio.create_task(self._worker(i)) for i in range(self.num_workers)
        ]

    async def stop(self, graceful: bool = True) -> None:
        """Останавливает исполнителя"""
        self.logger.info("Остановка исполнителя...")

        if graceful:
            await self.queue.join()

        self._stop_event.set()

        for worker in self._workers:
            worker.cancel()

        await asyncio.gather(*self._workers, return_exceptions=True)

        self.logger.info(
            f"Исполнитель остановлен. "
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
