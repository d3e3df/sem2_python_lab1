"""Асинхронный исполнитель задач"""

import asyncio
import logging

from src.async_task_queue import AsyncTaskQueue
from src.executor import TaskExecutor
from src.handlers import LoggingHandler, PrintHandler, PriorityHandler
from src.logging_context import LoggingContext
from src.task import Task
from src.task_queue import TaskQueue

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


def create_tasks_queue() -> TaskQueue:
    """Создаёт синхронную очередь с тестовыми задачами"""
    queue = TaskQueue()

    tasks = [
        Task("task_1", "Обычная задача", "low", "pending"),
        Task("task_2", "Важная задача", "high", "pending"),
        Task("task_3", "Обычная задача", "medium", "pending"),
        Task("task_4", "Критическая задача", "high", "pending"),
        Task("task_5", "Простая задача", "low", "pending"),
        Task("task_6", "Срочная задача", "high", "pending"),
        Task("task_7", "Фоновая задача", "low", "pending"),
    ]

    for task in tasks:
        queue.add_task(task)

    return queue


async def fill_async_queue(sync_queue: TaskQueue, async_queue: AsyncTaskQueue) -> None:
    """Переносит задачи из синхронной очереди в асинхронную"""
    for task in sync_queue:
        await async_queue.put(task)
        print(f"  Добавлена задача: {task.id} (приоритет: {task.priority})")


async def main():
    with LoggingContext("Инициализация системы"):
        print("\n1. Создание синхронной очереди задач...")
        sync_queue = create_tasks_queue()
        print(f"   Создано задач: {len(sync_queue)}")

        print("\n2. Создание асинхронной очереди...")
        async_queue = AsyncTaskQueue()
        await fill_async_queue(sync_queue, async_queue)
        print(f"   Задач в асинхронной очереди: {async_queue.qsize()}")

        print("\n3. Настройка обработчиков...")
        handlers = [
            PriorityHandler(),
            PrintHandler(),
            LoggingHandler(),
        ]
        print(f"   Зарегистрировано обработчиков: {len(handlers)}")

        print("\n4. Запуск асинхронного исполнителя...")
        executor = TaskExecutor(queue=async_queue, handlers=handlers, num_workers=3)

    await executor.start()
    await async_queue.join()
    await executor.stop(graceful=True)

    print("\nРЕЗУЛЬТАТЫ ВЫПОЛНЕНИЯ:")
    print(f"  Всего добавлено задач: {async_queue.total_added}")
    print(f"  Успешно обработано: {executor.processed_count}")
    print(f"  Ошибок: {executor.error_count}")


if __name__ == "__main__":
    asyncio.run(main())
