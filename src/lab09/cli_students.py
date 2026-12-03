import argparse
import sys

from src.lab08.models import format_student, make_student
from src.lab09.group import add_student, find_students, list_students, remove_student, update_student

DEFAULT_DB = "data/lab09/students.csv"


def _parse_gpa(raw: str) -> float:
    """Преобразует строковый аргумент --gpa в float."""
    try:
        return float(raw.strip())
    except ValueError as e:
        raise ValueError(f"gpa: ожидалось число, получено {raw!r}") from e


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cli_students",
        description="Управление базой студентов в CSV (CRUD)",
    )
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        help=f"Путь к CSV-файлу хранилища (по умолчанию {DEFAULT_DB})",
    )

    db_sub = argparse.ArgumentParser(add_help=False)
    db_sub.add_argument("--db", default=argparse.SUPPRESS, help=argparse.SUPPRESS)

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add", parents=[db_sub], help="Добавить нового студента")
    p_add.add_argument("--fio", required=True, help="ФИО студента")
    p_add.add_argument("--birthdate", required=True, help="Дата рождения (YYYY-MM-DD)")
    p_add.add_argument("--group", required=True, help="Учебная группа")
    p_add.add_argument("--gpa", required=True, help="Средний балл (0..5)")

    p_list = subparsers.add_parser("list", parents=[db_sub], help="Вывести список студентов")
    p_list.add_argument(
        "--sort",
        choices=["fio", "gpa"],
        default=None,
        help="Поле сортировки (fio или gpa)",
    )

    p_find = subparsers.add_parser(
        "find", parents=[db_sub], help="Найти студентов по подстроке в ФИО"
    )
    p_find.add_argument("--q", required=True, help="Подстрока для поиска")

    p_remove = subparsers.add_parser(
        "remove", parents=[db_sub], help="Удалить записи по точному ФИО"
    )
    p_remove.add_argument("--fio", required=True, help="Точное ФИО для удаления")

    p_update = subparsers.add_parser(
        "update", parents=[db_sub], help="Обновить поля первой записи по ФИО"
    )
    p_update.add_argument("--fio", required=True, help="Точное ФИО студента")
    p_update.add_argument("--gpa", default=None, help="Новый средний балл (0..5)")
    p_update.add_argument("--group", default=None, help="Новая группа")
    p_update.add_argument("--birthdate", default=None, help="Новая дата рождения (YYYY-MM-DD)")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            student = make_student(
                args.fio,
                args.birthdate,
                args.group,
                _parse_gpa(args.gpa),
            )
            add_student(args.db, student)
            print(f"Добавлен: {format_student(student)}")

        elif args.command == "list":
            students = list_students(args.db, sort_by=args.sort)
            if not students:
                print("Список студентов пуст.")
            else:
                for s in students:
                    print(format_student(s))

        elif args.command == "find":
            found = find_students(args.db, args.q)
            if not found:
                print("Студенты не найдены.")
            else:
                for s in found:
                    print(format_student(s))

        elif args.command == "remove":
            deleted = remove_student(args.db, args.fio)
            print(f"Удалено записей: {deleted}")

        elif args.command == "update":
            fields = {}
            if args.gpa is not None:
                fields["gpa"] = _parse_gpa(args.gpa)
            if args.group is not None:
                fields["group"] = args.group
            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate

            if not fields:
                raise ValueError(
                    "Не переданы поля для обновления (укажите --gpa, --group или --birthdate)"
                )

            if update_student(args.db, args.fio, **fields):
                print("Запись обновлена.")
            else:
                print("Студент с указанным ФИО не найден.")

    except (ValueError, KeyError, OSError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())