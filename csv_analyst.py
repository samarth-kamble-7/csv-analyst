import csv
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import StringIO

import pandas as pd

REQUIRED_COLUMNS = ("date", "product", "quantity", "unit_price")

COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "date": (
        "date",
        "sale_date",
        "sales_date",
        "order_date",
        "orderdate",
        "transaction_date",
        "invoice_date",
        "purchase_date",
        "created_at",
        "day",
    ),
    "product": (
        "product",
        "product_name",
        "item",
        "item_name",
        "product_title",
        "sku",
        "name",
        "description",
        "service",
    ),
    "quantity": (
        "quantity",
        "qty",
        "sales_qty",
        "quantityordered",
        "order_qty",
        "units",
        "units_sold",
        "unit_sold",
        "count",
        "items_sold",
        "volume",
    ),
    "unit_price": (
        "unit_price",
        "price",
        "priceeach",
        "item_price",
        "unit_cost",
        "rate",
        "selling_price",
        "sale_price",
        "cost",
        "sales_rev",
        "revenue",
        "total_revenue",
        "sales",
        "amount",
    ),
}

REVENUE_ALIASES = {"sales_rev", "revenue", "total_revenue", "sales", "amount"}

_DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%m-%d-%Y",
    "%d-%m-%Y",
    "%Y.%m.%d",
    "%d.%m.%Y",
)


