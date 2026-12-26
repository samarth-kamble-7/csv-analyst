# 01 — Scaffold the app and preview a CSV

**Edited time** · About five minutes after the finished-app preview  
**Starting state** · An empty project folder, a terminal, and an existing Python 3.11 installation  
**First file to open** · `app.py`

The finished-app cold open belongs before this segment. Record it after the full app is verified. For this checkpoint, the on-camera payoff is a 2,500-row preview.

## 0:00–0:45 · Open the folder and create the environment

From the directory where you keep your projects, run these commands for the clean recording workspace. If you already opened an empty recording folder, start with `touch app.py`.

```zsh
mkdir csv-analyst
cd csv-analyst
touch app.py
/opt/homebrew/bin/python3.11 --version
/opt/homebrew/bin/python3.11 -m venv .venv
source .venv/bin/activate
python --version
```

Open the folder in your editor and select `app.py` first. On a machine where `python3.11` resolves to the installed interpreter, use that command in place of the Homebrew path.

**Say** “We’ll start with the upload. Before we write the app, I’m creating a virtual environment using Python 3.11, which is already on this Mac. The environment gives this project its own set of packages. After I activate it, `python` points to the project environment.”

**Show** Python 3.11 in the terminal. If the shell displays it, point out the `(.venv)` prompt.

## 0:45–1:25 · Add the dependencies and ignore local files

Create `requirements.txt` in the project root and type:

```text
pandas==2.3.3
streamlit==1.52.2
```

Create `.gitignore` next to it and type:

```gitignore
.venv/
.env
.env.*
!.env.example
__pycache__/
*.py[cod]
.DS_Store
```

Run:

```zsh
python -m pip install -r requirements.txt
```

**Say** “Streamlit gives us the webpage and uploader. Pandas reads the CSV into a table that we can calculate with later. I’m pinning these versions so viewers can install the same direct dependencies. The ignore file keeps local environments and future API keys out of Git.”

**Show** The install finishing successfully. Trim the download output in the edit.

## 1:25–2:15 · Write and launch the upload shell

Return to `app.py` and type:

```python
import pandas as pd
import streamlit as st

st.title("CSV Data Analyst")
uploaded_file = st.file_uploader("Upload a sales CSV", type="csv")

if uploaded_file is None:
    st.info("Upload a CSV to preview its rows.")
```

Run:

```zsh
python -m streamlit run app.py
```

Open the local URL printed in the terminal.

**Say** “The uploader gives us a file once someone chooses one. Before that, its value is `None`, so we show a short instruction.”

**Show** The title, uploader, and empty-state message.

## 2:15–3:35 · Read the CSV and display the preview

Return to `app.py`. Add this directly below the existing `if` block:

```python
else:
    try:
        sales = pd.read_csv(uploaded_file)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        st.error("Couldn't read this CSV. Check that it has a header and valid UTF-8 CSV content.")
    else:
        if sales.empty:
            st.error("This CSV has a header but no data rows.")
        else:
            st.write(f"Rows loaded: {len(sales):,}")
            st.dataframe(sales, hide_index=True)
```

Save the file. If Streamlit displays a rerun prompt, select **Rerun**.

**Say** “Pandas reads the uploaded file directly and returns a DataFrame. I catch common read errors here so the app can explain what went wrong. A file can also have a valid header and zero rows, so I check for that after parsing. When we have rows, I show the count and pass the table to Streamlit.”

## 3:35–5:00 · Upload the sample CSV and preview 2,500 rows

Use the provided `data/sample_sales.csv` (linked in the description for viewers to download).

Back in the browser, click **Browse files**, choose `data/sample_sales.csv`, and pause on **Rows loaded: 2,500**. Show the four columns in order and scroll through the table preview.

**Say** “I’ve added a sample sales CSV with 2,500 rows—you can grab it from the download link in the description. Every row gives us a date, a product, a quantity, and a unit price. We can already upload it and see what Pandas read. Next, we’ll check those fields and calculate revenue from quantity times unit price.”

## Before recording

- Run the install and launch commands once with terminal network access.
- Confirm the empty-state instruction, then upload `data/sample_sales.csv` and verify the **Rows loaded: 2,500** preview.
- Privately check a zero-byte `.csv` and a header-only `.csv`. Keep both files outside the project folder. Expect a read error for the zero-byte file and a no-data message for the header-only file.
- Remove the upload and return to the empty state for the first take.

**Suggested commit** · `chore: scaffold streamlit csv analyst`  
**Next checkpoint** · Open `csv_analyst.py` first and start with validation.
