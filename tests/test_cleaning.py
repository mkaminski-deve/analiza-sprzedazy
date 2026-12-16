import pandas as pd

from analiza.cleaning import clean
from analiza.report import monthly_revenue, top_products


def raw_frame(rows):
    columns = ["nr_zamowienia", "data", "klient", "region", "produkt", "kategoria", "ilosc", "cena_netto"]
    return pd.DataFrame(rows, columns=columns)


ROW = ["ZAM/2025/00001", "05.01.2025", "KL-0001", "pomorskie", "Mleko 1L", "Nabiał", "2", "4,50"]


def test_polish_numbers_are_parsed():
    df, _ = clean(raw_frame([ROW]))
    assert df.loc[0, "cena_netto"] == 4.5
    assert df.loc[0, "wartosc_netto"] == 9.0


def test_duplicates_are_removed():
    df, report = clean(raw_frame([ROW, ROW]))
    assert len(df) == 1
    assert report.duplicates_removed == 1


def test_product_names_are_unified():
    rows = [ROW, ROW[:4] + ["  MLEKO 1L "] + ROW[5:], ROW[:4] + ["Mleko 1L"] + ROW[5:]]
    rows[2][0] = "ZAM/2025/00003"
    rows[1][0] = "ZAM/2025/00002"
    df, report = clean(raw_frame(rows))
    assert set(df["produkt"]) == {"Mleko 1L"}
    assert report.product_names_fixed == 1


def test_bad_dates_and_missing_prices_are_dropped():
    bad_date = ROW.copy(); bad_date[1] = "31.02.2025"; bad_date[0] = "ZAM/2025/00002"
    no_price = ROW.copy(); no_price[7] = ""; no_price[0] = "ZAM/2025/00003"
    df, report = clean(raw_frame([ROW, bad_date, no_price]))
    assert len(df) == 1
    assert report.bad_dates_removed == 1
    assert report.missing_price_removed == 1


def test_missing_region_is_marked_not_dropped():
    row = ROW.copy(); row[3] = ""
    df, report = clean(raw_frame([row]))
    assert df.loc[0, "region"] == "nieznany"
    assert report.missing_region_filled == 1


def test_returns_lower_revenue_but_not_top_products():
    sale = ROW.copy()
    ret = ROW.copy(); ret[0] = "ZAM/2025/00002"; ret[6] = "-1"
    df, report = clean(raw_frame([sale, ret]))
    assert report.returns == 1
    assert monthly_revenue(df).loc[0, "sprzedaz_netto"] == 4.5
    assert top_products(df).loc[0, "sprzedaz_netto"] == 9.0
