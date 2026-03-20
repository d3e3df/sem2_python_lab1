import json

from src.task import Task


class FileSource:
    """Источник задач из json файла"""

    def __init__(self, filename: str) -> None:
        self.filename: str = filename

    def get_tasks(self) -> list[Task]:
        """Читает задачи из json файла и возвращает список"""
        with open(self.filename, "r", encoding="utf-8") as f:
            data: list[dict] = json.load(f)

        tasks: list[Task] = []
        for item in data:
            tasks.append(Task(id=item["id"], payload=item.get("payload", {})))
        return tasks
