import sqlite3
from collections.abc import Sequence
from decimal import Decimal

from sales_analytics.domain.models import (
    CategorySales,
    MonthlySales,
    Sale,
    SalesMetrics,
)


class SQLiteSalesRepository:
    def __init__(self, database_path: str) -> None:
        self._connection = sqlite3.connect(database_path)
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sales (
                order_id TEXT NOT NULL,
                order_date TEXT NOT NULL,
                product TEXT NOT NULL,
                category TEXT NOT NULL,
                region TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents > 0)
            )
            """
        )
        self._connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_sales_order_date ON sales(order_date)"
        )
        self._connection.commit()

    def close(self) -> None:
        self._connection.close()

    def replace_sales(self, sales: Sequence[Sale]) -> None:
        rows = [
            (
                sale.order_id,
                sale.order_date.isoformat(),
                sale.product,
                sale.category,
                sale.region,
                sale.quantity,
                sale.unit_price_cents,
            )
            for sale in sales
        ]
        with self._connection:
            self._connection.execute("DELETE FROM sales")
            self._connection.executemany(
                """
                INSERT INTO sales (
                    order_id, order_date, product, category, region,
                    quantity, unit_price_cents
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

    def get_metrics(self) -> SalesMetrics:
        row = self._connection.execute(
            """
            SELECT COALESCE(SUM(quantity * unit_price_cents), 0),
                   COUNT(DISTINCT order_id),
                   COALESCE(SUM(quantity), 0)
            FROM sales
            """
        ).fetchone()
        return SalesMetrics(
            total_revenue=Decimal(row[0]) / 100,
            order_count=row[1],
            units_sold=row[2],
        )

    def get_order_totals(self) -> list[int]:
        rows = self._connection.execute(
            """
            SELECT SUM(quantity * unit_price_cents)
            FROM sales
            GROUP BY order_id
            ORDER BY order_id
            """
        ).fetchall()
        return [row[0] for row in rows]

    def get_monthly_sales(self) -> list[MonthlySales]:
        rows = self._connection.execute(
            """
            SELECT strftime('%Y-%m', order_date) AS month,
                   COUNT(DISTINCT order_id),
                   SUM(quantity * unit_price_cents)
            FROM sales
            GROUP BY month
            ORDER BY month
            """
        ).fetchall()
        return [
            MonthlySales(
                month=row[0],
                order_count=row[1],
                revenue=Decimal(row[2]) / 100,
            )
            for row in rows
        ]

    def get_category_sales(self) -> list[CategorySales]:
        rows = self._connection.execute(
            """
            SELECT category,
                   COUNT(DISTINCT order_id),
                   SUM(quantity),
                   SUM(quantity * unit_price_cents)
            FROM sales
            GROUP BY category
            ORDER BY category
            """
        ).fetchall()
        return [
            CategorySales(
                category=row[0],
                order_count=row[1],
                units_sold=row[2],
                revenue=Decimal(row[3]) / 100,
            )
            for row in rows
        ]
