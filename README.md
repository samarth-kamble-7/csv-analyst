# CSV Data Analyst

A local Streamlit app for previewing a sales CSV. At checkpoint 01, upload the sample to see all 2,500 rows.

## Run locally

From the project root, use an existing Python 3.11 installation. On the Apple Silicon recording Mac, it is at `/opt/homebrew/bin/python3.11`. If `python3.11` is already on your PATH, you can use that command instead.

```zsh
/opt/homebrew/bin/python3.11 --version
/opt/homebrew/bin/python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`. Click **Browse files** and select `data/sample_sales.csv`. Expect **Rows loaded: 2,500** and a table with four columns. To stop Streamlit, press Ctrl+C in the terminal. On subsequent runs, activate the existing environment and run the last command again.

## Sales CSV format

Use a UTF-8 CSV with a header and these four columns.

| Column | Expected values |
| --- | --- |
| `date` | Dates in `YYYY-MM-DD` format |
| `product` | Non-empty product names |
| `quantity` | Non-negative whole numbers |
| `unit_price` | Non-negative prices with up to two decimal places, in one currency per file |

Checkpoint 01 checks whether the CSV can be read and has data rows. Checkpoint 02 adds sales field validation and revenue calculations.

## Recording guide

[Checkpoint 01 — Scaffold and preview](docs/tutorial/01-scaffold-and-preview.md)
