from dataclasses import dataclass
from typing import Any


@dataclass
class Task:
    """Представление задачи с идентификатором и данными"""

    id: str
    payload: Any
