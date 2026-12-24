"""Абстрактный базовый класс Person."""
import re
from abc import ABC, abstractmethod


class Person(ABC):
    """Базовый класс для студентов и преподавателей."""

    EMAIL_PATTERN = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")

    def __init__(self, full_name: str, email: str) -> None:
        self.full_name = full_name
        self.email = email

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("ФИО не может быть пустым.")
        self._full_name = value.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if not isinstance(value, str) or not re.match(
                self.EMAIL_PATTERN, value.strip()):
            raise ValueError(f"Некорректный формат email: {value}")
        self._email = value.strip()

    @abstractmethod
    def get_role(self) -> str:
        """Возвращает роль (Студент / Преподаватель)."""

    def __str__(self) -> str:
        return f"{self.get_role()}: {self.full_name} ({self.email})"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(full_name={self.full_name!r}, "
            f"email={self.email!r})"
        )
