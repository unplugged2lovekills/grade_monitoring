"""Класс Teacher."""
from typing import List

from models.person import Person


class Teacher(Person):
    """Класс, представляющий преподавателя."""

    def __init__(
        self,
        full_name: str,
        email: str,
        department: str,
        subjects: List[str],
    ) -> None:
        super().__init__(full_name, email)

        if not isinstance(department, str) or not department.strip():
            raise ValueError("Название кафедры не может быть пустым.")

        self.department: str = department.strip()
        self.subjects: List[str] = (
            [s.strip() for s in subjects if isinstance(s, str) and s.strip()]
            if subjects is not None else []
        )

    def get_role(self) -> str:
        return "Преподаватель"

    def __str__(self) -> str:
        subjects_str = ", ".join(self.subjects) if self.subjects else "—"
        return (
            f"{super().__str__()} | Кафедра: {self.department} | "
            f"Дисциплины: {subjects_str}"
        )

    def __repr__(self) -> str:
        return (
            f"Teacher(full_name={self.full_name!r}, email={self.email!r}, "
            f"department={self.department!r}, subjects={self.subjects!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Teacher):
            return NotImplemented
        return self.email == other.email

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Teacher):
            return NotImplemented
        return self.full_name < other.full_name