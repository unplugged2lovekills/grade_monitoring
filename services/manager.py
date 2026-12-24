"""Менеджер системы: управление студентами, преподавателями и аналитикой."""
import statistics
from typing import Any, Dict, Iterator, List, Optional

from models.student import Student
from models.teacher import Teacher
from utils.decorators import log_action
from utils.exceptions import (
    DuplicateIdError,
    InvalidGradeError,
    StudentNotFoundError,
)


def _validate_grade(grade: int) -> int:
    """Проверяет, что оценка — целое число от 1 до 5 (не bool)."""
    if isinstance(grade, bool) or not isinstance(grade, int) or not (1 <= grade <= 5):
        raise InvalidGradeError(
            f"Некорректная оценка {grade!r}. Допустимы целые числа от 1 до 5.",
        )
    return grade


class UniversityManager:
    """Управляет студентами, преподавателями, оценками и аналитикой."""

    def __init__(
        self,
        students: Optional[Dict[str, Student] | List[Student]] = None,
        teachers: Optional[Dict[str, Teacher] | List[Teacher]] = None,
    ) -> None:
        self.students: Dict[str, Student] = {}
        self.teachers: Dict[str, Teacher] = {}

        if isinstance(students, dict):
            for st in students.values():
                self.add_student(st)
        elif isinstance(students, list):
            for st in students:
                self.add_student(st)

        if isinstance(teachers, dict):
            for t in teachers.values():
                self.add_teacher(t)
        elif isinstance(teachers, list):
            for t in teachers:
                self.add_teacher(t)

    def add_student(self, student: Student) -> None:
        """Добавляет студента в словарь по номеру зачётной книжки."""
        if student.student_id in self.students:
            raise DuplicateIdError(
                f"Студент с ID '{student.student_id}' уже зарегистрирован.",
            )
        self.students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента по ID или выбрасывает StudentNotFoundError."""
        student = self.students.get(student_id)
        if student is None:
            raise StudentNotFoundError(f"Студент с ID '{student_id}' не найден.")
        return student

    def add_teacher(self, teacher: Teacher) -> None:
        """Добавляет преподавателя в словарь по email (в нижнем регистре)."""
        key = teacher.email.lower()
        if key in self.teachers:
            raise DuplicateIdError(
                f"Преподаватель с email '{teacher.email}' уже добавлен.",
            )
        self.teachers[key] = teacher

    def get_sorted_students(self, reverse: bool = False) -> List[Student]:
        """Возвращает отсортированный список студентов без передачи key в sorted()."""
        return sorted(self.students.values(), reverse=reverse)

    @log_action()
    def add_grade(self, student_id: str, subject: str, grade: int) -> float:
        """Добавляет оценку студенту и логирует операцию."""
        _validate_grade(grade)
        student = self.get_student(student_id)
        student.add_grade(subject, grade)
        return round(student.average_grade, 2)

    @log_action()
    def update_grade(
        self, student_id: str, subject: str, index: int, new_grade: int,
    ) -> float:
        """Изменяет оценку по индексу в списке оценок предмета и логирует операцию."""
        _validate_grade(new_grade)
        student = self.get_student(student_id)
        clean_subject = subject.strip()
        if clean_subject not in student.grades:
            raise ValueError(
                f"У студента '{student.full_name}' нет оценок по предмету "
                f"'{clean_subject}'.",
            )
        subj_grades = student.grades[clean_subject]
        if not (0 <= index < len(subj_grades)):
            raise IndexError(f"Индекс {index} выходит за пределы списка оценок.")
        subj_grades[index] = new_grade
        return round(student.average_grade, 2)

    @log_action()
    def remove_student(self, student_id: str) -> Student:
        """Удаляет студента по ID и логирует операцию."""
        if student_id not in self.students:
            raise StudentNotFoundError(
                f"Невозможно удалить: студент с ID '{student_id}' не найден.",
            )
        return self.students.pop(student_id)

    def iter_at_risk_students(self, threshold: float = 3.0) -> Iterator[Student]:
        """Генератор: лениво возвращает студентов со средним баллом ниже threshold."""
        for student in self.students.values():
            if student.average_grade < threshold:
                yield student

    def get_group_analytics(self) -> Dict[str, Dict[str, Any]]:
        """Формирует сводную аналитику по каждой группе."""
        grouped: Dict[str, List[Student]] = {}
        for student in self.students.values():
            grouped.setdefault(student.group, []).append(student)

        report: Dict[str, Dict[str, Any]] = {}
        for group_name, members in sorted(grouped.items()):
            all_grades: List[int] = []
            by_subject: Dict[str, List[int]] = {}

            for st in members:
                for subj, grades in st.grades.items():
                    all_grades.extend(grades)
                    by_subject.setdefault(subj, []).extend(grades)

            if not all_grades:
                report[group_name] = {
                    "students_count": len(members),
                    "median": None,
                    "stdev": None,
                    "best_subject": None,
                    "worst_subject": None,
                }
                continue

            median_val = round(statistics.median(all_grades), 2)
            stdev_val = (
                round(statistics.stdev(all_grades), 2)
                if len(all_grades) > 1 else 0.0
            )

            subject_avgs = {
                subj: sum(vals) / len(vals)
                for subj, vals in by_subject.items()
                if vals
            }
            best_subj = max(subject_avgs, key=lambda s: subject_avgs[s])
            worst_subj = min(subject_avgs, key=lambda s: subject_avgs[s])

            report[group_name] = {
                "students_count": len(members),
                "median": median_val,
                "stdev": stdev_val,
                "best_subject": {
                    "name": best_subj,
                    "average": round(subject_avgs[best_subj], 2),
                },
                "worst_subject": {
                    "name": worst_subj,
                    "average": round(subject_avgs[worst_subj], 2),
                },
            }

        return report