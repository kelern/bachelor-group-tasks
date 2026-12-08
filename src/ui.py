"""Терминальный интерфейс"""


def frame(title, items):
    width = max([len(title)] + [len(i) for i in items]) + 4
    print("+" + "-" * (width - 2) + "+")
    print("|" + title.center(width - 2) + "|")
    for it in items:
        print("|" + (" " + it).ljust(width - 2) + "|")
    print("+" + "-" * (width - 2) + "+")


def ask_int(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        raise ValueError("ожидалось целое число")


def ask_positive(prompt):
    v = ask_int(prompt)
    if v <= 0:
        raise ValueError("значение должно быть положительным")
    return v


def confirm(prompt):
    return input(prompt + " (д/н): ").strip().lower() == "д"
