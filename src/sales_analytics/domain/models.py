from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Sale:
    order_id: str
    order_date: date
    product: str
    category: str
    region: str
    quantity: int
    unit_price: Decimal

    def __post_init__(self) -> None:
        for field_name in ("order_id", "product", "category", "region"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must not be empty")
        if self.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        if not self.unit_price.is_finite() or self.unit_price <= 0:
            raise ValueError("unit_price must be a positive, finite amount")
        if self.unit_price != self.unit_price.quantize(Decimal("0.01")):
            raise ValueError("unit_price must have no more than two decimal places")

    @property
    def unit_price_cents(self) -> int:
        return int(self.unit_price * 100)


@dataclass(frozen=True, slots=True)
class MonthlySales:
    month: str
    order_count: int
    revenue: Decimal


@dataclass(frozen=True, slots=True)
class CategorySales:
    category: str
    order_count: int
    units_sold: int
    revenue: Decimal


@dataclass(frozen=True, slots=True)
class SalesMetrics:
    total_revenue: Decimal
    order_count: int
    units_sold: int


@dataclass(frozen=True, slots=True)
class SalesReport:
    total_revenue: Decimal
    order_count: int
    units_sold: int
    average_order_value: float
    median_order_value: float
    order_value_stddev: float
    monthly_sales: tuple[MonthlySales, ...]
    category_sales: tuple[CategorySales, ...]
