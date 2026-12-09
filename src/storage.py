"""Загрузка и сохранение записей seed.csv в state.csv +Google табл."""
import csv, os
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SEED, STATE = DATA / "seed.csv", DATA / "state.csv"
FIELDS = ["sample_id", "well_id", "date", "density_kg_m3"]


def _from_sheet():
    key = os.environ.get("SPREADSHEET_ID")
    cred = Path("credentials.json")
    if not key or not cred.exists():
        return None
    import gspread  #pip install -r requirements.txt
    ws = gspread.service_account(filename=str(cred)).open_by_key(key).worksheet("data")
    return ws.get_all_records()


def load_rows():
    if STATE.exists():
        with open(STATE, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    while True:
        try:
            rows = _from_sheet()
            if rows is None:
                with open(SEED, encoding="utf-8-sig", newline="") as f:
                    rows = list(csv.DictReader(f))
                print("Загружены исходные записи из data/seed.csv")
            else:
                print("Загружены исходные записи из Google Таблицы")
            save_rows(rows)
            return rows
        except Exception as e:
            print("Ошибка первой загрузки: %s" % e)
            if input("Повторить попытку? (д/н): ").strip().lower() != "д":
                raise SystemExit(0)


def save_rows(rows):
    with open(STATE, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
