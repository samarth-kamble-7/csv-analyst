# CSV Data Analyst

A local Streamlit + Gemini app for validating sales CSVs, calculating exact revenue, ranking monthly top products, and answering natural-language questions using Python tool calling.

## Run locally

From the project root, use Python 3.11:

```zsh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Then start the app:

```zsh
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`), upload `data/sample_sales.csv` or any sales CSV, and explore the **Data preview**, **Top product by month**, and **Ask Gemini** tabs.

## Sales CSV support

The app works with any UTF-8 sales CSV that includes (or maps to) these four fields, plus any extra columns:

| Field | Accepted formats |
| --- | --- |
| `date` | `YYYY-MM-DD`, `YYYY/MM/DD`, `MM/DD/YYYY`, `DD/MM/YYYY`, or ISO timestamps (`date`, `order_date`, `sale_date`, etc.) |
| `product` | Non-empty product/item name (`product`, `product_name`, `item`, `sku`, etc.) |
| `quantity` | Non-negative whole numbers (`quantity`, `qty`, `units_sold`, etc.) |
| `unit_price` | Non-negative prices with up to two decimal places, optional currency symbol & commas (`unit_price`, `price`, `rate`, etc.) |

If your CSV uses different column names that aren't auto-detected, use the column-mapping dropdowns shown in the app.

## Tutorial scripts

- [Checkpoint 01 — Scaffold and preview](docs/tutorial/01-scaffold-and-preview.md)
- [Checkpoint 02 — Validate the CSV and calculate revenue](docs/tutorial/02-validate-and-calculate.md)
- [Checkpoint 03 — Connect Gemini tool calling](docs/tutorial/03-gemini-agent.md)
- [Checkpoint 04 — Flexible CSV mapping and normalization](docs/tutorial/04-flexible-csv-mapping.md)
