import json

from src.file_source import FileSource
from src.task import Task


class TestFileSource:
    def test_get_tasks_returns_list(self, tmp_path) -> None:
        """Задачи из файла"""
        test_file = tmp_path / "tasks.json"
        test_data: list[dict] = [
            {"id": "test_1", "payload": {"data": "value1"}},
            {"id": "test_2", "payload": {"data": "value2"}},
        ]
        test_file.write_text(json.dumps(test_data))

        source: FileSource = FileSource(str(test_file))
        tasks: list[Task] = source.get_tasks()

        assert len(tasks) == 2
        assert isinstance(tasks[0], Task)
        assert tasks[0].id == "test_1"
        assert tasks[0].payload == {"data": "value1"}

    def test_get_tasks_empty_file(self, tmp_path) -> None:
        """Чтение пустого файла"""
        test_file = tmp_path / "empty.json"
        test_file.write_text(json.dumps([]))

        source: FileSource = FileSource(str(test_file))
        tasks: list[Task] = source.get_tasks()

        assert tasks == []
