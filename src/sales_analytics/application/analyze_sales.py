from collections.abc import Sequence

import numpy as np

from sales_analytics.application.ports import SalesRepository
from sales_analytics.domain.models import Sale, SalesReport


class AnalyzeSales:
    def __init__(self, repository: SalesRepository) -> None:
        self._repository = repository

    def execute(self, sales: Sequence[Sale]) -> SalesReport:
        if not sales:
            raise ValueError("The input contains no sales to analyze")

        self._repository.replace_sales(sales)
        metrics = self._repository.get_metrics()
        order_values = np.asarray(self._repository.get_order_totals(), dtype=np.float64) / 100

        return SalesReport(
            total_revenue=metrics.total_revenue,
            order_count=metrics.order_count,
            units_sold=metrics.units_sold,
            average_order_value=float(np.mean(order_values)),
            median_order_value=float(np.median(order_values)),
            order_value_stddev=float(np.std(order_values)),
            monthly_sales=tuple(self._repository.get_monthly_sales()),
            category_sales=tuple(self._repository.get_category_sales()),
        )
