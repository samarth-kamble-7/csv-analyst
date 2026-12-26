# 03 — Connect Gemini tool calling

**Edited time** · About eight minutes  
**Starting state** · Checkpoint 02 files (`app.py`, `csv_analyst.py`, `data/sample_sales.csv`), `.venv`, and a Gemini API key  
**First file to open** · `agent.py`

From the project root:

```zsh
source .venv/bin/activate
python --version
touch agent.py
```

## 0:00–1:30 · Install the Gemini SDK and configure `.env`

Update `requirements.txt` to include `google-genai` and `python-dotenv`:

```text
google-genai>=1.0.0
pandas==2.3.3
python-dotenv>=1.0.0
streamlit==1.52.2
```

Install the new packages and create `.env.example` alongside `.gitignore`:

```zsh
python -m pip install -r requirements.txt
```

Create `.env.example` (safe to commit) and `.env` (gitignored via `.gitignore`):

```env
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Put your real Gemini API key inside `.env` off camera before recording.

**Say** “Before we wire up Gemini, we add `google-genai` and `python-dotenv` so the app can load our API key from `.env`. Because `.gitignore` already ignores `.env`, our key stays on this machine while `.env.example` documents the variables for anyone cloning the repo.”

**Show** `requirements.txt`, `.env.example`, and the terminal install finishing cleanly. Trim download output in the edit.

## 1:30–4:30 · Define Python tools in `agent.py`

Open `agent.py`. Start with the imports, `load_dotenv()`, `DEFAULT_MODEL = "gemini-3.5-flash-lite"`, and `SYSTEM_INSTRUCTION`. Follow [agent.py](../../agent.py) in order.

Write `ask_sales_analyst(sales: pd.DataFrame, question: str, api_key: str | None = None, model: str | None = None) -> str`:
1. Validate that `question.strip()` is non-empty and resolve `GEMINI_API_KEY` and `GEMINI_MODEL`.
2. Define the five local tool functions inside `ask_sales_analyst` so each one closes over the validated `sales` DataFrame:
   - `get_total_revenue()` → calls `calculate_total_revenue(sales)` and `format_revenue(...)`
   - `get_top_products_by_month()` → calls `rank_products_by_month(sales)`
   - `get_product_summary()` → calls `summarize_by_product(sales)`
   - `get_monthly_summary()` → calls `summarize_by_month(sales)`
   - `get_dataset_overview()` → returns row count, column names, `min_date`, `max_date`, and `unique_products`
3. Create `client = genai.Client(api_key=resolved_key)` and call `client.models.generate_content(...)` with `types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION, tools=[...], temperature=0.0)`.

**Say** “LLMs are great at understanding natural-language questions, but they should never do mental arithmetic on raw CSV rows. Instead, we give Gemini five Python tools backed by our exact integer functions in `csv_analyst.py`. When a user asks for total revenue or monthly winners, Gemini calls the matching tool and reports the verified result.”

**Show** Each tool's docstring and return dictionary, plus `temperature=0.0` in `GenerateContentConfig`.

## 4:30–6:00 · Prove the agent in the terminal

Run from the project root:

```zsh
python - <<'PY'
from pathlib import Path
from csv_analyst import load_sales_csv
from agent import ask_sales_analyst

sales = load_sales_csv(Path("data/sample_sales.csv").read_bytes())
print(
    ask_sales_analyst(
        sales,
        "What is the total revenue, and which product had the highest revenue in each month?",
    )
)
PY
```

Show the output:

```text
**Total Revenue:** $1,100.00

**Highest Revenue Product by Month:**
* **2026-01:** Keyboard ($300.00)
* **2026-02:** Mouse ($250.00)
* **2026-03:** Keyboard ($200.00)
```

**Say** “Notice those numbers match our Python script from Checkpoint 02 to the cent. Gemini called `get_total_revenue` and `get_top_products_by_month` instead of guessing.”

**Show** The terminal output matching `1,100.00`, `2026-01 Keyboard`, `2026-02 Mouse`, and `2026-03 Keyboard`.

## 6:00–8:00 · Wire `ask_sales_analyst` and metrics into `app.py`

Open `app.py` and import `ask_sales_analyst`, `calculate_total_revenue`, `format_revenue`, and `rank_products_by_month`.

After `load_sales_csv` succeeds:
1. Render three `st.metric` cards: **Rows loaded**, **Total revenue**, and **Unique products**.
2. Add three tabs with `st.tabs(["Data preview", "Top product by month", "Ask Gemini"])`.
3. In **Ask Gemini**, add `st.text_input` and an **Analyze** primary button that calls `ask_sales_analyst(sales, question)` inside `st.spinner("Analyzing with Gemini...")`.

Run:

```zsh
python -m streamlit run app.py
```

Upload `data/sample_sales.csv`, show the **Data preview** and **Top product by month** tabs, then switch to **Ask Gemini** and ask: *"What is the total revenue and which product won each month?"* Stop Streamlit with Ctrl+C when done.

**Say** “Now the browser UI has the summary metrics, the monthly winners table, and an interactive Gemini analyst tab powered by the same verified Python functions.”

**Show** The three metric cards, the **Top product by month** table, and Gemini's answer in **Ask Gemini**.

## Before recording

- Confirm `.env` contains a valid `GEMINI_API_KEY` and `GEMINI_MODEL=gemini-3.5-flash-lite`, and verify `git status` does not show `.env`.
- Run the terminal test once to confirm network access to Gemini works.
- Verify the **Ask Gemini** tab in Streamlit with `data/sample_sales.csv`, then clear the upload for the first take.

**Suggested commit** · `feat: add Gemini sales analyst agent`  
**Next checkpoint** · [04 — Flexible CSV mapping and normalization](04-flexible-csv-mapping.md)
