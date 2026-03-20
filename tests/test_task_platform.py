import pytest

from src.generator_source import GeneratorSource
from src.protocols import TaskSource
from src.task import Task
from src.task_platform import TaskPlatform


class TestTaskPlatform:
    def test_add_source_valid_source(self) -> None:
        """Добавление валидного источника"""
        platform: TaskPlatform = TaskPlatform()
        source: GeneratorSource = GeneratorSource(5)

        platform.add_source(source)

        assert platform.source_count == 1

    def test_add_source_invalid_source(self) -> None:
        """Добавление невалидного источника"""
        platform: TaskPlatform = TaskPlatform()
        invalid_source: str = "not a source"

        with pytest.raises(TypeError):
            platform.add_source(invalid_source)  # type: ignore

    def test_collect_all_tasks_from_multiple_sources(self) -> None:
        """Сбор задач из нескольких источников"""
        platform: TaskPlatform = TaskPlatform()
        platform.add_source(GeneratorSource(2))
        platform.add_source(GeneratorSource(3))

        tasks: list[Task] = platform.collect_all_tasks()

        assert len(tasks) == 5

    def test_isinstance_check_on_valid_source(self) -> None:
        """Проверка isinstance с валидным источником"""
        source: GeneratorSource = GeneratorSource(3)

        assert isinstance(source, TaskSource)

    def test_isinstance_check_on_invalid_source(self) -> None:
        """Тест: проверка isinstance с невалидным объектом"""
        invalid: str = "not a source"

        assert not isinstance(invalid, TaskSource)
