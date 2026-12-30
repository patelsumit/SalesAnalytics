import csv
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from sales_analytics.application.analyze_sales import AnalyzeSales
from sales_analytics.domain.models import Sale
from sales_analytics.infrastructure.csv_sales_loader import load_sales, load_sales_from_text
from sales_analytics.infrastructure.sqlite_sales_repository import SQLiteSalesRepository
from sales_analytics.infrastructure.tableau_exporter import export_tableau_csvs


def make_sale(
    order_id: str,
    order_date: date,
    category: str,
    quantity: int,
    unit_price: str,
) -> Sale:
    return Sale(
        order_id=order_id,
        order_date=order_date,
        product=f"{category} item",
        category=category,
        region="West",
        quantity=quantity,
        unit_price=Decimal(unit_price),
    )


class SalesAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = SQLiteSalesRepository(":memory:")

    def tearDown(self) -> None:
        self.repository.close()

    def test_sql_and_numpy_report_handles_multi_line_orders(self) -> None:
        sales = [
            make_sale("A", date(2025, 1, 3), "Home", 2, "10.00"),
            make_sale("A", date(2025, 1, 3), "Home", 1, "5.00"),
            make_sale("B", date(2025, 2, 1), "Office", 1, "20.00"),
        ]

        report = AnalyzeSales(self.repository).execute(sales)

        self.assertEqual(report.total_revenue, Decimal("45"))
        self.assertEqual(report.order_count, 2)
        self.assertEqual(report.units_sold, 4)
        self.assertEqual(report.average_order_value, 22.5)
        self.assertEqual(report.median_order_value, 22.5)
        self.assertEqual(report.order_value_stddev, 2.5)
        self.assertEqual([row.month for row in report.monthly_sales], ["2025-01", "2025-02"])
        self.assertEqual(
            [(row.category, row.revenue) for row in report.category_sales],
            [("Home", Decimal("25")), ("Office", Decimal("20"))],
        )

    def test_empty_sales_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "no sales"):
            AnalyzeSales(self.repository).execute([])

    def test_sample_csv_loads_and_tableau_exports_have_expected_columns(self) -> None:
        project_root = Path(__file__).resolve().parents[1]
        sales = load_sales(project_root / "data" / "sample_sales.csv")
        report = AnalyzeSales(self.repository).execute(sales)

        with tempfile.TemporaryDirectory() as temp_dir:
            monthly_path, category_path = export_tableau_csvs(report, Path(temp_dir))

            with monthly_path.open(newline="", encoding="utf-8") as source:
                monthly_rows = list(csv.reader(source))
            with category_path.open(newline="", encoding="utf-8") as source:
                category_rows = list(csv.reader(source))

        self.assertEqual(monthly_rows[0], ["month", "order_count", "revenue"])
        self.assertEqual(category_rows[0], ["category", "order_count", "units_sold", "revenue"])
        self.assertEqual(len(monthly_rows), 4)
        self.assertEqual(len(category_rows), 5)

    def test_invalid_money_precision_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "two decimal places"):
            make_sale("A", date(2025, 1, 1), "Home", 1, "1.001")

    def test_uploaded_csv_text_uses_the_same_validation(self) -> None:
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            load_sales_from_text("order_id,quantity\nA,1\n")


if __name__ == "__main__":
    unittest.main()
