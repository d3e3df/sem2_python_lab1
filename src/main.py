import json

from src.api_source import ApiStubSource
from src.file_source import FileSource
from src.generator_source import GeneratorSource
from src.task_platform import TaskPlatform


def main() -> None:
    # Создаем тестовый файл
    test_data = [
        {"id": "file_1", "payload": {"name": "test1"}},
        {"id": "file_2", "payload": {"name": "test2"}},
    ]
    with open("test_tasks.json", "w", encoding="utf-8") as f:
        json.dump(test_data, f)

    # Создаем платформу
    platform = TaskPlatform()

    # Создаем источники
    file_source = FileSource("test_tasks.json")
    gen_source = GeneratorSource(3)
    api_source = ApiStubSource()

    # Регистрируем источники
    print("\n--- Регистрация источников ---")
    try:
        platform.add_source(file_source)
        platform.add_source(gen_source)
        platform.add_source(api_source)
        print(f"Зарегистрировано источников: {platform.source_count}")
    except TypeError as e:
        print(f"Ошибка: {e}")

    # Собираем все задачи
    print("\n--- Сбор задач ---")
    tasks = platform.collect_all_tasks()
    for task in tasks:
        print(f"  [{task.id}] payload={task.payload}")

    print(f"\nВсего задач: {len(tasks)}")


if __name__ == "__main__":
    main()
