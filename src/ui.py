"""Терминальный интерфейс """

import re
from datetime import date


def frame(title, items):
    width = max([len(title)] + [len(i) for i in items]) + 4
    print("+" + "-" * (width - 2) + "+")
    print("|" + title.center(width - 2) + "|")
    for it in items:
        print("|" + (" " + it).ljust(width - 2) + "|")
    print("+" + "-" * (width - 2) + "+")


def ask_date(prompt):
    """Календарная дата ГГГГ-ММ-ДД с проверкой формата и реального существования"""
    while True:
        s = input(prompt).strip()
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", s)
        if not m:
            print("Ошибка: дата должна быть в формате ГГГГ-ММ-ДД, например 2026-11-01")
            continue
        try:
            date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            print("Ошибка: такой даты не существует в календаре")
            continue
        return s


def ask_text(prompt, allow_empty=False):
    """Не пустая строка."""
    while True:
        s = input(prompt).strip()
        if s or allow_empty:
            return s
        print("Ошибка: значение не должно быть пустым")


def ask_int(prompt):
    while True:
        try:
            return int(input(prompt).strip())
        except ValueError:
            print("Ошибка: ожидалось целое число")


def ask_positive(prompt):
    """Положительное целое."""
    while True:
        v = ask_int(prompt)
        if v > 0:
            return v
        print("Ошибка: значение должно быть положительным")


def confirm(prompt):
    """Запрос подтверждения д/н с повтором при неверном ответе"""
    while True:
        s = input(prompt + " (д/н): ").strip().lower()
        if s == "д":
            return True
        if s == "н":
            return False
        print("Ошибка: введите д (да) или н (нет)")
