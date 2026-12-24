"""Класс Student."""
from typing import Dict, List

from models.person import Person
from utils.exceptions import InvalidGradeError


class Student(Person):
    """Класс, представляющий студента."""

    def __init__(
        self,
        full_name: str,
        email: str,
        student_id: str,
        group: str,
        grades: Dict[str, List[int]] | None = None,
    ) -> None:
        super().__init__(full_name, email)
        if not isinstance(student_id, str) or not student_id.strip():
            raise ValueError("Номер зачётной книжки не может быть пустым.")
        if not isinstance(group, str) or not group.strip():
            raise ValueError("Название группы не может быть пустым.")

        self.student_id: str = student_id.strip()
        self.group: str = group.strip()
        self.grades: Dict[str, List[int]] = (
            {subj: list(vals) for subj, vals in grades.items()}
            if grades is not None else {}
        )

    def get_role(self) -> str:
        return "Студент"

    def add_grade(self, subject: str, grade: int) -> None:
        """Добавляет оценку по предмету с проверкой диапазона 1–5."""
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("Название предмета не может быть пустым.")
        if isinstance(grade, bool) or not isinstance(grade, int) or not (
                1 <= grade <= 5):
            raise InvalidGradeError(
                f"Некорректная оценка {grade!r} по предмету '{subject}'. "
                f"Ожидается целое число от 1 до 5.",
            )
        clean_subject = subject.strip()
        self.grades.setdefault(clean_subject, []).append(grade)

    @property
    def average_grade(self) -> float:
        """Возвращает средний балл студента по всем предметам."""
        all_grades = [
            grade
            for subj_grades in self.grades.values()
            for grade in subj_grades
        ]
        if not all_grades:
            return 0.0
        return sum(all_grades) / len(all_grades)

    def __str__(self) -> str:
        return (
            f"{super().__str__()} | Зачётка: {self.student_id} | "
            f"Группа: {self.group} | Ср. балл: {self.average_grade:.2f}"
        )

    def __repr__(self) -> str:
        return (
            f"Student(full_name={self.full_name!r}, email={self.email!r}, "
            f"student_id={self.student_id!r}, group={self.group!r}, "
            f"grades={self.grades!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Student):
            return NotImplemented
        return self.average_grade == other.average_grade

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Student):
            return NotImplemented
        return self.average_grade < other.average_grade