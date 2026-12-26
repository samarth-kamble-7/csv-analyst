import pandas as pd
import streamlit as st

st.title("CSV Data Analyst")
uploaded_file = st.file_uploader("Upload a sales CSV", type="csv")

if uploaded_file is None:
    st.info("Upload a CSV to preview its rows.")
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
