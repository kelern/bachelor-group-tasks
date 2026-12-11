"""Класс коллекции: лабораторный журнал проб."""

from models import Sample


class LabJournal:
    """Журнал проб: регистрация, результаты, сводки."""

    def __init__(self):
        self._samples = {}  # sample_id -> Sample

    # --- обязательные методы коллекции ---

    def has_id(self, sample_id: str) -> bool:
        """Проверка уникальности номера до создания объекта."""
        return sample_id.strip() in self._samples

    def register(self, sample: Sample) -> None:
        """Метод 4. Зарегистрировать пробу с уникальным номером."""
        if sample.sample_id in self._samples:
            raise ValueError("проба %s уже зарегистрирована" % sample.sample_id)
        self._samples[sample.sample_id] = sample

    def find(self, sample_id: str) -> "Sample | None":
        """Метод 5. Найти карточку по номеру."""
        return self._samples.get(sample_id.strip())

    def history_of_well(self, well_id: str) -> list:
        """Метод 6. История проб скважины в порядке дат."""
        return sorted((s for s in self._samples.values() if s.well_id == well_id.strip()),
                      key=lambda s: (s.date, s.sample_id))

    def delete(self, sample_id: str) -> "Sample":
        """Метод 7. Удалить ошибочную пробу (подтверждение запрашивает интерфейс)."""
        sid = sample_id.strip()
        if sid not in self._samples:
            raise ValueError("проба %s не найдена" % sid)
        return self._samples.pop(sid)

    def pending_queue(self) -> list:
        """Метод 8. Очередь проб без результата от старых к новым."""
        return sorted((s for s in self._samples.values() if s.is_pending()),
                      key=lambda s: (s.date, s.sample_id))

    def stats_by_well(self) -> dict:
        """Метод 9. По каждой скважине: число проб и измерений, мин, макс, средняя."""
        result = {}
        for s in self._samples.values():
            st = result.setdefault(s.well_id, {"probes": 0, "measured": 0,
                                               "values": []})
            st["probes"] += 1
            if s.density is not None:
                st["measured"] += 1
                st["values"].append(s.density)
        for st in result.values():
            if st["values"]:
                st["min"] = min(st["values"])
                st["max"] = max(st["values"])
                st["avg"] = sum(st["values"]) / len(st["values"])
            else:
                st["min"] = st["max"] = st["avg"] = None
            del st["values"]
        return result

    def out_of_range(self, lo: int, hi: int) -> list:
        """Метод 10. Измеренные пробы вне диапазона [lo, hi] (границы входят)."""
        lo, hi = int(lo), int(hi)
        if lo > hi:
            raise ValueError("нижняя граница больше верхней")
        return sorted((s for s in self._samples.values()
                       if s.density is not None and not (lo <= s.density <= hi)),
                      key=lambda s: (s.date, s.sample_id))

    def last_measured(self) -> dict:
        """Метод 11. По каждой скважине последняя измеренная проба;
        при одной дате выбрать больший номер пробы."""
        result = {}
        for s in self._samples.values():
            if s.density is None:
                continue
            cur = result.get(s.well_id)
            if cur is None or (s.date, s.sample_id) > (cur.date, cur.sample_id):
                result[s.well_id] = s
        return result

    def compare(self, sample_id1: str, sample_id2: str) -> int:
        """Метод 12. Разность плотностей второй и первой пробы."""
        s1, s2 = self.find(sample_id1), self.find(sample_id2)
        if s1 is None or s2 is None:
            raise ValueError("одна из проб не найдена")
        if s1.density is None or s2.density is None:
            raise ValueError("сравнивать можно только измеренные пробы")
        return s2.density - s1.density

    # --- служебные операции ---

    def all_samples(self) -> list:
        return list(self._samples.values())

    # --- загрузка и сохранение ---

    @classmethod
    def from_rows(cls, rows: list) -> "LabJournal":
        j = cls()
        for row in rows:
            j.register(Sample.from_row(row))
        return j

    def to_rows(self) -> list:
        return [s.to_row() for s in self._samples.values()]