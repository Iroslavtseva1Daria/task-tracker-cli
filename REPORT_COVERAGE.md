# Отчёт о покрытии (ЛР №12)

Всего тестов: 50, все проходят.

## Вывод coverage report

```
Name                                           Stmts   Miss  Cover
------------------------------------------------------------------
main.py                                          149     14    91%
src/tasktrackercli/__init__.py                     4      0   100%
src/tasktrackercli/analyzers/__init__.py           2      0   100%
src/tasktrackercli/analyzers/analyzer.py          31      0   100%
src/tasktrackercli/decorators/__init__.py          2      0   100%
src/tasktrackercli/decorators/tools.py            33      0   100%
src/tasktrackercli/factories/__init__.py           2      0   100%
src/tasktrackercli/factories/transformers.py      26      0   100%
src/tasktrackercli/logger.py                      18      0   100%
src/tasktrackercli/pipeline/__init__.py            2      0   100%
src/tasktrackercli/pipeline/processor.py          23      0   100%
------------------------------------------------------------------
TOTAL                                            292     14    95%
```

## Анализ

Хуже всего покрыт `main.py` (91%). В нём не выполняются в основном обработчики редких ошибок
(нет прав на чтение, неверная кодировка, часть ошибок записи) и запуск через
`if __name__ == "__main__"`, потому что тесты вызывают `main()` напрямую.
