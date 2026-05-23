# Лабораторная работа №4

## Асинхронный исполнитель задач

### Описание

Асинхронная система обработки задач с возможностью параллельной обработки через пул воркеров.

### Структура проекта

```
src/
├── task.py                 # Модель задачи 
├── task_queue.py          # Синхронная очередь
├── async_task_queue.py    # Асинхронная очередь
├── handlers.py            # Обработчики задач (контракт + реализации)
├── executor.py            # Исполнитель с пулом воркеров
└── logging_context.py     # Контекстные менеджеры для логирования

tests/
└── test_async_task_queue.py  # Тесты для асинхронной очереди
```

### Запуск

```bash
# Демонстрация работы
python main_lab4.py

# Запуск тестов
pytest tests/test_async_task_queue.py -v

# Запуск всех тестов
pytest tests/ -v
```

### Основные компоненты

| Компонент | Назначение |
|-----------|-----------|
| `AsyncTaskQueue` | Асинхронная очередь на основе `asyncio.Queue` |
| `TaskHandler` | Контракт обработчика (Protocol) |
| `TaskExecutor` | Исполнитель с пулом воркеров |
| `LoggingContext` | Контекстный менеджер для замера времени |

### Пример использования

```python
# Создаём очередь и добавляем задачи
queue = AsyncTaskQueue()
await queue.put(Task("1", "Задача", "medium", "pending"))

# Создаём обработчики
handlers = [PrintHandler(), PriorityHandler()]

# Запускаем исполнителя с 3 воркерами
executor = TaskExecutor(queue, handlers, num_workers=3)
await executor.start()
await queue.join()
await executor.stop()
```