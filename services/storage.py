"""Сохранение и загрузка данных в JSON."""
import json
from pathlib import Path
from typing import Any, Dict, Tuple

from models.student import Student
from models.teacher import Teacher
from services.manager import UniversityManager

DEFAULT_DATA_FILE = Path("data.json")


class UniversityEncoder(json.JSONEncoder):
    """Сериализует объекты Student, Teacher и UniversityManager в словари с '__type__'."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, Student):
            return {
                "__type__": "Student",
                "full_name": obj.full_name,
                "email": obj.email,
                "student_id": obj.student_id,
                "group": obj.group,
                "grades": obj.grades,
            }
        if isinstance(obj, Teacher):
            return {
                "__type__": "Teacher",
                "full_name": obj.full_name,
                "email": obj.email,
                "department": obj.department,
                "subjects": obj.subjects,
            }
        if isinstance(obj, UniversityManager):
            return {
                "__type__": "UniversityManager",
                "students": list(obj.students.values()),
                "teachers": list(obj.teachers.values()),
            }
        return super().default(obj)


def university_decoder(dct: Dict[str, Any]) -> Any:
    """Восстанавливает объекты классов из словарей с ключом '__type__'."""
    obj_type = dct.get("__type__")
    if obj_type == "Student":
        return Student(
            full_name=dct["full_name"],
            email=dct["email"],
            student_id=dct["student_id"],
            group=dct["group"],
            grades=dct.get("grades"),
        )
    if obj_type == "Teacher":
        return Teacher(
            full_name=dct["full_name"],
            email=dct["email"],
            department=dct["department"],
            subjects=dct.get("subjects"),
        )
    if obj_type == "UniversityManager":
        return UniversityManager(
            students=dct.get("students", []),
            teachers=dct.get("teachers", []),
        )
    return dct


def save_data(
    manager: UniversityManager,
    file_path: Path | str = DEFAULT_DATA_FILE,
) -> None:
    """Сохраняет состояние UniversityManager в JSON-файл."""
    path = Path(file_path)
    with path.open("w", encoding="utf-8") as file:
        json.dump(manager, file, cls=UniversityEncoder, ensure_ascii=False, indent=2)


def load_data(file_path: Path | str = DEFAULT_DATA_FILE) -> Tuple[
    UniversityManager,
    bool,
]:
    """
    Загружает состояние из JSON-файла, если он существует.
    Возвращает кортеж (менеджер, был_ли_найден_файл).
    """
    path = Path(file_path)
    if not path.exists():
        return UniversityManager(), False

    with path.open("r", encoding="utf-8") as file:
        loaded = json.load(file, object_hook=university_decoder)

    if isinstance(loaded, UniversityManager):
        return loaded, True

    return UniversityManager(), False