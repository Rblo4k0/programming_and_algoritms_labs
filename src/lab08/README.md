# Лаба №8

## Структура модулей

Модель `Student` — словарь без классов с ключами `STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")`: непустые строки `fio` и `group`, дата `YYYY-MM-DD` (существующая и не в будущем) и `gpa` в диапазоне `0..5` (`int`/`float`, не `bool`).

* **`src/lab08/models.py`** — модель и операции над записью:
  * `validate_student(rec)` — проверяет набор ключей и корректность всех полей (`ValueError` при ошибке).
  * `make_student(fio, birthdate, group, gpa)` — создаёт провалидированную запись и приводит `gpa` к `float`.
  * `student_age(rec, today=None)` — считает полных лет на дату `today` (по умолчанию `date.today()`).
  * `format_student(rec)` — форматирует запись в строку `Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30`.
  * `student_to_dict(rec)` — валидирует запись и возвращает её независимую копию.
  * `student_from_dict(d)` — проверяет входной словарь и десериализует его в запись.
* **`src/lab08/serialize.py`** — работа с JSON:
  * `students_to_json(students, path)` — валидирует список записей и сохраняет в JSON (`ensure_ascii=False, indent=2`).
  * `students_from_json(path)` — читает JSON-массив и прогоняет записи через `student_from_dict`.

**Политика обработки битых записей (`skip`):** в `students_from_json` некорректные записи пропускаются, а в консоль выводится их количество, номера и причины ошибок.

---

## Примеры JSON (до и после)

Вход (`data/lab08/students_input.json`, фрагмент):

```json
[
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2007-12-20",
    "group": "БИВТ-26-6-1",
    "gpa": 5
  }
]
```

Выход (`data/lab08/students_output.json` — `gpa` приведён к `float`):

```json
[
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2007-12-20",
    "group": "БИВТ-26-6-1",
    "gpa": 5.0
  }
]
```

В `data/lab08/students_bad.json` собраны битые кейсы (несуществующая дата `2003-02-30`, `gpa = 7`, `gpa = true`, пропущенный ключ).

---

## Команды запуска

Все команды запускаются из корневой директории проекта:

```bash
# Проверка модели, форматирования и валидации (неверная дата, gpa = 7)
python -m src.lab08.models

# Проверка сериализации/десериализации JSON (туда-обратно и битые записи)
python -m src.lab08.serialize
```

---

## Скриншоты работы

**Проверка модели и валидации (`src/lab08/models.py`):**  
Вывод запуска `python -m src.lab08.models` — создание корректной записи и срабатывание `ValueError` на неверную дату (`2003-02-30`) и `gpa = 7`.  
![models](/img/lab08/models.png 'models')

---

**Сериализация и десериализация JSON (`src/lab08/serialize.py`):**  
Вывод запуска `python -m src.lab08.serialize` — прогон корректных записей туда-обратно (`students_input.json` → `students_output.json`) и пропуск битых записей из `students_bad.json`.  
![serialize](/img/lab08/serialize.png 'serialize')

---

## Выводы

Модель `Student` реализована на словарях и функциях без `class`, с валидацией ключей, дат, типов (`bool`, `nan`) и диапазона `gpa` на входе. Политика `skip` в `students_from_json` позволяет пропустить битые записи, не теряя валидные данные и выводя все ошибки с номерами записей.