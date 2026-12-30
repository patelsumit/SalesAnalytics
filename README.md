# Retail Sales Analytics

A small, runnable retail sales analysis project that uses SQLite for persisted
data and SQL aggregations, NumPy for order-value statistics, and CSV extracts
that Tableau can connect to.

## Requirements

- Python 3.10 or newer
- NumPy, pandas, and Streamlit (installed from `pyproject.toml`)
- Tableau Desktop or Tableau Public for visualization

## Quick start

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
sales-analysis
```

The CLI accepts custom paths:

```bash
sales-analysis \
  --input data/sample_sales.csv \
  --database output/sales.db \
  --tableau-dir output/tableau
```

## Dashboard

Start the interactive dashboard from the project root:

```bash
streamlit run src/sales_analytics/presentation/streamlit_app.py
```

The dashboard opens in your browser, starts with the included sample data, and
accepts a replacement CSV with the required columns shown in the uploader. It
displays revenue and order metrics, monthly and category charts, and provides
Tableau-ready CSV downloads. If Streamlit does not open a browser, visit the
local URL printed in the terminal (usually `http://localhost:8501`).

The SQLite database is recreated from the input CSV on each run. The Tableau
directory receives `sales_by_month.csv` and `sales_by_category.csv`.

## Dashboard screenshots

The screenshots below use the included sample dataset.

![Dashboard overview showing sales metrics and charts](docs/images/dashboard-overview.png)

![Order value statistics and Tableau CSV downloads](docs/images/dashboard-statistics-and-exports.png)

## Tableau

In Tableau, choose **Connect → Text file** and open either CSV in
`output/tableau/`. Each file is a self-contained aggregate extract:

- `sales_by_month.csv`: month, order count, and revenue
- `sales_by_category.csv`: category, order count, units sold, and revenue

For custom or row-level SQL analysis, connect Tableau to `output/sales.db`
using its SQLite connector (or a SQLite driver if your Tableau installation
requires one). The `sales` table stores one row per order line.

## Architecture

```text
src/sales_analytics/
├── application/       # Use case and repository port
├── domain/            # Validated entities and report models
├── infrastructure/    # CSV input, SQLite persistence, Tableau CSV output
└── presentation/      # CLI and Streamlit dashboard adapters
```

The application depends on a repository protocol, not SQLite itself. The
infrastructure package implements that port; the CLI wires the adapters
together. SQL computes revenue and business-dimension rollups. NumPy computes
mean, median, and population standard deviation from SQL-derived order totals.

## Tests

```bash
python -m unittest discover -s tests -v
```
