"""Aggregations, charts and the Excel report."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .cleaning import CleaningReport

ACCENT = "#2a9d8f"
MUTED = "#9aa5b1"


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    out = (
        df.groupby("miesiac")
        .agg(sprzedaz_netto=("wartosc_netto", "sum"), zamowienia=("nr_zamowienia", "nunique"))
        .reset_index()
    )
    out["srednia_wartosc_zamowienia"] = (out["sprzedaz_netto"] / out["zamowienia"]).round(2)
    out["miesiac"] = out["miesiac"].astype(str)
    return out.round(2)


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    sales = df[~df["zwrot"]]
    return (
        sales.groupby(["produkt", "kategoria"])
        .agg(sprzedaz_netto=("wartosc_netto", "sum"), sztuki=("ilosc", "sum"))
        .sort_values("sprzedaz_netto", ascending=False)
        .head(n)
        .reset_index()
        .round(2)
    )


def by_category(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("kategoria")["wartosc_netto"].sum().sort_values(ascending=False).reset_index()
    out["udzial_proc"] = (100 * out["wartosc_netto"] / out["wartosc_netto"].sum()).round(1)
    return out.rename(columns={"wartosc_netto": "sprzedaz_netto"}).round(2)


def by_region(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("region")
        .agg(sprzedaz_netto=("wartosc_netto", "sum"), klienci=("klient", "nunique"))
        .sort_values("sprzedaz_netto", ascending=False)
        .reset_index()
        .round(2)
    )


def returns_by_product(df: pd.DataFrame) -> pd.DataFrame:
    returns = df[df["zwrot"]]
    return (
        returns.groupby("produkt")
        .agg(liczba_zwrotow=("nr_zamowienia", "count"), wartosc_netto=("wartosc_netto", "sum"))
        .sort_values("liczba_zwrotow", ascending=False)
        .reset_index()
        .round(2)
    )


def _pln(x, _pos=None):
    return f"{x / 1000:,.0f} tys. zł".replace(",", " ")


def chart_monthly(monthly: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=120)
    ax.plot(monthly["miesiac"], monthly["sprzedaz_netto"], color=ACCENT, linewidth=2.2, marker="o", markersize=3.5)
    ax.yaxis.set_major_formatter(_pln)
    ax.set_ylim(bottom=0)
    ax.set_title("Sprzedaż netto miesięcznie", loc="left", fontsize=13, fontweight="bold")
    ax.tick_params(axis="x", rotation=60, labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e5e7eb")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def chart_top_products(top: pd.DataFrame, path: Path) -> None:
    data = top.sort_values("sprzedaz_netto")
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=120)
    colors = [MUTED] * (len(data) - 3) + [ACCENT] * 3
    ax.barh(data["produkt"], data["sprzedaz_netto"], color=colors)
    ax.xaxis.set_major_formatter(_pln)
    ax.set_title("Najlepiej sprzedające się produkty (top 3 wyróżnione)", loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e5e7eb")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def build_report(df: pd.DataFrame, cleaning: CleaningReport, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    monthly = monthly_revenue(df)
    top = top_products(df)

    chart_monthly(monthly, out_dir / "sprzedaz_miesieczna.png")
    chart_top_products(top, out_dir / "top_produkty.png")

    summary = pd.DataFrame({
        "Wskaźnik": ["Sprzedaż netto (zł)", "Liczba zamówień", "Liczba klientów",
                     "Średnia wartość zamówienia (zł)", "Okres"],
        "Wartość": [
            round(df["wartosc_netto"].sum(), 2),
            df["nr_zamowienia"].nunique(),
            df["klient"].nunique(),
            round(df["wartosc_netto"].sum() / df["nr_zamowienia"].nunique(), 2),
            f"{df['data'].min():%d.%m.%Y} – {df['data'].max():%d.%m.%Y}",
        ],
    })

    excel_path = out_dir / "raport_sprzedazy.xlsx"
    sheets = {
        "Podsumowanie": summary,
        "Miesiące": monthly,
        "Top produkty": top,
        "Kategorie": by_category(df),
        "Regiony": by_region(df),
        "Zwroty": returns_by_product(df),
        "Czyszczenie danych": cleaning.as_table(),
    }
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        for name, table in sheets.items():
            table.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            for column in sheet.columns:
                width = max(len(str(cell.value or "")) for cell in column) + 2
                sheet.column_dimensions[column[0].column_letter].width = min(width, 45)
            sheet.freeze_panes = "A2"
    return excel_path
