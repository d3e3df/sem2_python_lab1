"""Тесты для асинхронной очереди задач AsyncTaskQueue"""

import asyncio

import pytest

from src.async_task_queue import AsyncTaskQueue
from src.task import Task


@pytest.mark.asyncio
async def test_put_and_get():
    """Тест: добавление и извлечение одной задачи"""
    queue = AsyncTaskQueue()
    task = Task("test_1", "Тестовая задача", "medium", "pending")

    await queue.put(task)

    assert queue.qsize() == 1
    assert not queue.empty()

    retrieved = await queue.get()
    assert retrieved.id == "test_1"
    assert retrieved.description == "Тестовая задача"
    assert retrieved.priority == "medium"
    assert retrieved.status == "pending"

    queue.task_done()
    assert queue.qsize() == 0


@pytest.mark.asyncio
async def test_put_multiple_tasks():
    """Тест: добавление нескольких задач"""
    queue = AsyncTaskQueue()
    tasks = [
        Task("task_1", "Task 1", "low", "pending"),
        Task("task_2", "Task 2", "medium", "pending"),
        Task("task_3", "Task 3", "high", "pending"),
    ]

    for task in tasks:
        await queue.put(task)

    assert queue.qsize() == 3
    assert queue.total_added == 3


@pytest.mark.asyncio
async def test_get_order():
    """Тест: порядок извлечения задач"""
    queue = AsyncTaskQueue()

    await queue.put(Task("first", "First task", "low", "pending"))
    await queue.put(Task("second", "Second task", "low", "pending"))
    await queue.put(Task("third", "Third task", "low", "pending"))

    first = await queue.get()
    assert first.id == "first"
    queue.task_done()

    second = await queue.get()
    assert second.id == "second"
    queue.task_done()

    third = await queue.get()
    assert third.id == "third"
    queue.task_done()

    assert queue.qsize() == 0


@pytest.mark.asyncio
async def test_put_nowait():
    """Тест: добавление задачи без ожидания"""
    queue = AsyncTaskQueue()
    task = Task("test_1", "Test", "medium", "pending")

    queue.put_nowait(task)

    assert queue.qsize() == 1
    assert queue.total_added == 1


@pytest.mark.asyncio
async def test_put_nowait_queue_full():
    """Тест: put_nowait когда очередь заполнена"""
    from asyncio import QueueFull

    queue = AsyncTaskQueue(maxsize=2)
    task1 = Task("task_1", "Task 1", "medium", "pending")
    task2 = Task("task_2", "Task 2", "medium", "pending")
    task3 = Task("task_3", "Task 3", "medium", "pending")

    queue.put_nowait(task1)
    queue.put_nowait(task2)

    with pytest.raises(QueueFull):
        queue.put_nowait(task3)


@pytest.mark.asyncio
async def test_qsize():
    """Тест: получение размера очереди"""
    queue = AsyncTaskQueue()

    assert queue.qsize() == 0

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))
    assert queue.qsize() == 1

    await queue.put(Task("task_2", "Task 2", "medium", "pending"))
    assert queue.qsize() == 2

    await queue.get()
    assert queue.qsize() == 1


@pytest.mark.asyncio
async def test_empty():
    """Тест: проверка пустоты очереди"""
    queue = AsyncTaskQueue()

    assert queue.empty() is True

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))
    assert queue.empty() is False

    await queue.get()
    assert queue.empty() is True


@pytest.mark.asyncio
async def test_total_added():
    """Тест: счётчик добавленных задач"""
    queue = AsyncTaskQueue()

    assert queue.total_added == 0

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))
    assert queue.total_added == 1

    await queue.put(Task("task_2", "Task 2", "medium", "pending"))
    assert queue.total_added == 2

    queue.put_nowait(Task("task_3", "Task 3", "medium", "pending"))
    assert queue.total_added == 3

    await queue.get()
    await queue.get()
    await queue.get()
    assert queue.total_added == 3


@pytest.mark.asyncio
async def test_task_done():
    """Тест: отметка о выполнении задачи"""
    queue = AsyncTaskQueue()

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))
    await queue.get()

    queue.task_done()


@pytest.mark.asyncio
async def test_join_when_empty():
    """Тест: join на пустой очереди"""
    queue = AsyncTaskQueue()

    await asyncio.wait_for(queue.join(), timeout=1.0)


