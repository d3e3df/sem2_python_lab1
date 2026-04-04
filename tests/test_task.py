from datetime import datetime, timedelta

import pytest

from src.exceptions import (InvalidDescriptionError, InvalidIdError,
                            InvalidPriorityError, InvalidStatusError)
from src.task import Task


class TestIdValidation:
    """Тесты валидации идентификатора через IdDescriptor"""

    def test_id_empty(self) -> None:
        """Пустой id вызывает ошибку"""
        with pytest.raises(InvalidIdError, match="не может быть пустым"):
            Task("", "Описание")

    def test_id_space(self) -> None:
        """Id из пробелов вызывает ошибку"""
        with pytest.raises(InvalidIdError, match="не может быть пустым"):
            Task("   ", "Описание")

    def test_id_too_short(self) -> None:
        """Id короче 3 символов вызывает ошибку"""
        with pytest.raises(InvalidIdError, match="минимум 3 символа"):
            Task("ab", "Описание")

    def test_id_not_string(self) -> None:
        """Id не строка вызывает ошибку"""
        with pytest.raises(InvalidIdError, match="должен быть строкой"):
            Task(72, "Описание")  # type: ignore

    def test_id_cannot_be_changed(self) -> None:
        """Id нельзя изменить после создания"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidIdError, match="Нельзя изменить id"):
            task.id = "idn002"


class TestDescriptionValidation:
    """Тесты валидации описания через NonEmptyStringDescriptor"""

    def test_description_empty(self) -> None:
        """Пустое описание вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidDescriptionError, match="не может быть пустым"):
            task.description = ""

    def test_description_space(self) -> None:
        """Описание из пробелов вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidDescriptionError, match="не может быть пустым"):
            task.description = "   "

    def test_description_not_string(self) -> None:
        """Описание не строка вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidDescriptionError, match="должен быть строкой"):
            task.description = 123  # type: ignore


class TestPriorityValidation:
    """Тесты валидации приоритета через PriorityDescriptor"""

    def test_valid_priorities(self) -> None:
        """Допустимые значения приоритета"""
        task = Task("idn001", "Описание")

        task.priority = "low"
        assert task.priority == "low"

        task.priority = "medium"
        assert task.priority == "medium"

        task.priority = "high"
        assert task.priority == "high"

    def test_invalid_priority(self) -> None:
        """Недопустимый приоритет вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidPriorityError, match="должен быть одним из"):
            task.priority = "ultra"

    def test_priority_not_string(self) -> None:
        """Приоритет не строка вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidPriorityError, match="должен быть строкой"):
            task.priority = 1  # type: ignore


class TestStatusValidation:
    """Тесты валидации статуса через StatusDescriptor"""

    def test_valid_statuses(self) -> None:
        """Допустимые значения статуса"""
        task = Task("idn001", "Описание")

        task.status = "pending"
        assert task.status == "pending"

        task.status = "in_progress"
        assert task.status == "in_progress"

        task.status = "done"
        assert task.status == "done"

    def test_invalid_status(self) -> None:
        """Недопустимый статус вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidStatusError, match="должен быть одним из"):
            task.status = "cancelled"

    def test_status_not_string(self) -> None:
        """Статус не строка вызывает ошибку"""
        task = Task("idn001", "Описание")

        with pytest.raises(InvalidStatusError, match="должен быть строкой"):
            task.status = 1  # type: ignore


class TestComputedProperties:
    """Тесты вычисляемых свойств"""

    def test_is_ready_true_when_pending(self) -> None:
        """is_ready = True при статусе pending"""
        task = Task("idn001", "Описание", status="pending")
        assert task.is_ready is True

    def test_is_ready_false_when_in_progress(self) -> None:
        """is_ready = False при статусе in_progress"""
        task = Task("idn001", "Описание", status="in_progress")
        assert task.is_ready is False

    def test_is_ready_false_when_done(self) -> None:
        """is_ready = False при статусе done"""
        task = Task("idn001", "Описание", status="done")
        assert task.is_ready is False

    def test_is_overdue_false_for_new_task(self) -> None:
        """Новая задача не просрочена"""
        task = Task("idn001", "Описание")
        assert task.is_overdue is False

    def test_is_overdue_false_for_done_task(self) -> None:
        """Завершенная задача не просрочена, даже если старая"""
        task = Task("idn001", "Описание", status="done")
        # Подменяем created_at на старую дату
        task._created_at = datetime.now() - timedelta(days=10)

        assert task.is_overdue is False

    def test_is_overdue_true_7_days(self) -> None:
        """Задача старше 7 дней и не завершена - просрочена"""
        task = Task("idn001", "Описание", status="pending")
        task._created_at = datetime.now() - timedelta(days=10)

        assert task.is_overdue is True
