import csv
from pathlib import Path

from src.lab08.models import STUDENT_FIELDS, student_from_dict, student_to_dict

HEADER = STUDENT_FIELDS


def ensure_storage(path: str | Path) -> None:
    """Создаёт CSV-файл с заголовком (и недостающие каталоги), если файла ещё нет."""
    p = Path(path)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)


def load_students(path: str | Path) -> list[dict]:
    """Читает все записи студентов из CSV с проверкой заголовка и валидацией полей."""
    p = Path(path)
    with p.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or tuple(reader.fieldnames) != HEADER:
            raise ValueError(
                f"Неверный заголовок CSV: ожидалось {list(HEADER)}, получено {reader.fieldnames}"
            )

        students = []
        for line_no, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Строка {line_no}: обнаружены лишние колонки")

            raw_gpa = row.get("gpa")
            if not isinstance(raw_gpa, str) or not raw_gpa.strip():
                raise ValueError(
                    f"Строка {line_no}: gpa: ожидалось число, получено {raw_gpa!r}"
                )
            try:
                row["gpa"] = float(raw_gpa.strip())
            except ValueError as e:
                raise ValueError(
                    f"Строка {line_no}: gpa: ожидалось число, получено {raw_gpa!r}"
                ) from e

            try:
                students.append(student_from_dict(row))
            except ValueError as e:
                raise ValueError(f"Строка {line_no}: {e}") from e

    return students


def save_students(path: str | Path, students: list[dict]) -> None:
    """Перезаписывает CSV-файл целиком после валидации списка записей."""
    if not isinstance(students, (list, tuple)):
        raise ValueError(
            f"students: ожидался список записей, получено {type(students).__name__}"
        )

    rows = []
    for idx, student in enumerate(students, start=1):
        try:
            rows.append(student_to_dict(student))
        except ValueError as e:
            raise ValueError(f"Запись #{idx}: {e}") from e

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Возвращает всех студентов, при необходимости сортируя по fio или gpa."""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(
            f"sort_by: ожидалось None, 'fio' или 'gpa', получено {sort_by!r}"
        )

    students = load_students(path)
    if sort_by == "fio":
        return sorted(students, key=lambda s: s["fio"].casefold())
    if sort_by == "gpa":
        return sorted(students, key=lambda s: s["gpa"])
    return students


def add_student(path: str | Path, student: dict) -> None:
    """Валидирует и добавляет нового студента в CSV."""
    record = student_to_dict(student)
    ensure_storage(path)
    students = load_students(path)
    students.append(record)
    save_students(path, students)


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет всех студентов, у которых substr входит в fio без учёта регистра."""
    if not isinstance(substr, str):
        raise ValueError(
            f"substr: ожидалась строка, получено {type(substr).__name__}"
        )

    students = load_students(path)
    needle = substr.strip().casefold().replace("ё", "е")
    return [
        s
        for s in students
        if needle in s["fio"].casefold().replace("ё", "е")
    ]


def remove_student(path: str | Path, fio: str) -> int:
    """Удаляет все записи с точным совпадением fio и возвращает количество удалённых."""
    if not isinstance(fio, str) or not fio.strip():
        raise ValueError("fio: ожидалась непустая строка")

    students = load_students(path)
    target = fio.strip()
    kept = [s for s in students if s["fio"] != target]
    removed = len(students) - len(kept)

    if removed > 0:
        save_students(path, kept)
    return removed


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновляет поля первой записи с таким fio. Неизвестное поле -> KeyError."""
    if not isinstance(fio, str) or not fio.strip():
        raise ValueError("fio: ожидалась непустая строка")

    unknown = set(fields.keys()) - set(STUDENT_FIELDS)
    if unknown:
        raise KeyError(
            f"Неизвестные поля: {sorted(unknown)}, допустимые: {list(STUDENT_FIELDS)}"
        )

    students = load_students(path)
    target = fio.strip()
    for idx, student in enumerate(students):
        if student["fio"] == target:
            updated = {**student, **fields}
            students[idx] = student_to_dict(updated)
            save_students(path, students)
            return True

    return False