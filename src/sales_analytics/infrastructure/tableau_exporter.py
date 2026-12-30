import csv
from io import StringIO
from pathlib import Path

from sales_analytics.domain.models import SalesReport


def tableau_csv_contents(report: SalesReport) -> tuple[str, str]:
    monthly_output = StringIO(newline="")
    monthly_writer = csv.writer(monthly_output)
    monthly_writer.writerow(("month", "order_count", "revenue"))
    monthly_writer.writerows(
        (row.month, row.order_count, f"{row.revenue:.2f}")
        for row in report.monthly_sales
    )

    category_output = StringIO(newline="")
    category_writer = csv.writer(category_output)
    category_writer.writerow(("category", "order_count", "units_sold", "revenue"))
    category_writer.writerows(
        (
            row.category,
            row.order_count,
            row.units_sold,
            f"{row.revenue:.2f}",
        )
        for row in report.category_sales
    )
    return monthly_output.getvalue(), category_output.getvalue()


def export_tableau_csvs(report: SalesReport, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    monthly_path = output_dir / "sales_by_month.csv"
    category_path = output_dir / "sales_by_category.csv"
    monthly_csv, category_csv = tableau_csv_contents(report)
    monthly_path.write_text(monthly_csv, encoding="utf-8", newline="")
    category_path.write_text(category_csv, encoding="utf-8", newline="")
    return monthly_path, category_path
