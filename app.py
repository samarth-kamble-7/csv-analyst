import streamlit as st

from agent import ask_sales_analyst
from csv_analyst import (
    REQUIRED_COLUMNS,
    calculate_total_revenue,
    format_revenue,
    inspect_csv_headers,
    load_sales_csv,
    rank_products_by_month,
    suggest_column_mapping,
)

FIELD_HELP: dict[str, str] = {
    "date": (
        "Select the column with the sale or order date "
        "(accepts YYYY-MM-DD, YYYY/MM/DD, MM/DD/YYYY, DD/MM/YYYY, or ISO timestamps)."
    ),
    "product": "Select the column with the product name, item title, or SKU.",
    "quantity": "Select the column with the non-negative whole number of units sold.",
    "unit_price": (
        "Select the column with the unit price (e.g. price, unit_price) "
        "or row total revenue (e.g. sales_rev, revenue)."
    ),
}


def _render_column_mapping(
    headers: list[str],
    suggested: dict[str, str],
) -> dict[str, str]:
    cols = st.columns(len(REQUIRED_COLUMNS))
    selected: dict[str, str] = {}
    for ui_col, req in zip(cols, REQUIRED_COLUMNS):
        default_choice = suggested.get(req, headers[0])
        default_index = headers.index(default_choice)
        selected[req] = ui_col.selectbox(
            f"Map `{req}`",
            options=headers,
            index=default_index,
            help=FIELD_HELP[req],
            key=f"map_{req}",
        )
    return selected


st.set_page_config(page_title="CSV Data Analyst", layout="wide")
st.title("CSV Data Analyst")

uploaded_file = st.file_uploader("Upload a sales CSV", type="csv")

if uploaded_file is None:
    st.info("Upload a CSV to preview its rows and ask questions with Gemini.")
else:
    raw_bytes = uploaded_file.getvalue()

    try:
        headers = inspect_csv_headers(raw_bytes)
    except ValueError as error:
        st.error(str(error))
    else:
        suggested = suggest_column_mapping(headers)
        needs_manual_mapping = any(col not in suggested for col in REQUIRED_COLUMNS)

        if needs_manual_mapping:
            st.warning(
                "Some required columns weren't auto-detected. Map your CSV columns below:"
            )
            column_mapping = _render_column_mapping(headers, suggested)
        else:
            with st.expander("Column mapping (auto-detected)", expanded=False):
                column_mapping = _render_column_mapping(headers, suggested)

        try:
            sales = load_sales_csv(raw_bytes, column_mapping=column_mapping)
        except ValueError as error:
            st.error(str(error))
        else:
            total_revenue = format_revenue(calculate_total_revenue(sales))
            top_by_month = rank_products_by_month(sales).copy()
            top_by_month["revenue"] = top_by_month["revenue_minor"].map(format_revenue)
            top_by_month = top_by_month[["month", "product", "revenue"]]

            metric_cols = st.columns(3)
            metric_cols[0].metric("Rows loaded", f"{len(sales):,}")
            metric_cols[1].metric("Total revenue", total_revenue)
            metric_cols[2].metric("Unique products", f"{sales['product'].nunique():,}")

            tab_preview, tab_monthly, tab_ask = st.tabs(
                ["Data preview", "Top product by month", "Ask Gemini"]
            )

            with tab_preview:
                st.dataframe(sales, hide_index=True, use_container_width=True)

            with tab_monthly:
                st.dataframe(top_by_month, hide_index=True, use_container_width=True)

            with tab_ask:
                question = st.text_input(
                    "Ask a question about this sales CSV",
                    placeholder="e.g., What is total revenue and which product won each month?",
                )
                if st.button("Analyze", type="primary") and question.strip():
                    with st.spinner("Analyzing with Gemini..."):
                        try:
                            answer = ask_sales_analyst(sales, question)
                        except Exception as error:
                            st.error(str(error))
                        else:
                            st.markdown(answer)
