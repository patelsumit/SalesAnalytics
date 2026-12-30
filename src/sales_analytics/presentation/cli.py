import argparse
from pathlib import Path

from sales_analytics.application.analyze_sales import AnalyzeSales
from sales_analytics.infrastructure.csv_sales_loader import load_sales
from sales_analytics.infrastructure.sqlite_sales_repository import SQLiteSalesRepository
from sales_analytics.infrastructure.tableau_exporter import export_tableau_csvs


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze retail sales and export Tableau CSVs.")
    parser.add_argument("--input", type=Path, default=Path("data/sample_sales.csv"))
    parser.add_argument("--database", type=Path, default=Path("output/sales.db"))
    parser.add_argument("--tableau-dir", type=Path, default=Path("output/tableau"))
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    sales = load_sales(args.input)
    args.database.parent.mkdir(parents=True, exist_ok=True)

    repository = SQLiteSalesRepository(str(args.database))
    try:
        report = AnalyzeSales(repository).execute(sales)
    finally:
        repository.close()

    exported_paths = export_tableau_csvs(report, args.tableau_dir)
    print(f"Revenue: ${report.total_revenue:,.2f}")
    print(f"Orders: {report.order_count} | Units sold: {report.units_sold}")
    print(
        "Order value: "
        f"mean ${report.average_order_value:,.2f}, "
        f"median ${report.median_order_value:,.2f}, "
        f"std dev ${report.order_value_stddev:,.2f}"
    )
    print("Tableau extracts:")
    for path in exported_paths:
        print(f"  {path}")
    return 0
