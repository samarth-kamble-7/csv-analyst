# 02 — Validate the CSV and calculate revenue

**Edited time** · About nine minutes  
**Starting state** · Checkpoint 01 files, the seven-row sample, and the existing virtual environment  
**First file to open** · `csv_analyst.py`

From the project root:

```zsh
source .venv/bin/activate
python --version
touch csv_analyst.py
```

Open `csv_analyst.py`. This checkpoint uses the Python standard library and the Pandas version already installed in checkpoint 01.

## 0:00–2:00 · Define the CSV contract and read the file

In `csv_analyst.py`, start with the imports and `REQUIRED_COLUMNS`. Type the first part of `load_sales_csv`, from its signature through `sales = pd.DataFrame(rows, columns=columns)`. Follow the [source file](../../csv_analyst.py) in that order.

Point at the sample header when you type the four required names. Show the error checks in order: unreadable CSV, missing header, duplicate or missing columns, zero data rows, then the wrong number of fields.

**Say** “Our sample has four required fields. I read each field as text first so I can validate what was actually in the file. Then I put the rows into a Pandas DataFrame. I check the field count before building the table so an extra or missing value gets a clear error.”

## 2:00–4:45 · Validate each row and calculate its revenue

Continue `load_sales_csv` from `revenue = []` to `return sales`. Type the checks in order: date shape and calendar validity, product name, quantity, and price. Finish with the split on the decimal point, the conversion to minor units, and multiplication by quantity.

**Say** “A date has to look like year-month-day and exist on the calendar. Product names need some text. Quantity is a whole number, and price can have up to two decimal places. A price of 12.30 becomes 1,230 minor units. We multiply and add integers, so every hundredth stays exact. The preview still shows the uploaded columns.”

## 4:45–6:45 · Sum revenue and rank the monthly winners

Below the loader, add `calculate_total_revenue`, `rank_products_by_month`, and `format_revenue`, in that order. Highlight the two grouping steps as you type them.

**Say** “Total revenue is the sum of all the row amounts. For the monthly question, I take the first seven characters of the validated date for the month. Then I group by month and product and sum each group. January’s Keyboard appears twice, so its revenue is 200 plus 100. Only after summing do I find the highest revenue in each month. Every product that matches that highest value stays in the table, including ties.”

## 6:45–8:00 · Prove the numbers in the terminal

Run from the project root:

```zsh
python - <<'PY'
from pathlib import Path
from csv_analyst import (
    calculate_total_revenue,
    format_revenue,
    load_sales_csv,
    rank_products_by_month,
)

sales = load_sales_csv(Path("data/sample_sales.csv").read_bytes())
print("Total revenue:", format_revenue(calculate_total_revenue(sales)))
for row in rank_products_by_month(sales).itertuples(index=False):
    print(row.month, row.product, format_revenue(row.revenue_minor))
PY
```

Show the result:

```text
Total revenue: 1,100.00
2026-01 Keyboard 300.00
2026-02 Mouse 250.00
2026-03 Keyboard 200.00
```

**Say** “These are our expected results from the sample. We can check the math directly before the next checkpoint gives Gemini any role.”

## 8:00–9:00 · Connect validation to Streamlit

Open `app.py`. Replace the Pandas import with `from csv_analyst import load_sales_csv`, keeping the Streamlit import. Replace the upload branch with the `else` block from [app.py](../../app.py). Point out `getvalue()` for reading the upload as bytes and `st.error(str(error))` for reporting validation failures.

```zsh
python -m streamlit run app.py
```

Upload `data/sample_sales.csv` and show **Rows loaded: 7**. Stop Streamlit with Ctrl+C when done.

**Say** “The terminal and the web app now share the same validation. The browser passes the uploaded bytes into the loader, and Streamlit can show a readable error if a row fails. Next, we’ll teach Gemini which Python function to call for each question.”

## Before recording

- Run the terminal demo and confirm all four displayed amounts.
- Privately try two products that each earn 10.00 in the same month. Confirm both appear in the results.
- Privately upload a CSV with an impossible date such as `2026-02-30`. Expect a message with the data row number and the required date format. Keep verification files outside the project folder and off camera.

**Suggested commit** · `feat: validate sales data and calculate revenue`  
**Next checkpoint** · Open `agent.py` first.
