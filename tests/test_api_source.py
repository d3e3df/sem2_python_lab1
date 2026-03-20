from src.api_source import ApiStubSource
from src.task import Task


class TestApiStubSource:
    def test_get_tasks_returns_list(self) -> None:
        """API заглушка возвращает список задач"""
        source: ApiStubSource = ApiStubSource()
        tasks: list[Task] = source.get_tasks()

        assert len(tasks) == 3
        assert isinstance(tasks[0], Task)

    def test_get_tasks_returns_ids(self) -> None:
        """Задачи имеют правильные id"""
        source: ApiStubSource = ApiStubSource()
        tasks: list[Task] = source.get_tasks()

        assert tasks[0].id == "api_1"
        assert tasks[1].id == "api_2"
        assert tasks[2].id == "api_3"
