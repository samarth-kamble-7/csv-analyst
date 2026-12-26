# 03 — Connect Gemini tool calling

**Starting state** · Checkpoint 02 files, `.venv`, and a Gemini API key in `.env`  
**First file to open** · `agent.py`

## 0:00–1:00 · Configure the Gemini SDK and `.env`

Add `google-genai` and `python-dotenv` to `requirements.txt`, install them, and create `.env` (gitignored) from `.env.example`:

```zsh
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set `GEMINI_API_KEY` and `GEMINI_MODEL=gemini-3.5-flash-lite` in `.env`.

## 1:00–3:30 · Define Python tools in `agent.py`

Open `agent.py` and write `ask_sales_analyst(sales, question)`:
- Define local tool functions (`get_total_revenue`, `get_top_products_by_month`, `get_product_summary`, `get_monthly_summary`, `get_dataset_overview`) that wrap the exact integer functions in `csv_analyst.py`.
- Pass them in `types.GenerateContentConfig(tools=[...], temperature=0.0)` to `client.models.generate_content(...)`.

**Say** “Gemini never guesses math from raw CSV text. Instead, we give it Python tools that run our exact integer calculations and return the verified numbers.”

## 3:30–4:30 · Wire `ask_sales_analyst` into `app.py` and test

In `app.py`, add the **Ask Gemini** tab with a text input and **Analyze** button, then run:

```zsh
python -m streamlit run app.py
```

Upload `data/sample_sales.csv` and ask: *"What is the total revenue and which product won each month?"*

**Suggested commit** · `feat: add Gemini sales analyst agent`  
**Next checkpoint** · [04 — Flexible CSV mapping and normalization](04-flexible-csv-mapping.md)