@pytest.mark.asyncio
async def test_join_waits_for_tasks():
    """Тест: join ждёт завершения задач"""
    queue = AsyncTaskQueue()

    for i in range(3):
        await queue.put(Task(f"task_{i}", f"Task {i}", "medium", "pending"))

    for _ in range(3):
        await queue.get()

    async def complete_tasks():
        await asyncio.sleep(0.1)
        for _ in range(3):
            queue.task_done()

    asyncio.create_task(complete_tasks())

    await asyncio.wait_for(queue.join(), timeout=1.0)


@pytest.mark.asyncio
async def test_join_with_partial_completion():
    """Тест: join когда обработаны не все задачи"""
    queue = AsyncTaskQueue()

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))
    await queue.put(Task("task_2", "Task 2", "medium", "pending"))

    await queue.get()
    await queue.get()

    queue.task_done()

    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(queue.join(), timeout=0.5)

    queue.task_done()

    await asyncio.wait_for(queue.join(), timeout=1.0)


@pytest.mark.asyncio
async def test_maxsize_limit():
    """Тест: ограничение максимального размера очереди"""
    queue = AsyncTaskQueue(maxsize=2)

    task1 = Task("task_1", "Task 1", "medium", "pending")
    task2 = Task("task_2", "Task 2", "medium", "pending")
    task3 = Task("task_3", "Task 3", "medium", "pending")

    await queue.put(task1)
    await queue.put(task2)

    put_task = asyncio.create_task(queue.put(task3))

    await asyncio.sleep(0.1)
    assert not put_task.done()

    await queue.get()
    queue.task_done()

    await asyncio.wait_for(put_task, timeout=1.0)
    assert queue.qsize() == 2


@pytest.mark.asyncio
async def test_maxsize_unlimited():
    """Тест: очередь без ограничений (maxsize=0)"""
    queue = AsyncTaskQueue(maxsize=0)

    for i in range(100):
        await queue.put(Task(f"task_{i}", f"Task {i}", "medium", "pending"))

    assert queue.qsize() == 100
    assert queue.total_added == 100


@pytest.mark.asyncio
async def test_get_from_empty_queue():
    """Тест: извлечение из пустой очереди (должно ждать)"""
    queue = AsyncTaskQueue()

    get_task = asyncio.create_task(queue.get())

    await asyncio.sleep(0.1)
    assert not get_task.done()

    await queue.put(Task("task_1", "Task 1", "medium", "pending"))

    result = await asyncio.wait_for(get_task, timeout=1.0)
    assert result.id == "task_1"

    queue.task_done()


@pytest.mark.asyncio
async def test_multiple_waiters():
    """Тест: несколько ожидающих get на пустой очереди"""
    queue = AsyncTaskQueue()

    waiters = [asyncio.create_task(queue.get()) for _ in range(3)]

    for i in range(3):
        await queue.put(Task(f"task_{i}", f"Task {i}", "medium", "pending"))

    results = await asyncio.gather(*waiters)
    assert len(results) == 3
    assert {r.id for r in results} == {"task_0", "task_1", "task_2"}

    for _ in range(3):
        queue.task_done()


@pytest.mark.asyncio
async def test_producer_consumer():
    """Тест: паттерн производитель-потребитель"""
    queue = AsyncTaskQueue()
    results = []

    # Потребитель
    async def consumer():
        for _ in range(5):
            task = await queue.get()
            results.append(task.id)
            queue.task_done()

    async def producer():
        for i in range(5):
            await queue.put(Task(f"task_{i}", f"Task {i}", "medium", "pending"))

    consumer_task = asyncio.create_task(consumer())
    await producer()
    await queue.join()
    await consumer_task

    assert len(results) == 5
    assert sorted(results) == ["task_0", "task_1", "task_2", "task_3", "task_4"]


@pytest.mark.asyncio
async def test_concurrent_put_and_get():
    """Тест: одновременное добавление и извлечение"""
    queue = AsyncTaskQueue()
    added = []
    removed = []

    async def producer():
        for i in range(10):
            task = Task(f"task_{i}", f"Task {i}", "medium", "pending")
            await queue.put(task)
            added.append(i)
            await asyncio.sleep(0.01)

    async def consumer():
        for _ in range(10):
            task = await queue.get()
            removed.append(int(task.id.split("_")[1]))
            queue.task_done()
            await asyncio.sleep(0.01)

    await asyncio.gather(producer(), consumer())

    assert len(added) == 10
    assert len(removed) == 10
    assert sorted(added) == sorted(removed)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--asyncio-mode=auto"])
