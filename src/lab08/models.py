from datetime import date, datetime

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def _parse_iso_date(value: object, field: str) -> date:
    """Проверяет формат YYYY-MM-DD и существование даты."""
    if (
        not isinstance(value, str)
        or len(value) != 10
        or value[4] != "-"
        or value[7] != "-"
    ):
        raise ValueError(
            f"{field}: ожидалась строка формата YYYY-MM-DD, получено {value!r}"
        )

    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{field}: несуществующая дата {value!r}")


def validate_student(rec: dict) -> None:
    """Проверяет набор ключей и значения всех полей записи студента."""
    if not isinstance(rec, dict):
        raise ValueError(
            f"запись: ожидался dict, получено {type(rec).__name__}"
        )

    keys = set(rec.keys())
    expected = set(STUDENT_FIELDS)
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(keys - expected)
        details = []
        if missing:
            details.append(f"не хватает {missing}")
        if extra:
            details.append(f"лишние {extra}")
        raise ValueError(f"ключи записи: {'; '.join(details)}")

    for field in ("fio", "group"):
        val = rec[field]
        if not isinstance(val, str) or not val.strip():
            raise ValueError(
                f"{field}: ожидалась непустая строка, получено {val!r}"
            )

    b_date = _parse_iso_date(rec["birthdate"], "birthdate")
    if b_date > date.today():
        raise ValueError(
            f"birthdate: дата не может быть в будущем, получено {rec['birthdate']!r}"
        )

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError(
            f"gpa: ожидалось число (int или float, не bool), получено {gpa!r}"
        )
    if not (0 <= gpa <= 5):
        raise ValueError(
            f"gpa: ожидалось значение в диапазоне 0..5, получено {gpa!r}"
        )


def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    """Создаёт и валидирует запись студента."""
    rec = {
        "fio": fio,
        "birthdate": birthdate,
        "group": group,
        "gpa": gpa,
    }
    validate_student(rec)
    return {
        "fio": fio.strip(),
        "birthdate": birthdate,
        "group": group.strip(),
        "gpa": float(gpa),
    }


def student_age(rec: dict, today: date | str | None = None) -> int:
    """Возвращает полное число лет студента на дату today (по умолчанию сегодня)."""
    validate_student(rec)
    b_date = date.fromisoformat(rec["birthdate"])

    if today is None:
        ref_date = date.today()
    elif isinstance(today, str):
        ref_date = _parse_iso_date(today, "today")
    elif isinstance(today, date) and not isinstance(today, datetime):
        ref_date = today
    else:
        raise ValueError(
            f"today: ожидался date, str или None, получено {type(today).__name__}"
        )

    if b_date > ref_date:
        raise ValueError(
            f"дата рождения {rec['birthdate']!r} позже даты расчёта {ref_date.isoformat()!r}"
        )

    had_birthday = (ref_date.month, ref_date.day) >= (b_date.month, b_date.day)
    return ref_date.year - b_date.year - (0 if had_birthday else 1)


def _age_word(age: int) -> str:
    """Подбирает склонение слова 'год' для возраста."""
    if 11 <= age % 100 <= 14:
        return "лет"
    last = age % 10
    if last == 1:
        return "год"
    if 2 <= last <= 4:
        return "года"
    return "лет"


def format_student(rec: dict) -> str:
    """Форматирует запись в строку вида 'Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30'."""
    validate_student(rec)
    parts = rec["fio"].strip().split()
    if len(parts) > 1:
        initials = "".join(f"{p[0].upper()}." for p in parts[1:])
        short_fio = f"{parts[0]} {initials}"
    else:
        short_fio = parts[0]

    age = student_age(rec)
    return (
        f"{short_fio} ({rec['group'].strip()}), "
        f"{age} {_age_word(age)}, GPA {rec['gpa']:.2f}"
    )


def student_to_dict(rec: dict) -> dict:
    """Возвращает провалидированную копию записи для сериализации."""
    validate_student(rec)
    return {
        "fio": rec["fio"].strip(),
        "birthdate": rec["birthdate"],
        "group": rec["group"].strip(),
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    """Десериализует словарь в запись студента с валидацией и приведением gpa к float."""
    validate_student(d)
    return {
        "fio": d["fio"].strip(),
        "birthdate": d["birthdate"],
        "group": d["group"].strip(),
        "gpa": float(d["gpa"]),
    }


if __name__ == "__main__":
    s = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
    print("Создана запись:", s)
    print("Формат:", format_student(s))
    print("Возраст до ДР (на 2026-05-13):", student_age(s, date(2026, 5, 13)))

    try:
        make_student("Иванов Иван", "2003-02-30", "БИВТ-26-6-1", 4.5)
    except ValueError as e:
        print("Ошибка даты -> ValueError:", e)

    try:
        make_student("Иванов Иван", "2007-05-14", "БИВТ-26-6-1", 7)
    except ValueError as e:
        print("Ошибка gpa -> ValueError:", e)