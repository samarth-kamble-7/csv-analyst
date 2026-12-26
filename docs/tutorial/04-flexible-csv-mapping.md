# 04 — Flexible CSV mapping and normalization

**Edited time** · About eight minutes  
**Starting state** · Working Gemini sales analyst (`app.py`, `csv_analyst.py`, `agent.py`, `.env`)  
**First file to open** · `csv_analyst.py`

Real-world sales spreadsheets rarely use the exact headers `date`, `product`, `quantity`, and `unit_price`, and they often mix date formats (`MM/DD/YYYY`), currency symbols (`$1,250.50`), or direct row revenue columns (`sales_rev`). This checkpoint upgrades `csv_analyst.py` and `app.py` to handle them cleanly.

## 0:00–2:30 · Add column alias detection in `csv_analyst.py`

Open `csv_analyst.py`. Above `_read_csv_rows`, add `COLUMN_ALIASES`, `REVENUE_ALIASES`, and `_normalize_header`:
- `COLUMN_ALIASES` maps common header variations (`sale_date`, `sales_date`, `order_date`, `orderdate`, `product_name`, `item_name`, `qty`, `sales_qty`, `price`, `unit_cost`, `sales_rev`, `revenue`, etc.) to the four canonical names.
- `REVENUE_ALIASES = {"sales_rev", "revenue", "total_revenue", "sales", "amount"}` marks columns that already store row total revenue rather than per-unit price.

Add `inspect_csv_headers(contents: bytes) -> list[str]` and `suggest_column_mapping(columns: list[str]) -> dict[str, str]`, then update `load_sales_csv` to accept `column_mapping: dict[str, str] | None = None` and rename mapped columns to `REQUIRED_COLUMNS` while preserving any extra columns.

**Say** “Instead of rejecting a CSV just because a column is named `Order Date` or `sales_qty`, we normalize header names and auto-match common aliases. Any extra columns like `store` or `Region` stay intact in the DataFrame.”

**Show** `COLUMN_ALIASES`, `suggest_column_mapping`, and the `rename_map` block in `load_sales_csv`.

## 2:30–5:00 · Normalize dates, quantities, and currency amounts

Update the row-level parsers in `csv_analyst.py`:
1. `_parse_sale_date`: split off any timestamp (`T` or space) and try `_DATE_FORMATS` (`%Y-%m-%d`, `%Y/%m/%d`, `%m/%d/%Y`, `%d/%m/%Y`, etc.), returning normalized `YYYY-MM-DD`.
2. `_parse_quantity`: strip whitespace and thousand-separator commas (`1,000` → `1000`).
3. `_parse_unit_price_minor`: strip currency symbols (`$`, `₹`, `€`, `£`, `¥`) and commas (`$1,250.50` → `1250.50`). When `allow_rounding=True` (for direct revenue columns in `REVENUE_ALIASES`), use `Decimal(...).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` so float-exported values like `7569.59999999999` round cleanly to `7569.60` without failing.
4. In `load_sales_csv`, set `is_direct_revenue = _normalize_header(active_mapping["unit_price"]) in REVENUE_ALIASES` and store `amount_minor` directly when true, or `qty * amount_minor` when false.

**Say** “Real exports often include dollar signs, commas, or floating-point artifacts like `.59999999999`. We clean those on the way in, convert to exact integer minor units, and still reject invalid dates or negative numbers.”

**Show** `_parse_sale_date`, `_parse_unit_price_minor`, and the `is_direct_revenue` branch.

## 5:00–6:30 · Add interactive column mapping in `app.py`

Open `app.py`. Before calling `load_sales_csv`:
1. Call `headers = inspect_csv_headers(raw_bytes)` and `suggested = suggest_column_mapping(headers)`.
2. If any required column is missing from `suggested`, display a `st.warning(...)` and four `st.selectbox` dropdowns so the user can map their columns manually.
3. Otherwise, place those same four `st.selectbox` controls inside `with st.expander("Column mapping (auto-detected)", expanded=False):` so users can inspect or override the auto-mapping.

**Say** “If a spreadsheet uses completely custom column names that our aliases don't recognize, Streamlit shows four dropdowns so the user can map them in seconds without editing the file.”

**Show** Both the auto-detected expander and (with a test CSV) the manual mapping dropdowns.

## 6:30–8:00 · Verify with a 224k-row real-world dataset

Run from the project root:

```zsh
python - <<'PY'
from pathlib import Path
from csv_analyst import load_sales_csv, calculate_total_revenue, format_revenue, rank_products_by_month

sales = load_sales_csv(Path("data/sample-sales-data.csv").read_bytes())
print("Rows:", len(sales))
print("Total revenue:", format_revenue(calculate_total_revenue(sales)))
print("Top-month rows:", len(rank_products_by_month(sales)))
PY
```

Show the output:

```text
Rows: 224229
Total revenue: 8,714,145.81
Top-month rows: 14
```

Then launch Streamlit (`python -m streamlit run app.py`), upload `data/sample-sales-data.csv`, show **Rows loaded: 224,229** and **Total revenue: 8,714,145.81**, and ask Gemini: *"Which 3 products generated the most revenue?"*

**Say** “With zero manual edits to a 224,000-row export—using `sales_date`, `sales_qty`, and `sales_rev`—our app auto-maps the columns, handles float artifacts, and answers Gemini questions in seconds.”

**Show** The 224,229-row metrics and Gemini's top-3 product breakdown.

## Before recording

- Confirm `data/sample-sales-data.csv` is present in `data/`.
- Privately test a CSV with unknown headers (e.g., `d,p,q,u`) to verify the manual mapping warning and dropdowns appear cleanly.
- Remove any uploaded file and return to the empty state for the first take.

**Suggested commit** · `feat: support arbitrary sales CSV headers and formats`
