from typing import Callable, Iterator

from src.task import Task


class TaskQueue:
    """Очередь задач. Поддерживает итерацию и ленивую фильтрацию."""

    def __init__(self) -> None:
        """Создает пустую очередь задач"""
        self._tasks: list[Task] = []

    def add_task(self, task: Task) -> None:
        """Добавляет одну задачу в очередь"""
        self._tasks.append(task)

    def add_tasks(self, tasks: list[Task]) -> None:
        """Добавляет несколько задач в очередь"""
        self._tasks.extend(tasks)

    def __len__(self) -> int:
        """Возвращает количество задач в очереди"""
        return len(self._tasks)

    def __iter__(self) -> Iterator[Task]:
        """Генератор для итерации по всем задачам"""
        for task in self._tasks:
            yield task

    def filter(self, predicate: Callable[[Task], bool]) -> "FilteredTaskQueue":
        """Возвращает ленивый фильтр в виде отдельной коллекции"""
        return FilteredTaskQueue(self._tasks, predicate)


class FilteredTaskQueue:
    """Коллекция отфильтрованных задач"""

    def __init__(self, tasks: list[Task], predicate: Callable[[Task], bool]) -> None:
        self._tasks = tasks
        self._predicate = predicate

    def __iter__(self) -> Iterator[Task]:
        """Генератор для ленивой фильтрации"""
        for task in self._tasks:
            if self._predicate(task):
                yield task

    def filter(self, predicate: Callable[[Task], bool]) -> "FilteredTaskQueue":
        """Создает новый фильтр поверх существующего"""

        def combined_predicate(task: Task) -> bool:
            return self._predicate(task) and predicate(task)

        return FilteredTaskQueue(self._tasks, combined_predicate)
