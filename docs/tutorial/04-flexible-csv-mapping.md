# 04 — Flexible CSV mapping and normalization

**Starting state** · Working Gemini sales analyst (`app.py`, `csv_analyst.py`, `agent.py`)  
**First file to open** · `csv_analyst.py`

## 0:00–2:00 · Auto-detect common column aliases

In `csv_analyst.py`, add `COLUMN_ALIASES`, `inspect_csv_headers`, and `suggest_column_mapping` so headers like `Order Date`, `Item`, `Qty`, and `Price` map automatically to `date`, `product`, `quantity`, and `unit_price`, while keeping any extra columns in the DataFrame.

## 2:00–3:30 · Normalize dates, quantities, and currency prices

Update `load_sales_csv` to:
- Accept common date formats (`YYYY-MM-DD`, `YYYY/MM/DD`, `MM/DD/YYYY`, `DD/MM/YYYY`, and ISO timestamps) and normalize them to `YYYY-MM-DD`.
- Strip currency symbols (`$`, `₹`, `€`, `£`, `¥`) and thousand-separator commas from `unit_price` and `quantity`.

## 3:30–5:00 · Add interactive column mapping in `app.py`

In `app.py`, inspect the uploaded CSV headers first. If any required column isn't auto-detected, show `st.selectbox` dropdowns so the user can map their columns before loading.

**Suggested commit** · `feat: support arbitrary sales CSV headers and formats`
