import os

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

from csv_analyst import (
    calculate_total_revenue,
    format_revenue,
    rank_products_by_month,
    summarize_by_month,
    summarize_by_product,
)

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = (
    "You are a helpful sales CSV data analyst. "
    "Always use the provided Python tools to compute totals, rankings, and summaries—never estimate or do mental arithmetic. "
    "Keep answers concise, clear, and grounded strictly in the tool outputs."
)


def ask_sales_analyst(
    sales: pd.DataFrame,
    question: str,
    api_key: str | None = None,
    model: str | None = None,
) -> str:
    """Answer a natural-language question about a validated sales DataFrame using Gemini tool calling."""
    if not question.strip():
        raise ValueError("Please enter a question about your sales data.")

    resolved_key = (api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
    if not resolved_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to your .env file or environment variables."
        )

    resolved_model = (model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)).strip() or DEFAULT_MODEL

    def get_total_revenue() -> dict[str, str | int]:
        """Return the exact total revenue across all rows and the total row count."""
        total_minor = calculate_total_revenue(sales)
        return {
            "row_count": len(sales),
            "total_revenue": format_revenue(total_minor),
        }

    def get_top_products_by_month() -> list[dict[str, str]]:
        """Return the highest-revenue product(s) for each YYYY-MM month, including ties."""
        ranked = rank_products_by_month(sales)
        return [
            {
                "month": row.month,
                "product": row.product,
                "revenue": format_revenue(row.revenue_minor),
            }
            for row in ranked.itertuples(index=False)
        ]

    def get_product_summary() -> list[dict[str, str | int]]:
        """Return total quantity sold and exact revenue for every product, sorted highest revenue first."""
        summary = summarize_by_product(sales)
        return [
            {
                "product": row.product,
                "quantity": int(row.quantity),
                "revenue": format_revenue(row.revenue_minor),
            }
            for row in summary.itertuples(index=False)
        ]

    def get_monthly_summary() -> list[dict[str, str]]:
        """Return exact total revenue for each YYYY-MM month in chronological order."""
        summary = summarize_by_month(sales)
        return [
            {
                "month": row.month,
                "revenue": format_revenue(row.revenue_minor),
            }
            for row in summary.itertuples(index=False)
        ]

    def get_dataset_overview() -> dict[str, object]:
        """Return row count, date range, column names, and unique product count."""
        return {
            "row_count": len(sales),
            "columns": list(sales.columns),
            "min_date": str(sales["date"].min()),
            "max_date": str(sales["date"].max()),
            "unique_products": int(sales["product"].nunique()),
        }

    client = genai.Client(api_key=resolved_key)
    response = client.models.generate_content(
        model=resolved_model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=[
                get_total_revenue,
                get_top_products_by_month,
                get_product_summary,
                get_monthly_summary,
                get_dataset_overview,
            ],
            temperature=0.0,
        ),
    )
    return (response.text or "").strip() or "No response returned by Gemini."
