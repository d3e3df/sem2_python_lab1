import pytest

from src.task import Task
from src.task_queue import LazyFilterIterator, TaskIterator, TaskQueue


class TestTaskQueue:
    """Тесты для TaskQueue"""

    def test_add_task(self) -> None:
        """Добавление одной задачи"""
        queue = TaskQueue()
        task = Task("idn001", "Описание")

        queue.add_task(task)

        assert len(queue) == 1

    def test_add_tasks(self) -> None:
        """Добавление нескольких задач"""
        queue = TaskQueue()
        tasks = [
            Task("idn001", "Описание1"),
            Task("idn002", "Описание2"),
        ]

        queue.add_tasks(tasks)

        assert len(queue) == 2

    def test_iteration_over_queue(self) -> None:
        """Итерация по очереди через for"""
        queue = TaskQueue()
        tasks = [
            Task("idn001", "Описание1"),
            Task("idn002", "Описание2"),
        ]
        queue.add_tasks(tasks)

        result = []
        for task in queue:
            result.append(task.id)

        assert result == ["idn001", "idn002"]

    def test_iteration_multiple_times(self) -> None:
        """Повторный обход очереди"""
        queue = TaskQueue()
        queue.add_task(Task("idn001", "Описание"))

        first_pass = [task.id for task in queue]
        second_pass = [task.id for task in queue]

        assert first_pass == ["idn001"]
        assert second_pass == ["idn001"]

    def test_len_returns_correct_count(self) -> None:
        """__len__ возвращает правильное количество"""
        queue = TaskQueue()
        assert len(queue) == 0

        queue.add_task(Task("idn001", "Описание"))
        assert len(queue) == 1

        queue.add_task(Task("idn002", "Описание"))
        assert len(queue) == 2

    def test_empty_queue_iteration(self) -> None:
        """Итерация по пустой очереди"""
        queue = TaskQueue()
        result = [task for task in queue]
        assert result == []

    def test_filter_returns_lazy_iterator(self) -> None:
        """filter возвращает LazyFilterIterator"""
        queue = TaskQueue()
        queue.add_task(Task("idn001", "Описание"))

        result = queue.filter(lambda t: True)

        assert isinstance(result, LazyFilterIterator)

    def test_filter_by_status(self) -> None:
        """Фильтрация по статусу"""
        queue = TaskQueue()
        queue.add_tasks(
            [
                Task("idn001", "Описание1", status="pending"),
                Task("idn002", "Описание2", status="done"),
                Task("idn003", "Описание3", status="pending"),
            ]
        )

        filtered = queue.filter(lambda t: t.status == "pending")
        result = [task.id for task in filtered]

        assert result == ["idn001", "idn003"]

    def test_filter_by_priority(self) -> None:
        """Фильтрация по приоритету"""
        queue = TaskQueue()
        queue.add_tasks(
            [
                Task("idn001", "Описание1", priority="high"),
                Task("idn002", "Описание2", priority="low"),
                Task("idn003", "Описание3", priority="high"),
            ]
        )

        filtered = queue.filter(lambda t: t.priority == "high")
        result = [task.id for task in filtered]

        assert result == ["idn001", "idn003"]

    def test_filter_by_is_ready(self) -> None:
        """Фильтрация по готовности к выполнению"""
        queue = TaskQueue()
        task1 = Task("idn001", "Описание1", status="pending")
        task2 = Task("idn002", "Описание2", status="done")
        task3 = Task("idn003", "Описание3", status="pending")
        queue.add_tasks([task1, task2, task3])

        filtered = queue.filter(lambda t: t.is_ready)
        result = [task.id for task in filtered]

        assert result == ["idn001", "idn003"]

    def test_multiple_filters_chain(self) -> None:
        """Цепочка фильтров"""
        queue = TaskQueue()
        queue.add_tasks(
            [
                Task("idn001", "Описание1", priority="high", status="pending"),
                Task("idn002", "Описание2", priority="low", status="pending"),
                Task("idn003", "Описание3", priority="high", status="done"),
            ]
        )

        high_priority = queue.filter(lambda t: t.priority == "high")
        ready_high_priority = high_priority.filter(lambda t: t.is_ready)
        result = [task.id for task in ready_high_priority]

        assert result == ["idn001"]


class TestTaskIterator:
    """Тесты для TaskIterator"""

    def test_iterator_raises_stop_iteration(self) -> None:
        """Итератор выбрасывает StopIteration в конце"""
        tasks = [Task("idn001", "Описание")]
        iterator = TaskIterator(tasks)

        assert next(iterator).id == "idn001"

        with pytest.raises(StopIteration):
            next(iterator)

    def test_iterator_works_with_empty_list(self) -> None:
        """Итератор для пустого списка сразу выбрасывает StopIteration"""
        iterator = TaskIterator([])

        with pytest.raises(StopIteration):
            next(iterator)


class TestLazyFilterIterator:
    """Тесты для LazyFilterIterator"""

    def test_filter_iterator_skips_non_matching(self) -> None:
        """Фильтр пропускает неподходящие задачи"""
        tasks = [
            Task("idn001", "Описание1", priority="low"),
            Task("idn002", "Описание2", priority="high"),
            Task("idn003", "Описание3", priority="low"),
        ]

        filtered = LazyFilterIterator(tasks, lambda t: t.priority == "high")
        result = [task.id for task in filtered]

        assert result == ["idn002"]

    def test_filter_iterator_no_matches(self) -> None:
        """Фильтр без подходящих задач возвращает пустой результат"""
        tasks = [Task("idn001", "Описание", priority="low")]

        filtered = LazyFilterIterator(tasks, lambda t: t.priority == "high")
        result = [task.id for task in filtered]

        assert result == []

    def test_filter_iterated_multiple_times(self) -> None:
        """Повторная итерация по фильтру"""
        tasks = [Task("idn001", "Описание", priority="high")]
        filtered = LazyFilterIterator(tasks, lambda t: t.priority == "high")

        first_pass = [task.id for task in filtered]
        second_pass = [task.id for task in filtered]

        assert first_pass == ["idn001"]
        assert second_pass == ["idn001"]
