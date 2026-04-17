
# Лабораторная работа №3. Очередь задач: итераторы и генераторы

## Цель работы

Научиться реализовывать пользовательские коллекции и ленивую обработку задач.

## Реализация

Разработан класс `TaskQueue` — очередь задач с поддержкой итерации и ленивой фильтрации.

### Основные возможности

- Хранение задач (объектов `Task` из второй лабораторной)
- Итерация по всем задачам (`for task in queue`)
- Ленивая фильтрация по любому условию
- Поддержка цепочек фильтров
- Многократный проход по очереди и фильтрам

### Структура проекта

```
src/
├── task.py              # модель Task
├── descriptors.py       # дескрипторы
├── exceptions.py        # исключения
└── task_queue.py        # очередь задач

tests/
├── test_task.py         # тесты Task
└── test_queue.py        # тесты TaskQueue
```

### Пример использования

```python
from src.task import Task
from src.task_queue import TaskQueue

# Создаем очередь
queue = TaskQueue()

# Добавляем задачи
queue.add_task(Task("T001", "Описание 1", priority="high", status="pending"))
queue.add_task(Task("T002", "Описание 2", priority="low", status="pending"))
queue.add_task(Task("T003", "Описание 3", priority="high", status="done"))

# Итерация по всем задачам
for task in queue:
    print(task.id)

# Ленивая фильтрация
high_priority = queue.filter(lambda t: t.priority == "high")
for task in high_priority:
    print(task.id)  # T001, T003

# Цепочка фильтров
ready_high = queue.filter(lambda t: t.priority == "high").filter(lambda t: t.is_ready)
for task in ready_high:
    print(task.id)  # T001
```

## Запуск тестов

```bash
pytest tests/test_queue.py -v
```

## Технические решения

| Компонент | Назначение |
|-----------|-----------|
| `__iter__` | Поддержка итерации (`for task in queue`) |
| `__next__` | Выдача следующей задачи или `StopIteration` |
| `filter()` | Ленивый фильтр, возвращает итератор |
| `LazyFilterIterator` | Итератор с отложенной фильтрацией |
| Комбинация предикатов | Поддержка цепочек через `and` |

## Совместимость

Очередь задач совместима со стандартными конструкциями Python:
- `for task in queue`
- `list(queue)`
- `len(queue)`