def _normalize_header(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def _read_csv_rows(contents: bytes) -> tuple[list[str], list[list[str]]]:
    """Decode UTF-8 CSV bytes and return (columns, non-empty data rows)."""
    try:
        reader = csv.reader(StringIO(contents.decode("utf-8-sig"), newline=""), strict=True)
        columns = [col.strip() for col in next(reader, [])]
        rows = [row for row in reader if any(cell.strip() for cell in row)]
    except (UnicodeDecodeError, csv.Error) as error:
        raise ValueError("Couldn't read this file as a UTF-8 CSV.") from error

    if not columns:
        raise ValueError("The CSV is empty. Add a header and at least one sales row.")
    if len(columns) != len(set(columns)):
        raise ValueError("The CSV contains duplicate column names.")
    return columns, rows


def inspect_csv_headers(contents: bytes) -> list[str]:
    """Return the header column names from a UTF-8 CSV."""
    columns, _ = _read_csv_rows(contents)
    return columns


def suggest_column_mapping(columns: list[str]) -> dict[str, str]:
    """Match CSV headers to REQUIRED_COLUMNS using exact names and common aliases."""
    normalized_to_original = {_normalize_header(col): col for col in columns}
    mapping: dict[str, str] = {}
    used: set[str] = set()

    for required in REQUIRED_COLUMNS:
        if required in columns and required not in used:
            mapping[required] = required
            used.add(required)
            continue
        for alias in COLUMN_ALIASES[required]:
            match = normalized_to_original.get(alias)
            if match and match not in used:
                mapping[required] = match
                used.add(match)
                break
    return mapping


def _parse_sale_date(raw_value: str, position: int) -> str:
    value = raw_value.strip()
    if not value:
        raise ValueError(f"Data row {position}: date must be a valid YYYY-MM-DD.")

    # Handle ISO timestamps such as "2026-01-05 14:30:00" or "2026-01-05T14:30:00Z".
    date_part = re.split(r"[T\s]+", value, maxsplit=1)[0]
    for fmt in _DATE_FORMATS:
        try:
            parsed = datetime.strptime(date_part, fmt).date()
            return parsed.isoformat()
        except ValueError:
            continue

    raise ValueError(f"Data row {position}: date '{raw_value}' must be a valid YYYY-MM-DD.")


def _parse_quantity(raw_value: str, position: int) -> int:
    cleaned = raw_value.strip().replace(",", "")
    if not re.fullmatch(r"[0-9]+", cleaned):
        raise ValueError(f"Data row {position}: quantity must be a non-negative whole number.")
    return int(cleaned)


def _parse_unit_price_minor(
    raw_value: str,
    position: int,
    allow_rounding: bool = False,
) -> int:
    cleaned = raw_value.strip()
    cleaned = re.sub(r"^[$₹€£¥]\s*", "", cleaned).replace(",", "")
    if allow_rounding:
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", cleaned):
            raise ValueError(
                f"Data row {position}: unit_price must be non-negative."
            )
        try:
            quantized = Decimal(cleaned).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except InvalidOperation:
            raise ValueError(f"Data row {position}: unit_price is invalid.") from None
        return int(quantized * 100)

    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", cleaned):
        raise ValueError(
            f"Data row {position}: unit_price must be non-negative with up to two decimal places."
        )
    whole, _, fraction = cleaned.partition(".")
    return int(whole) * 100 + int(fraction.ljust(2, "0"))


def load_sales_csv(
    contents: bytes,
    column_mapping: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Read and validate a UTF-8 sales CSV, normalizing mapped columns and revenue."""
    columns, rows = _read_csv_rows(contents)

    active_mapping = dict(suggest_column_mapping(columns))
    if column_mapping:
        active_mapping.update(column_mapping)

    missing = [col for col in REQUIRED_COLUMNS if col not in active_mapping]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}.")

    invalid_sources = [
        src for src in active_mapping.values() if src not in columns
    ]
    if invalid_sources:
        raise ValueError(f"Mapped columns not found in CSV: {', '.join(invalid_sources)}.")

    if len(set(active_mapping.values())) != len(REQUIRED_COLUMNS):
        raise ValueError("Each required field must map to a distinct CSV column.")

    if not rows:
        raise ValueError("This CSV has a header but no data rows.")

    for position, row in enumerate(rows, start=1):
        if len(row) != len(columns):
            raise ValueError(f"Data row {position}: expected {len(columns)} fields.")

    sales = pd.DataFrame(rows, columns=columns)

    # Rename mapped source columns to canonical REQUIRED_COLUMNS while keeping extras.
    rename_map = {
        source: canonical
        for canonical, source in active_mapping.items()
        if source != canonical
    }
    if rename_map:
        # Avoid colliding with an unmapped column that happens to share a canonical name.
        for canonical in rename_map.values():
            if canonical in sales.columns and canonical not in rename_map:
                sales = sales.rename(columns={canonical: f"{canonical}_raw"})
        sales = sales.rename(columns=rename_map)

    normalized_dates: list[str] = []
    normalized_products: list[str] = []
    revenue_minor: list[int] = []

    is_direct_revenue = _normalize_header(active_mapping["unit_price"]) in REVENUE_ALIASES

    for position, values in enumerate(
        sales[list(REQUIRED_COLUMNS)].itertuples(index=False, name=None), start=1
    ):
        raw_date, raw_product, raw_qty, raw_price = values
        normalized_dates.append(_parse_sale_date(raw_date, position))
        product = raw_product.strip()
        if not product:
            raise ValueError(f"Data row {position}: product cannot be empty.")
        normalized_products.append(product)

        qty = _parse_quantity(raw_qty, position)
        amount_minor = _parse_unit_price_minor(
            raw_price, position, allow_rounding=is_direct_revenue
        )
        revenue_minor.append(amount_minor if is_direct_revenue else qty * amount_minor)

    sales["date"] = normalized_dates
    sales["product"] = normalized_products
    # Keep Python integers so Pandas cannot overflow a fixed-width integer.
    sales.attrs["revenue_minor"] = revenue_minor
    return sales


def calculate_total_revenue(sales: pd.DataFrame) -> int:
    """Return total revenue in minor units (exact integer)."""
    return sum(sales.attrs["revenue_minor"])


def rank_products_by_month(sales: pd.DataFrame) -> pd.DataFrame:
    """Return the highest-revenue product(s) for each YYYY-MM month, preserving ties."""
    monthly_sales = pd.DataFrame({
        "month": sales["date"].str[:7],
        "product": sales["product"],
        "revenue_minor": pd.Series(sales.attrs["revenue_minor"], dtype=object),
    })
    totals = monthly_sales.groupby(["month", "product"], as_index=False)["revenue_minor"].sum()
    highest = totals.groupby("month")["revenue_minor"].transform("max")
    return totals[totals["revenue_minor"] == highest].reset_index(drop=True)


def summarize_by_product(sales: pd.DataFrame) -> pd.DataFrame:
    """Return total quantity and revenue_minor per product, sorted descending by revenue."""
    df = pd.DataFrame({
        "product": sales["product"],
        "quantity": [int(str(q).strip().replace(",", "")) for q in sales["quantity"]],
        "revenue_minor": pd.Series(sales.attrs["revenue_minor"], dtype=object),
    })
    summary = (
        df.groupby("product", as_index=False)
        .agg({"quantity": "sum", "revenue_minor": "sum"})
        .sort_values(by="revenue_minor", ascending=False)
        .reset_index(drop=True)
    )
    return summary


def summarize_by_month(sales: pd.DataFrame) -> pd.DataFrame:
    """Return total revenue_minor per YYYY-MM month, sorted chronologically."""
    df = pd.DataFrame({
        "month": sales["date"].str[:7],
        "revenue_minor": pd.Series(sales.attrs["revenue_minor"], dtype=object),
    })
    return (
        df.groupby("month", as_index=False)["revenue_minor"]
        .sum()
        .sort_values(by="month")
        .reset_index(drop=True)
    )


def format_revenue(revenue_minor: int) -> str:
    """Format an integer minor-unit amount as a comma-separated two-decimal string."""
    whole, fraction = divmod(revenue_minor, 100)
    return f"{whole:,}.{fraction:02d}"
