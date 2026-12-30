import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path
from typing import TextIO

from sales_analytics.domain.models import Sale


REQUIRED_COLUMNS = {
    "order_id",
    "order_date",
    "product",
    "category",
    "region",
    "quantity",
    "unit_price",
}


def load_sales(path: Path) -> list[Sale]:
    with path.open(newline="", encoding="utf-8") as source:
        return _parse_sales(source)


def load_sales_from_text(content: str) -> list[Sale]:
    return _parse_sales(StringIO(content, newline=""))


def _parse_sales(source: TextIO) -> list[Sale]:
    reader = csv.DictReader(source)
    columns = set(reader.fieldnames or ())
    missing_columns = REQUIRED_COLUMNS - columns
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"CSV is missing required columns: {missing}")

    sales: list[Sale] = []
    for row_number, row in enumerate(reader, start=2):
        try:
            sales.append(
                Sale(
                    order_id=row["order_id"].strip(),
                    order_date=date.fromisoformat(row["order_date"].strip()),
                    product=row["product"].strip(),
                    category=row["category"].strip(),
                    region=row["region"].strip(),
                    quantity=int(row["quantity"]),
                    unit_price=Decimal(row["unit_price"]),
                )
            )
        except (AttributeError, InvalidOperation, TypeError, ValueError) as error:
            raise ValueError(f"Invalid sales data on CSV row {row_number}: {error}") from error
    return sales
