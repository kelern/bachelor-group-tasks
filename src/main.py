"""Журнал проб нефти: точка входа и главное меню."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import Sample
from journal import LabJournal
import storage, ui


def main():
    journal = LabJournal.from_rows(storage.load_rows())
    items = [
        "1. Зарегистрировать пробу",
        "2. Найти пробу по номеру",
        "3. Проб скважины в порядке дат",
        "4. Внести результат измерения",
        "5. Заменить результат (с подтверждением)",
        "6. Удалить пробу",
        "7. Очередь проб без результата",
        "8. Сводка по скважинам",
        "9. Пробы вне диапазона плотности",
        "10. Последняя измеренная проба по скважинам",
        "11. Сравнить две пробы",
        "0. Выход",
    ]
    while True:
        ui.frame("ЖУРНАЛ ПРОБ НЕФТИ", items)
        changed = False
        try:
            cmd = input("Команда: ").strip()
            if cmd == "0":
                break
            elif cmd == "1":
                sid = ui.ask_text("Номер пробы: ")
                while journal.has_id(sid):
                    print("Ошибка: проба %s уже зарегистрирована, выберите другой номер." % sid)
                    sid = ui.ask_text("Номер пробы: ")
                s = Sample(sid, ui.ask_text("Скважина: "), ui.ask_date("Дата отбора (ГГГГ-ММ-ДД): "))
                journal.register(s)
                print("Зарегистрирована: %s" % s)
                changed = True
            elif cmd == "2":
                s = journal.find(ui.ask_text("Номер: "))
                print(s if s else "Проба не найдена.")
            elif cmd == "3":
                found = journal.history_of_well(ui.ask_text("Скважина: "))
                if not found:
                    print("Проб по скважине нет.")
                for s in found:
                    print(s)
            elif cmd == "4":
                s = journal.find(ui.ask_text("Номер: "))
                if not s:
                    raise ValueError("проба не найдена")
                if not s.is_pending():
                    raise ValueError("результат уже записан; для замены используйте команду 5")
                s.set_result(ui.ask_positive("Плотность, кг/м3: "))
                print("Результат записан: %d кг/м3." % s.density)
                changed = True
            elif cmd == "5":
                s = journal.find(ui.ask_text("Номер: "))
                if not s:
                    raise ValueError("проба не найдена")
                if s.density is None:
                    raise ValueError("результата ещё нет; сначала внесите измерение (команда 4)")
                if ui.confirm("Заменить результат %d кг/м3?" % s.density):
                    s.replace_result(ui.ask_positive("Новая плотность, кг/м3: "))
                    print("Результат заменён: %d кг/м3." % s.density)
                    changed = True
                else:
                    print("Замена отменена.")
            elif cmd == "6":
                sid = ui.ask_text("Номер: ")
                if not journal.find(sid):
                    raise ValueError("проба не найдена")
                if ui.confirm("Удалить пробу %s?" % sid):
                    journal.delete(sid)
                    print("Проба удалена.")
                    changed = True
                else:
                    print("Удаление отменено.")
            elif cmd == "7":
                q = journal.pending_queue()
                if not q:
                    print("Все пробы обработаны.")
                for s in q:
                    print(s)
            elif cmd == "8":
                stats = journal.stats_by_well()
                for well in sorted(stats):
                    st = stats[well]
                    if st["min"] is None:
                        print("%s: проб %d, измерений 0, нет измерений"
                              % (well, st["probes"]))
                    else:
                        print("%s: проб %d, измерений %d, мин %d кг/м3, макс %d кг/м3, средняя %.1f кг/м3"
                              % (well, st["probes"], st["measured"],
                                 st["min"], st["max"], st["avg"]))
            elif cmd == "9":
                lo = ui.ask_int("Нижняя граница, кг/м3: ")
                hi = ui.ask_int("Верхняя граница, кг/м3: ")
                found = journal.out_of_range(lo, hi)
                if not found:
                    print("Все измеренные пробы внутри диапазона.")
                for s in found:
                    print(s)
            elif cmd == "10":
                last = journal.last_measured()
                if not last:
                    print("Измеренных проб нет.")
                for well in sorted(last):
                    print("%s: %s" % (well, last[well]))
            elif cmd == "11":
                diff = journal.compare(ui.ask_text("Номер первой пробы: "),
                                       ui.ask_text("Номер второй пробы: "))
                print("Разность плотностей (вторая - первая): %d кг/м3" % diff)
            else:
                print("Нет такой команды.")
                continue
            if changed:
                storage.save_rows(journal.to_rows())
                print("Сохранено в data/state.csv.")
        except ValueError as e:
            print("Операция отклонена: %s. Прежние данные сохранены." % e)
        except SystemExit:
            break


if __name__ == "__main__":
    main()