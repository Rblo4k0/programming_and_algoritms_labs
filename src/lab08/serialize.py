import json
from pathlib import Path

from .models import student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Сохраняет список записей студентов в JSON-файл."""
    if not isinstance(students, (list, tuple)):
        raise ValueError(
            f"students: ожидался список записей, получено {type(students).__name__}"
        )

    data = []
    for idx, student in enumerate(students, start=1):
        try:
            data.append(student_to_dict(student))
        except ValueError as e:
            raise ValueError(f"Запись #{idx}: {e}")

    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str | Path) -> list[dict]:
    """Читает список студентов из JSON, пропуская битые записи (политика skip)."""
    in_path = Path(path)
    with in_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    if not isinstance(raw, list):
        raise ValueError(
            f"JSON должен содержать список записей, получено {type(raw).__name__}"
        )

    students = []
    errors = []

    for idx, item in enumerate(raw, start=1):
        try:
            students.append(student_from_dict(item))
        except ValueError as e:
            errors.append(f"Запись #{idx}: {e}")

    if errors:
        print(f"Пропущено битых записей: {len(errors)}")
        for err in errors:
            print(f"  - {err}")

    return students


if __name__ == "__main__":
    from .models import format_student

    students = students_from_json("data/lab08/students_input.json")
    for s in students:
        print(format_student(s))

    students_to_json(students, "data/lab08/students_output.json")
    reloaded = students_from_json("data/lab08/students_output.json")
    print("Совпадают после round-trip:", students == reloaded)
    print("Возвращается копия:", student_to_dict(students[0]) is not students[0])

    print("\nЧтение файла с битыми записями (students_bad.json):")
    valid = students_from_json("data/lab08/students_bad.json")
    print("Принято корректных записей:", len(valid))