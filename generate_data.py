"""Generate a sample sales export with the kind of problems real exports have.

The file imitates a CSV exported from an old sales system: a Polish number format
(decimal comma), duplicated rows, empty cells, inconsistent product names,
broken dates and returns recorded as negative quantities.

Usage:  python generate_data.py            -> data/sprzedaz_raw.csv
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
ROWS = 12_000

PRODUCTS = {
    # name: (category, base price in PLN)
    "Mleko 3,2% 1L": ("Nabiał", 4.20),
    "Masło 82% 200g": ("Nabiał", 7.90),
    "Ser mozzarella 1kg": ("Nabiał", 32.00),
    "Makaron penne 5kg": ("Sucha żywność", 39.00),
    "Mąka pszenna 25kg": ("Sucha żywność", 75.00),
    "Olej rzepakowy 5L": ("Sucha żywność", 42.00),
    "Pomidory krojone 2,5kg": ("Konserwy", 18.50),
    "Filet z kurczaka 2,5kg": ("Mięso", 62.00),
    "Schab bez kości 1kg": ("Mięso", 24.90),
    "Dorsz filet 1kg": ("Ryby", 58.00),
    "Kawa ziarnista 1kg": ("Napoje", 79.00),
    "Sok jabłkowy 1L": ("Napoje", 6.40),
}
SEASON = {6: 1.4, 7: 1.7, 8: 1.6, 12: 1.35}
REGIONS = ["pomorskie", "zachodniopomorskie", "kujawsko-pomorskie", "warmińsko-mazurskie"]
CLIENTS = [f"KL-{n:04d}" for n in range(1, 181)]


def messy_name(name: str, rng: random.Random) -> str:
    """Return the product name the way people type it into old systems."""
    roll = rng.random()
    if roll < 0.06:
        return name.upper()
    if roll < 0.12:
        return f"  {name} "
    if roll < 0.15:
        return name.lower()
    return name


def polish_number(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def main(path: Path = Path("data/sprzedaz_raw.csv")) -> None:
    rng = random.Random(SEED)
    start = date(2025, 1, 1)
    days = (date(2026, 11, 30) - start).days
    rows = []

    for order in range(1, ROWS + 1):
        name = rng.choice(list(PRODUCTS))
        category, base_price = PRODUCTS[name]
        # more orders in summer (tourist season on the coast) and before Christmas
        while True:
            day = start + timedelta(days=rng.randint(0, days))
            if rng.random() < SEASON.get(day.month, 1.0) / max(SEASON.values()):
                break
        price = round(base_price * rng.uniform(0.9, 1.15), 2)
        quantity = rng.choice([1, 1, 2, 2, 3, 4, 5, 6, 10, 12, 20])
        if rng.random() < 0.02:
            quantity = -quantity  # a return

        row = {
            "nr_zamowienia": f"ZAM/{day.year}/{order:05d}",
            "data": day.strftime("%d.%m.%Y"),
            "klient": rng.choice(CLIENTS),
            "region": rng.choice(REGIONS),
            "produkt": messy_name(name, rng),
            "kategoria": category,
            "ilosc": str(quantity),
            "cena_netto": polish_number(price),
        }
        # empty cells and broken values
        if rng.random() < 0.01:
            row["region"] = ""
        if rng.random() < 0.005:
            row["cena_netto"] = ""
        if rng.random() < 0.003:
            row["data"] = "31.02.2025"
        rows.append(row)

    # duplicated rows: the same order exported twice
    rows += rng.sample(rows, k=150)
    rng.shuffle(rows)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows to {path}")


if __name__ == "__main__":
    main()
