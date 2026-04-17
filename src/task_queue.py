from typing import Callable, Iterator

from src.task import Task


class TaskQueue:
    """Очередь задач. Поддерживает итерацию и ленивую фильтрацию."""

    def __init__(self) -> None:
        """Создает пустую очередь задач"""
        self._tasks: list[Task] = []

    def add_task(self, task: Task) -> None:
        """Добавляет задачу в очередь"""
        self._tasks.append(task)

    def add_tasks(self, tasks: list[Task]) -> None:
        """Добавляет несколько задач в очередь"""
        self._tasks.extend(tasks)

    def __len__(self) -> int:
        """Возвращает количество задач в очереди"""
        return len(self._tasks)

    def __iter__(self) -> Iterator[Task]:
        """Возвращает итератор по всем задачам"""
        return TaskIterator(self._tasks)

    def filter(self, predicate: Callable[[Task], bool]) -> "LazyFilterIterator":
        """Возвращает ленивый итератор с фильтрацией"""
        return LazyFilterIterator(self._tasks, predicate)


class TaskIterator:
    """Итератор для очереди задач"""

    def __init__(self, tasks: list[Task]) -> None:
        self._tasks = tasks
        self._index = 0

    def __iter__(self) -> "TaskIterator":
        return TaskIterator(self._tasks)

    def __next__(self) -> Task:
        """Возвращает следующую задачу"""
        if self._index >= len(self._tasks):
            raise StopIteration
        task = self._tasks[self._index]
        self._index += 1
        return task


class LazyFilterIterator:
    """Ленивый итератор для фильтрации задач"""

    def __init__(self, tasks: list[Task], predicate: Callable[[Task], bool]) -> None:
        self._tasks = tasks
        self._predicate = predicate
        self._index = 0

    def __iter__(self) -> "LazyFilterIterator":
        return LazyFilterIterator(self._tasks, self._predicate)

    def __next__(self) -> Task:
        """Ищет следующую задачу, удовлетворяющую предикату"""
        while self._index < len(self._tasks):
            task = self._tasks[self._index]
            self._index += 1
            if self._predicate(task):
                return task
        raise StopIteration

    def filter(self, predicate: Callable[[Task], bool]) -> "LazyFilterIterator":
        """Создает новый ленивый фильтр поверх существующего"""

        def combined_predicate(t: Task) -> bool:
            return self._predicate(t) and predicate(t)

        return LazyFilterIterator(self._tasks, combined_predicate)
