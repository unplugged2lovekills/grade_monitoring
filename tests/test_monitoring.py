import tempfile
import unittest
from pathlib import Path

from models.student import Student
from models.teacher import Teacher
from services.manager import UniversityManager
from services.storage import load_data, save_data
from utils.exceptions import DuplicateIdError, InvalidGradeError, StudentNotFoundError


class TestUniversityMonitoring(unittest.TestCase):
    """Юнит-тесты ключевой логики системы мониторинга успеваемости."""

    def setUp(self) -> None:
        # Средний балл: (5+5+5+3+4) / 5 = 4.4
        self.s_high = Student(
            full_name="Иванов Иван",
            email="ivanov@edu.ru",
            student_id="ЗК-101",
            group="ИВТ-21",
            grades={"Матан": [5, 5, 5], "Питон": [3, 4]},
        )
        # Средний балл: (5+3+2+2) / 4 = 3.0
        self.s_low = Student(
            full_name="Петрова Анна",
            email="petrova@edu.ru",
            student_id="ЗК-102",
            group="ИВТ-21",
            grades={"Матан": [5, 3], "Питон": [2, 2]},
        )

    def test_average_grade_and_sorting(self) -> None:
        self.assertAlmostEqual(self.s_high.average_grade, 4.4)
        self.assertAlmostEqual(self.s_low.average_grade, 3.0)

        manager = UniversityManager([self.s_high, self.s_low])
        sorted_students = manager.get_sorted_students()
        self.assertEqual(sorted_students, [self.s_low, self.s_high])

    def test_invalid_grade_raises_error_for_0_and_10(self) -> None:
        manager = UniversityManager([self.s_high])
        for bad_grade in (0, 10, -1, 6):
            with self.subTest(grade=bad_grade):
                with self.assertRaises(InvalidGradeError):
                    manager.add_grade("ЗК-101", "Питон", bad_grade)

    def test_manager_exceptions_and_at_risk_generator(self) -> None:
        manager = UniversityManager([self.s_high, self.s_low])

        with self.assertRaises(DuplicateIdError):
            manager.add_student(
                Student("Дубль", "dubl@edu.ru", "ЗК-101", "ИВТ-21"),
            )

        with self.assertRaises(StudentNotFoundError):
            manager.get_student("UNKNOWN")

        # При пороге 3.0 студент с баллом ровно 3.0 не ниже порога;
        # при пороге 3.5 в зоне риска окажется s_low (3.0)
        self.assertEqual(list(manager.iter_at_risk_students(threshold=3.0)), [])
        self.assertEqual(
            list(manager.iter_at_risk_students(threshold=3.5)),
            [self.s_low],
        )

    def test_group_analytics(self) -> None:
        manager = UniversityManager([self.s_high, self.s_low])
        report = manager.get_group_analytics()

        self.assertIn("ИВТ-21", report)
        stats = report["ИВТ-21"]
        self.assertEqual(stats["students_count"], 2)
        self.assertIsNotNone(stats["median"])
        self.assertIsNotNone(stats["stdev"])
        self.assertEqual(stats["best_subject"]["name"], "Матан")
        self.assertEqual(stats["worst_subject"]["name"], "Питон")

    def test_json_save_and_load_restores_objects(self) -> None:
        teacher = Teacher(
            full_name="Смирнов А.В.",
            email="smirnov@edu.ru",
            department="Математики",
            subjects=["Матан"],
        )
        manager = UniversityManager([self.s_high, self.s_low], [teacher])

        with tempfile.TemporaryDirectory() as tmp_dir:
            json_path = Path(tmp_dir) / "data.json"
            save_data(manager, json_path)
            loaded_manager, found = load_data(json_path)

            self.assertTrue(found)
            self.assertIsInstance(loaded_manager, UniversityManager)

            restored_student = loaded_manager.get_student("ЗК-101")
            self.assertIsInstance(restored_student, Student)
            self.assertAlmostEqual(restored_student.average_grade, 4.4)

            restored_teacher = loaded_manager.teachers["smirnov@edu.ru"]
            self.assertIsInstance(restored_teacher, Teacher)
            self.assertEqual(restored_teacher.department, "Математики")


if __name__ == "__main__":
    unittest.main()