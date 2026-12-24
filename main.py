"""Консольное меню системы мониторинга успеваемости."""
from models.student import Student
from models.teacher import Teacher
from services.storage import DEFAULT_DATA_FILE, load_data, save_data
from utils.exceptions import UniversityError


def _print_menu() -> None:
    print("\n=== Система мониторинга и аналитики успеваемости ===")
    print("1. Добавить студента")
    print("2. Добавить преподавателя")
    print("3. Поставить оценку студенту")
    print("4. Изменить оценку студента")
    print("5. Удалить студента")
    print("6. Список студентов (сортировка по среднему баллу)")
    print("7. Студенты в зоне риска")
    print("8. Аналитика по группам")
    print("9. Список преподавателей")
    print("0. Сохранить и выйти")


def _read_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Введите целое число.")


def _read_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            return float(raw)
        except ValueError:
            print("Введите число (например, 3.0).")


def run_cli(data_path=DEFAULT_DATA_FILE) -> None:
    manager, loaded = load_data(data_path)
    if loaded:
        print(f"Данные загружены из '{data_path}'.")
    else:
        print(f"Файл '{data_path}' не найден — создан новый журнал.")

    while True:
        _print_menu()
        choice = input("Выберите пункт: ").strip()

        try:
            if choice == "1":
                full_name = input("ФИО: ")
                email = input("Email: ")
                student_id = input("Номер зачётной книжки (ID): ")
                group = input("Группа: ")
                student = Student(full_name, email, student_id, group)
                manager.add_student(student)
                print("Студент успешно добавлен.")

            elif choice == "2":
                full_name = input("ФИО: ")
                email = input("Email: ")
                department = input("Кафедра: ")
                subjects_raw = input("Дисциплины через запятую: ")
                subjects = [s.strip() for s in subjects_raw.split(",") if s.strip()]
                teacher = Teacher(full_name, email, department, subjects)
                manager.add_teacher(teacher)
                print("Преподаватель успешно добавлен.")

            elif choice == "3":
                student_id = input("ID студента: ").strip()
                subject = input("Предмет: ")
                grade = _read_int("Оценка (1–5): ")
                new_avg = manager.add_grade(student_id, subject, grade)
                print(f"Оценка добавлена. Новый средний балл: {new_avg}")

            elif choice == "4":
                student_id = input("ID студента: ").strip()
                subject = input("Предмет: ")
                index = _read_int("Индекс оценки (с 0): ")
                new_grade = _read_int("Новая оценка (1–5): ")
                new_avg = manager.update_grade(student_id, subject, index, new_grade)
                print(f"Оценка обновлена. Новый средний балл: {new_avg}")

            elif choice == "5":
                student_id = input("ID студента для удаления: ").strip()
                removed = manager.remove_student(student_id)
                print(f"Удалён: {removed.full_name} ({removed.student_id})")

            elif choice == "6":
                students = manager.get_sorted_students()
                if not students:
                    print("Список студентов пуст.")
                else:
                    for st in students:
                        print(" ", st, "| Оценки:", st.grades)

            elif choice == "7":
                threshold = _read_float("Порог среднего балла (по умолчанию 3.0): ")
                found = False
                for st in manager.iter_at_risk_students(threshold=threshold):
                    print(" ", st)
                    found = True
                if not found:
                    print(f"Студентов со средним баллом ниже {threshold} нет.")

            elif choice == "8":
                report = manager.get_group_analytics()
                if not report:
                    print("Нет данных для аналитики.")
                else:
                    for group_name, stats in report.items():
                        print(f"\nГруппа {group_name}:")
                        print(f"  Студентов: {stats['students_count']}")
                        print(f"  Медиана: {stats['median']}")
                        print(f"  Ст. отклонение: {stats['stdev']}")
                        print(f"  Лучший предмет: {stats['best_subject']}")
                        print(f"  Худший предмет: {stats['worst_subject']}")

            elif choice == "9":
                if not manager.teachers:
                    print("Список преподавателей пуст.")
                else:
                    for t in manager.teachers.values():
                        print(" ", t)

            elif choice == "0":
                save_data(manager, data_path)
                print(f"Данные сохранены в '{data_path}'. До встречи!")
                break

            else:
                print("Неизвестный пункт меню. Выберите число от 0 до 9.")

        except UniversityError as e:
            print(f"[Ошибка] {e}")
        except (ValueError, IndexError) as e:
            print(f"[Некорректные данные] {e}")


if __name__ == "__main__":
    run_cli()