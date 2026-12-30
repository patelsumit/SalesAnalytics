from pathlib import Path

import pandas as pd
import streamlit as st

from sales_analytics.application.analyze_sales import AnalyzeSales
from sales_analytics.domain.models import SalesReport
from sales_analytics.infrastructure.csv_sales_loader import load_sales_from_text
from sales_analytics.infrastructure.sqlite_sales_repository import SQLiteSalesRepository
from sales_analytics.infrastructure.tableau_exporter import tableau_csv_contents


st.set_page_config(page_title="Retail Sales Analytics", page_icon="📊", layout="wide")

SAMPLE_DATA_PATH = Path(__file__).resolve().parents[3] / "data" / "sample_sales.csv"


@st.cache_data(show_spinner="Analyzing sales...")
def analyze_csv(csv_content: bytes) -> SalesReport:
    content = csv_content.decode("utf-8-sig")
    sales = load_sales_from_text(content)
    repository = SQLiteSalesRepository(":memory:")
    try:
        return AnalyzeSales(repository).execute(sales)
    finally:
        repository.close()


def main() -> None:
    st.title("Retail Sales Analytics")
    st.caption("Explore sales performance, order values, and Tableau-ready exports.")

    with st.sidebar:
        st.header("Data source")
        uploaded_file = st.file_uploader(
            "Upload a sales CSV",
            type=["csv"],
            help="Required columns: order_id, order_date, product, category, region, quantity, unit_price",
        )
        if uploaded_file is None:
            st.caption("Showing the included sample dataset.")
            csv_content = SAMPLE_DATA_PATH.read_bytes()
            source_name = SAMPLE_DATA_PATH.name
        else:
            csv_content = uploaded_file.getvalue()
            source_name = uploaded_file.name

    try:
        report = analyze_csv(csv_content)
    except (UnicodeDecodeError, ValueError) as error:
        st.error(f"Could not analyze {source_name}: {error}")
        st.stop()

    st.caption(f"Data source: {source_name}")
    revenue_col, orders_col, units_col, average_col = st.columns(4)
    revenue_col.metric("Total revenue", f"${report.total_revenue:,.2f}")
    orders_col.metric("Orders", f"{report.order_count:,}")
    units_col.metric("Units sold", f"{report.units_sold:,}")
    average_col.metric("Average order value", f"${report.average_order_value:,.2f}")

    monthly_col, category_col = st.columns(2)
    with monthly_col:
        st.subheader("Revenue by month")
        monthly_data = pd.DataFrame(
            [
                {"Month": row.month, "Revenue": float(row.revenue)}
                for row in report.monthly_sales
            ]
        ).set_index("Month")
        st.line_chart(monthly_data, y="Revenue")

    with category_col:
        st.subheader("Revenue by category")
        category_data = pd.DataFrame(
            [
                {"Category": row.category, "Revenue": float(row.revenue)}
                for row in report.category_sales
            ]
        ).set_index("Category")
        st.bar_chart(category_data, y="Revenue")

    with st.expander("Order value statistics"):
        mean_col, median_col, deviation_col = st.columns(3)
        mean_col.metric("Mean", f"${report.average_order_value:,.2f}")
        median_col.metric("Median", f"${report.median_order_value:,.2f}")
        deviation_col.metric("Population standard deviation", f"${report.order_value_stddev:,.2f}")

    monthly_csv, category_csv = tableau_csv_contents(report)
    st.subheader("Download Tableau extracts")
    monthly_download, category_download = st.columns(2)
    monthly_download.download_button(
        "Download monthly sales CSV",
        data=monthly_csv,
        file_name="sales_by_month.csv",
        mime="text/csv",
    )
    category_download.download_button(
        "Download category sales CSV",
        data=category_csv,
        file_name="sales_by_category.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
