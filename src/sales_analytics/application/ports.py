from collections.abc import Sequence
from typing import Protocol

from sales_analytics.domain.models import (
    CategorySales,
    MonthlySales,
    Sale,
    SalesMetrics,
)


class SalesRepository(Protocol):
    def replace_sales(self, sales: Sequence[Sale]) -> None: ...

    def get_metrics(self) -> SalesMetrics: ...

    def get_order_totals(self) -> list[int]: ...

    def get_monthly_sales(self) -> list[MonthlySales]: ...

    def get_category_sales(self) -> list[CategorySales]: ...
