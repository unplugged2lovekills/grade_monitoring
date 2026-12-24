"""Кастомные исключения системы мониторинга успеваемости."""


class UniversityError(Exception):
    """Базовое исключение системы."""


class InvalidGradeError(UniversityError):
    """Некорректная оценка (должна быть от 1 до 5)."""


class StudentNotFoundError(UniversityError):
    """Студент не найден."""


class DuplicateIdError(UniversityError):
    """Повторяющийся номер зачётной книжки."""
    