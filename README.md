# Analiza sprzedaży 📊

Skrypt w Pythonie, który czyści „brudny” eksport sprzedaży z pliku CSV i robi z niego gotowy raport w Excelu z wykresami.

*A Python and pandas pipeline that cleans a messy sales CSV export and builds an Excel report with charts. English summary at the bottom.*

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C)
![Excel](https://img.shields.io/badge/Excel-217346?logo=microsoftexcel&logoColor=white)

![Sprzedaż miesięczna](docs/sprzedaz_miesieczna.png)

## O projekcie

Dane eksportowane ze starszych systemów rzadko nadają się od razu do analizy. Ten projekt pokazuje cały proces: od surowego pliku CSV do raportu, który można przekazać dalej albo wczytać do narzędzia BI.

Przykładowy plik `data/sprzedaz_raw.csv` (12 150 wierszy, hurtownia spożywcza, styczeń 2025 – listopad 2026) ma typowe problemy prawdziwych eksportów:

| Problem w danych | Co robi skrypt |
| --- | --- |
| Liczby z przecinkiem (`12,50`) | Zamienia je na liczby |
| Zdublowane wiersze | Usuwa duplikaty |
| Ta sama nazwa produktu zapisana na różne sposoby (`MLEKO`, `  Mleko `) | Ujednolica nazwy do najczęstszej pisowni |
| Niemożliwe daty (`31.02.2025`) | Odrzuca takie wiersze |
| Brak ceny | Odrzuca wiersz, bo nie da się policzyć wartości |
| Brak regionu | Zostawia sprzedaż i oznacza region jako `nieznany` |
| Zwroty zapisane jako ujemna ilość | Odejmuje je od sprzedaży, ale nie liczy w rankingu produktów |

Każdy krok jest liczony i trafia do arkusza **„Czyszczenie danych”**, więc żaden wiersz nie znika bez śladu.

## Raport

Plik `raport/raport_sprzedazy.xlsx` ma 7 arkuszy:

- **Podsumowanie** – sprzedaż netto, liczba zamówień i klientów, średnia wartość zamówienia
- **Miesiące** – sprzedaż i liczba zamówień w każdym miesiącu
- **Top produkty** – 10 produktów o największej sprzedaży
- **Kategorie** – sprzedaż i udział procentowy kategorii
- **Regiony** – sprzedaż i liczba klientów w województwach
- **Zwroty** – które produkty są najczęściej zwracane
- **Czyszczenie danych** – co zostało poprawione lub usunięte

Wykresy są zapisywane obok raportu jako pliki PNG:

![Top produkty](docs/top_produkty.png)

## Uruchomienie

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python generate_data.py                              # przykładowe dane
python -m analiza data/sprzedaz_raw.csv --out raport # czyszczenie + raport
```

Testy:

```bash
pip install pytest
pytest
```

## Struktura

```
analiza/
├── cleaning.py     # wczytanie i czyszczenie danych + raport z czyszczenia
├── report.py       # zestawienia, wykresy i plik Excel
└── __main__.py     # uruchamianie z wiersza poleceń
tests/              # testy czyszczenia danych
generate_data.py    # generator przykładowego eksportu
data/               # surowe dane wejściowe
```

## Co dalej

- Wczytywanie danych prosto z bazy PostgreSQL zamiast z pliku CSV
- Automatyczne uruchamianie raz w tygodniu i wysyłka raportu e-mailem
- Dashboard w Power BI lub Metabase na oczyszczonych danych

---

## English summary

**Analiza sprzedaży** is a **Python + pandas** data pipeline. It takes a messy CSV sales export (decimal commas, duplicated rows, inconsistent product names, impossible dates, missing prices and regions, returns as negative quantities), cleans it while counting every fix, and builds a 7-sheet Excel report (summary, monthly sales, top products, categories, regions, returns, data-cleaning log) plus Matplotlib charts. The cleaning logic is covered by pytest tests. Run `python generate_data.py` and then `python -m analiza data/sprzedaz_raw.csv --out raport`.
