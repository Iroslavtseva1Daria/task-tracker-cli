#!/usr/bin/env bash
# Демонстрация работы task-tracker-cli
set -e

echo "=== 1. Справка ==="
python main.py --help

echo "=== 2. Режим process с фильтрами ==="
python main.py -i data/input.json -o data/output.json --mode process --min-priority 5 --status pending --sort priority

echo "=== 3. Режим process, подробный вывод ==="
python main.py -i data/input.json -o data/output.json --mode process -v --tag python

echo "=== 4. Режим analyze ==="
python main.py -i data/input.json --mode analyze --min-priority 3 --sort priority

echo "=== 5. Режим stats ==="
python main.py -i data/input.json --mode stats

echo "=== 6. Негативные сценарии ==="
python main.py -i missing.json || echo "код выхода: $?"
python main.py -i data/ || echo "код выхода: $?"
echo "{ битый json" > data/broken.json
python main.py -i data/broken.json || echo "код выхода: $?"
