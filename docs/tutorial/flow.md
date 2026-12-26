# Recording Flow — After Checkpoint 02 to Full App

**Starting state** · Checkpoint 02 complete (`app.py`, `csv_analyst.py`, `data/sample_sales.csv`, `.venv`)  
**Goal** · Build the complete Gemini + flexible CSV analyst in one continuous recording flow, then test and commit once at the end.

---

## Step 1 · Install Gemini SDK and set up `.env`

**Files** · `requirements.txt`, `.env.example`, `.env`

1. Open `requirements.txt` and update it to:

```text
google-genai>=1.0.0
pandas==2.3.3
python-dotenv>=1.0.0
streamlit==1.52.2
```

2. Create `.env.example` in the project root:

```env
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-3.5-flash-lite
```

3. In the terminal (with `.venv` activated), install the packages and copy `.env.example` to `.env`:

```zsh
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

4. Off camera, paste your real `GEMINI_API_KEY` into `.env` (`.gitignore` already excludes `.env`).

**Say** “We add `google-genai` and `python-dotenv` so the app can talk to Gemini using a key stored safely in `.env`.”

---

## Step 2 · Upgrade `csv_analyst.py` for any sales CSV

**File to open** · `csv_analyst.py`

In order from top to bottom:

1. **Add `Decimal` import** at the top:
   `from decimal import Decimal, InvalidOperation, ROUND_HALF_UP`
2. **Add `COLUMN_ALIASES` and `REVENUE_ALIASES`** below `REQUIRED_COLUMNS`:
   - `COLUMN_ALIASES` maps common header names (`sales_date`, `order_date`, `orderdate`, `product_name`, `item_name`, `qty`, `sales_qty`, `price`, `unit_cost`, `sales_rev`, `revenue`, etc.) to `date`, `product`, `quantity`, and `unit_price`.
   - `REVENUE_ALIASES = {"sales_rev", "revenue", "total_revenue", "sales", "amount"}` marks columns that already contain row total revenue.
3. **Add header helpers** above `load_sales_csv`:
   - `_normalize_header(name)`
   - `_read_csv_rows(contents)` (also skips blank `,,,,,,,,,` rows)
   - `inspect_csv_headers(contents)`
   - `suggest_column_mapping(columns)`
4. **Add flexible value parsers**:
   - `_parse_sale_date(raw_value, position)` — accepts `YYYY-MM-DD`, `YYYY/MM/DD`, `MM/DD/YYYY`, `DD/MM/YYYY`, and ISO timestamps.
   - `_parse_quantity(raw_value, position)` — strips whitespace and commas.
   - `_parse_unit_price_minor(raw_value, position, allow_rounding=False)` — strips currency symbols (`$`, `₹`, `€`, `£`, `¥`) and commas, and rounds float artifacts (`7569.59999999999` → `7569.60`) when `allow_rounding=True` for direct revenue columns.
5. **Update `load_sales_csv(contents, column_mapping=None)`**:
   - Auto-suggests mapping, merges any user `column_mapping`, renames mapped columns to `REQUIRED_COLUMNS` while keeping all extra columns, and computes `revenue_minor` (`amount_minor` if `is_direct_revenue` else `qty * amount_minor`).
6. **Add summary helpers** above `format_revenue`:
   - `summarize_by_product(sales)`
   - `summarize_by_month(sales)`

**Say** “Now `csv_analyst.py` accepts real-world spreadsheets with different column names, currency symbols, date formats, and even direct revenue columns like `sales_rev`—while keeping exact integer math.”

---

## Step 3 · Create `agent.py` with Gemini tool calling

**File to open** · `agent.py` (create with `touch agent.py`)

Type in order:

1. Imports (`os`, `pandas`, `load_dotenv`, `genai`, `types`, and the 5 functions from `csv_analyst`).
2. `load_dotenv()`, `DEFAULT_MODEL = "gemini-3.5-flash-lite"`, and `SYSTEM_INSTRUCTION`.
3. `ask_sales_analyst(sales, question, api_key=None, model=None)` with the five local tool functions:
   - `get_total_revenue()`
   - `get_top_products_by_month()`
   - `get_product_summary()`
   - `get_monthly_summary()`
   - `get_dataset_overview()`
4. Call `client.models.generate_content(...)` passing `tools=[...]` and `temperature=0.0`.

**Say** “Gemini never guesses numbers from raw CSV text. Every calculation goes through our verified Python tools.”

---

## Step 4 · Build the complete UI in `app.py`

**File to open** · `app.py`

Type in order:

1. Imports (`streamlit`, `ask_sales_analyst`, and helpers from `csv_analyst`).
2. `FIELD_HELP` dictionary with tooltip text for `date`, `product`, `quantity`, and `unit_price`.
3. `_render_column_mapping(headers, suggested)` helper rendering 4 `st.selectbox` dropdowns with `help=FIELD_HELP[req]` (the `?` info icon next to each field).
4. Page setup & `st.file_uploader("Upload a sales CSV", type="csv")`.
5. Header inspection & column mapping:
   - Show `st.warning` + open dropdowns if any required column wasn't auto-detected.
   - Otherwise show `with st.expander("Column mapping (auto-detected)", expanded=False):`.
6. Metrics & tabs after `load_sales_csv` succeeds:
   - 3 `st.metric` cards: **Rows loaded**, **Total revenue**, **Unique products**.
   - 3 `st.tabs`: **Data preview**, **Top product by month**, and **Ask Gemini** (`st.text_input` + **Analyze** button).

**Say** “Each mapping dropdown has a `?` info tooltip explaining what format it expects. Once loaded, we see summary metrics, the monthly winners table, and the Gemini Q&A tab.”

---

## Step 5 · Test everything on camera

1. **Terminal verification** (small sample + 224k-row dataset):

```zsh
python - <<'PY'
from pathlib import Path
from csv_analyst import load_sales_csv, calculate_total_revenue, format_revenue
from agent import ask_sales_analyst

sales = load_sales_csv(Path("data/sample_sales.csv").read_bytes())
print("7-row total:", format_revenue(calculate_total_revenue(sales)))
print(ask_sales_analyst(sales, "What is the total revenue and top product each month?"))

big = load_sales_csv(Path("data/sample-sales-data.csv").read_bytes())
print("224k-row total:", len(big), format_revenue(calculate_total_revenue(big)))
PY
```

2. **Browser verification**:

```zsh
python -m streamlit run app.py
```

- Upload `data/sample_sales.csv` → show **Rows loaded: 7**, **Total revenue: 1,100.00**, **Top product by month**, and ask a question in **Ask Gemini**.
- Upload `data/sample-sales-data.csv` → show **Column mapping (auto-detected)** (`sales_date`, `product`, `sales_qty`, `sales_rev`), hover a `?` info tooltip, show **Rows loaded: 224,229** and **Total revenue: 8,714,145.81**, and ask Gemini *"Which 3 products generated the most revenue?"*.

---

## Step 6 · Commit and push once at the end

Verify `.env` is ignored (`git status`), then commit and push everything together:

```zsh
git status
git add .env.example README.md app.py agent.py csv_analyst.py requirements.txt data/ docs/
git commit -m "feat: complete CSV data analyst with Gemini agent and flexible CSV mapping"
git push origin main
```
