"""Проба: уникальный номер, скважина, дата отбора, плотность кг/м3"""
class Sample:

    def __init__(self, sample_id: str, well_id: str, date: str, density=None):
        self.sample_id = sample_id.strip()
        self.well_id = well_id.strip()
        self.date = date.strip()
        self.density = None if density in (None, "") else int(density)
        if self.density is not None and self.density <= 0:
            raise ValueError("плотность должна быть положительным числом кг/м3")

    #обязательные методы объекта 

    def set_result(self, density: int) -> None:
        """Метод 1Записать первое измерение плотности"""
        if self.density is not None:
            raise ValueError("результат уже записан; для замены используйте replace_result")
        density = int(density)
        if density <= 0:
            raise ValueError("плотность должна быть положительным числом кг/м3")
        self.density = density

    def replace_result(self, density: int) -> None:
        """Метод 2 Заменить существующий результат """
        if self.density is None:
            raise ValueError("результата ещё нет; используйте set_result")
        density = int(density)
        if density <= 0:
            raise ValueError("плотность должна быть положительным числом кг/м3")
        self.density = density

    def is_pending(self) -> bool:
        """Метод 3. Ожидает ли проба измерения"""
        return self.density is None

    #преобразование в строку таблицы и обратно

    def to_row(self) -> dict:
        return {"sample_id": self.sample_id, "well_id": self.well_id,
                "date": self.date, "density_kg_m3": "" if self.density is None else self.density}

    @classmethod
    def from_row(cls, row: dict) -> "Sample":
        return cls(row["sample_id"], row["well_id"], row["date"], row.get("density_kg_m3"))

    def __str__(self) -> str:
        d = "ожидает" if self.density is None else "%d кг/м3" % self.density
        return "%s | %s | %s | плотность: %s" % (self.sample_id, self.well_id, self.date, d)
