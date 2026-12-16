"""Load and clean the raw sales export."""

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class CleaningReport:
    """What the cleaning step found and fixed, so nothing disappears silently."""
    rows_in: int = 0
    duplicates_removed: int = 0
    bad_dates_removed: int = 0
    missing_price_removed: int = 0
    missing_region_filled: int = 0
    product_names_fixed: int = 0
    returns: int = 0
    rows_out: int = 0
    notes: list[str] = field(default_factory=list)

    def as_table(self) -> pd.DataFrame:
        labels = {
            "rows_in": "Wiersze na wejściu",
            "duplicates_removed": "Usunięte duplikaty",
            "bad_dates_removed": "Usunięte błędne daty",
            "missing_price_removed": "Usunięte wiersze bez ceny",
            "missing_region_filled": "Uzupełniony brakujący region",
            "product_names_fixed": "Poprawione nazwy produktów",
            "returns": "Zwroty (ujemna ilość)",
            "rows_out": "Wiersze po czyszczeniu",
        }
        return pd.DataFrame(
            {"Krok": list(labels.values()), "Liczba": [getattr(self, k) for k in labels]}
        )


def load_raw(path) -> pd.DataFrame:
    """Read the export as text, so nothing is guessed wrongly before cleaning."""
    return pd.read_csv(path, sep=";", dtype=str, keep_default_na=False)


def _to_number(series: pd.Series) -> pd.Series:
    """'12,50' -> 12.5; empty text -> NaN."""
    cleaned = series.str.strip().str.replace(" ", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(cleaned.replace("", pd.NA), errors="coerce")


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    report = CleaningReport(rows_in=len(raw))
    df = raw.copy()

    # 1. Exact duplicates: the same order line exported twice.
    before = len(df)
    df = df.drop_duplicates()
    report.duplicates_removed = before - len(df)

    # 2. Product names: trim spaces and unify letter case using the most common spelling.
    stripped = df["produkt"].str.strip()
    canonical = (
        stripped.groupby(stripped.str.lower())
        .agg(lambda names: names.value_counts().index[0])
    )
    fixed = stripped.str.lower().map(canonical)
    report.product_names_fixed = int((fixed != df["produkt"]).sum())
    df["produkt"] = fixed

    # 3. Dates in Polish format; impossible dates (e.g. 31.02) are dropped.
    df["data"] = pd.to_datetime(df["data"], format="%d.%m.%Y", errors="coerce")
    report.bad_dates_removed = int(df["data"].isna().sum())
    df = df.dropna(subset=["data"])

    # 4. Numbers: decimal comma -> float; rows without a price cannot be valued.
    df["ilosc"] = _to_number(df["ilosc"]).astype("Int64")
    df["cena_netto"] = _to_number(df["cena_netto"])
    report.missing_price_removed = int(df["cena_netto"].isna().sum())
    df = df.dropna(subset=["cena_netto"])

    # 5. Missing region: keep the sale, mark it clearly instead of guessing.
    missing_region = df["region"].str.strip() == ""
    report.missing_region_filled = int(missing_region.sum())
    df.loc[missing_region, "region"] = "nieznany"

    # 6. Values and flags used by the report.
    df["wartosc_netto"] = (df["ilosc"] * df["cena_netto"]).astype(float).round(2)
    df["zwrot"] = df["ilosc"] < 0
    report.returns = int(df["zwrot"].sum())
    df["miesiac"] = df["data"].dt.to_period("M")

    report.rows_out = len(df)
    return df.reset_index(drop=True), report
