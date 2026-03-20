from src.task import Task


class ApiStubSource:
    """Источник задач из API-заглушки"""

    def __init__(self, url: str = "https://api.example.com/tasks") -> None:
        self.url: str = url
        self._stub_response: list[dict] = [
            {"id": "api_1", "payload": {"data": "task1"}},
            {"id": "api_2", "payload": {"data": "task2"}},
            {"id": "api_3", "payload": {"data": "task3"}},
        ]

    def get_tasks(self) -> list[Task]:
        """Имитирует GET запрос к API и возвращает задачи"""
        tasks: list[Task] = []
        for item in self._stub_response:
            tasks.append(Task(id=item["id"], payload=item["payload"]))
        return tasks
