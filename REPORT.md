# Отчёт по ЛР №10

**Автор:** Ярославцева Дарья, группа ИТ-4
**Репозиторий:** https://github.com/Iroslavtseva1Daria/task-tracker-cli

## 1. Вариант и предметная область
Вариант ЛР 8: Closure_2 — Task Tracker (задачи). Тип данных на входе: список словарей (`list[dict]`).

## 2. Формат входных данных
Выбран `.json`, потому что задача — запись из нескольких полей (название, приоритет, статус, теги), которую плоский `.txt` не передаёт.

## 3. Аргументы CLI

| Аргумент | Тип | Обязательный | По умолчанию | Описание |
|----------|-----|--------------|--------------|----------|
| `-i`, `--input` | str | да | — | входной JSON-файл |
| `-o`, `--output` | str | нет | `data/output.json` | выходной файл |
| `-m`, `--mode` | choices | нет | `process` | `process`, `analyze`, `stats` |
| `-v`, `--verbose` | флаг | нет | выкл. | подробный вывод шагов |
| `--min-priority` | int | нет | None | приоритет не ниже N |
| `--status` | choices | нет | None | `done` или `pending` |
| `--tag` | str | нет | None | задачи с указанным тегом |
| `--sort` | str | нет | None | сортировка по полю |
| `--reverse` | флаг | нет | выкл. | сортировка по убыванию |

## 4. История Git

```
* d555bad fix: detect directory input before reading file
* 3a0f3d6 docs: add repository link to README
*   fbee4ac merge: feature/cli
|\  
| * 52f6b9d feat: add CLI interface with argparse and file IO
|/  
*   2eddedd merge: feature/refactoring
|\  
| * 944fb53 test: add unit tests for factories, pipeline and CLI
| * 8172b38 refactor: split LR8 code into modular package
|/  
* 3867cd5 chore: initialize project with gitignore and license
```

## 5. Тесты

```
test_call_applies_and_records (test_analyzers.TestTaskAnalyzer.test_call_applies_and_records) ... ok
test_history_is_copy (test_analyzers.TestTaskAnalyzer.test_history_is_copy) ... ok
test_len (test_analyzers.TestTaskAnalyzer.test_len) ... ok
test_str (test_analyzers.TestTaskAnalyzer.test_str) ... ok
test_counts_calls (test_decorators.TestCountCalls.test_counts_calls) ... ok
test_returns_value (test_decorators.TestLogCalls.test_returns_value) ... ok
test_raises_after_limit (test_decorators.TestRetry.test_raises_after_limit) ... ok
test_succeeds_after_failures (test_decorators.TestRetry.test_succeeds_after_failures) ... ok
test_composes_filters (test_factories.TestCreatePipeline.test_composes_filters) ... ok
test_empty_pipeline_returns_data (test_factories.TestCreatePipeline.test_empty_pipeline_returns_data) ... ok
test_keeps_only_done (test_factories.TestDoneFilter.test_keeps_only_done) ... ok
test_keeps_only_pending (test_factories.TestDoneFilter.test_keeps_only_pending) ... ok
test_empty_input (test_factories.TestPriorityFilter.test_empty_input) ... ok
test_filters_correctly (test_factories.TestPriorityFilter.test_filters_correctly) ... ok
test_reverse (test_factories.TestSortTransformer.test_reverse) ... ok
test_sorts_by_priority (test_factories.TestSortTransformer.test_sorts_by_priority) ... ok
test_by_tag (test_factories.TestTagFilter.test_by_tag) ... ok
test_empty_pipeline_keeps_data (test_pipeline.TestTaskPipeline.test_empty_pipeline_keeps_data) ... ok
test_iter_gives_steps (test_pipeline.TestTaskPipeline.test_iter_gives_steps) ... ok
test_len_counts_steps (test_pipeline.TestTaskPipeline.test_len_counts_steps) ... ok
test_process_applies_steps_in_order (test_pipeline.TestTaskPipeline.test_process_applies_steps_in_order) ... ok
----------------------------------------------------------------------
Ran 21 tests in 0.001s
System.Management.Automation.RemoteException
OK
```

## 6. Негативные сценарии

| Сценарий | Команда | Сообщение | Код |
|----------|---------|-----------|-----|
| Успех | `python main.py -i data/input.json --mode stats` | статистика по задачам | 0 |
| Нет файла | `python main.py -i missing.json` | Ошибка: файл 'missing.json' не существует. Проверьте путь (см. --help). | 1 |
| Это папка | `python main.py -i data` | Ошибка: 'data' — это папка, а не файл. Укажите путь к файлу. | 1 |
| Пустой файл | `python main.py -i data/empty.json` | Предупреждение: файл пустой — работаю с пустым списком задач. | 0 |
| Битый JSON | `python main.py -i data/broken.json` | Ошибка: файл содержит некорректный JSON (строка 1). | 3 |
| Нет прав на запись | `python main.py -i data/input.json -o C:\Windows\System32\out.json` | Ошибка: нет прав на запись. Выберите другую папку (-o). | 2 |

## 7. Журнал data/app.log

```
[2026-12-20 16:24:57] [INFO] Аргументы: {'input': 'data/broken.json', 'output': 'C:\\Users\\PC\\Downloads\\task-tracker-cli\\data\\output.json', 'mode': 'process', 'verbose': False, 'min_priority': None, 'status': None, 'tag': None, 'sort': None, 'reverse': False}
[2026-12-20 16:24:57] [ERROR] Битый JSON в data\broken.json: Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)
[2026-12-20 16:24:57] [ERROR] Завершение с ошибкой: не удалось загрузить data\broken.json
[2026-12-20 16:25:04] [INFO] Запуск task-tracker-cli версии 1.0.0
[2026-12-20 16:25:04] [INFO] Аргументы: {'input': 'data/input.json', 'output': 'C:\\Windows\\System32\\out.json', 'mode': 'process', 'verbose': False, 'min_priority': None, 'status': None, 'tag': None, 'sort': None, 'reverse': False}
[2026-12-20 16:25:04] [INFO] Загружен файл: data/input.json (6 задач, 1251 символов)
[2026-12-20 16:25:04] [WARNING] Фильтры не заданы, данные не изменяются
[2026-12-20 16:25:04] [INFO] Сохранение результата в C:\Windows\System32\out.json
[2026-12-20 16:25:04] [ERROR] Нет прав на запись: C:\Windows\System32\out.json
[2026-12-20 16:25:04] [ERROR] Завершение: ошибка записи
```