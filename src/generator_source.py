from src.task import Task


class GeneratorSource:
    """Источник задач, генерируемых программно"""

    def __init__(self, count: int) -> None:
        self.count: int = count

    def get_tasks(self) -> list[Task]:
        """Генерирует указанное количество задач"""
        tasks: list[Task] = []
        for i in range(self.count):
            tasks.append(Task(id=f"task_{i}", payload={"index": i}))
        return tasks
