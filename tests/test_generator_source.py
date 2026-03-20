from src.generator_source import GeneratorSource
from src.task import Task


class TestGeneratorSource:
    def test_get_tasks_count(self) -> None:
        """Проверка количества задач"""
        source: GeneratorSource = GeneratorSource(7)
        tasks: list[Task] = source.get_tasks()

        assert len(tasks) == 7

    def test_get_tasks_ids(self) -> None:
        """Проверка id"""
        source: GeneratorSource = GeneratorSource(3)
        tasks: list[Task] = source.get_tasks()

        assert tasks[0].id == "task_0"
        assert tasks[1].id == "task_1"
        assert tasks[2].id == "task_2"
