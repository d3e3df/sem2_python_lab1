# Лабораторная работа №3. Очередь задач: итераторы и генераторы

## Цель работы

Научиться реализовывать пользовательские коллекции и ленивую обработку задач.

## Реализация

Разработан класс `TaskQueue` — очередь задач с поддержкой итерации и ленивой фильтрации.

### Основные возможности

- Хранение задач (объектов `Task` из второй лабораторной)
- Итерация по всем задачам (`for task in queue`)
- Ленивая фильтрация по любому условию
- Поддержка цепочек фильтров (`filter().filter()`)
- Повторный проход по фильтрам

### Технические решения

| Требование | Реализация |
|-----------|-----------|
| Использование генераторов | `yield` в `__iter__` и `filter()` |
| Отсутствие избыточного хранения | Фильтры не создают промежуточных списков |
| Корректная обработка StopIteration | Автоматически от генератора |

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
queue.add_task(Task("idn001", "Описание 1", priority="high", status="pending"))
queue.add_task(Task("idn002", "Описание 2", priority="low", status="pending"))
queue.add_task(Task("idn003", "Описание 3", priority="high", status="done"))

# Итерация по всем задачам
for task in queue:
    print(task.id)

# Ленивая фильтрация
high_priority = queue.filter(lambda t: t.priority == "high")
for task in high_priority:
    print(task.id)  # idn001, idn003

# Цепочка фильтров
ready_high = queue.filter(lambda t: t.priority == "high").filter(lambda t: t.is_ready)
for task in ready_high:
    print(task.id)  # idn001
```

### Запуск тестов

```bash
pytest tests/test_queue.py -v
```

### Совместимость

Очередь задач совместима со стандартными конструкциями Python:
- `for task in queue`
- `list(queue)`
- `len(queue)`

## Ключевые понятия для защиты

| Понятие | Объяснение |
|---------|-----------|
| **Генератор** | Функция с `yield`, возвращает значения по одному |
| **Ленивая фильтрация** | Проверка условий при итерации, а не заранее |
| **StopIteration** | Исключение, сигнализирующее о конце итерации |
| **Предикат** | Функция, возвращающая `True/False` для фильтрации |
| **Цепочки фильтров** | Последовательное применение нескольких условий через `and` |
