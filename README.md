# 🛒 Supermarket Sales Analysis

An end-to-end data analysis and business-intelligence project on real supermarket
transactions: data validation and cleaning, exploratory analysis, evidence-based
recommendations, and an interactive **Streamlit + Plotly** dashboard.

**Live demo:** https://github.com/vidusewofficial/supermarket-sales-analysis
![Dashboard overview](assets/screenshots/dashboard.png)

---

## Project overview

**Objective:** analyse supermarket transactions to discover sales trends, identify
high-performing product categories and branches, understand customer purchasing
behaviour, and generate actionable business insights.

| | |
|---|---|
| **Dataset** | [Kaggle – Supermarket Sales](https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales) |
| **Size** | 1,000 transactions × 17 columns |
| **Period** | 1 Jan 2019 – 30 Mar 2019 (89 days) |
| **Scope** | 3 branches (Yangon, Mandalay, Naypyitaw) · 6 product lines |
| **Raw file SHA-256** | `901aa9d1999df4c620b547a34b250912610a04342686c62cc2dfb82b163812a8` |

The raw CSV is stored unchanged in `data/raw/`. Its fingerprint is checked by the
loader and the tests, so anyone can confirm they are analysing the same file.

## Key findings

All figures are calculated from the data by `src/analysis.py`; the full report with
tables is generated in [`reports/business_insights.md`](reports/business_insights.md).

| Question | Answer |
|---|---|
| Total revenue | **$322,967** from 1,000 transactions (5,510 items, avg. $322.97) |
| Highest-revenue branch | **Branch C – Naypyitaw**, $110,569 (34.2%) – but only 4.1% ahead of the weakest branch |
| Best product line | **Food and beverages**, 17.4% of revenue; weakest: Health and beauty (15.2%) |
| Most used payment | **Ewallet** (34.5% of transactions) – effectively a three-way tie with Cash and Credit card |
| Busiest day | **Saturday**, $4,317 average revenue per day – 37% more than Monday |
| Peak hour | **19:00** (12.3% of revenue) |
| Top customer segment | **Members** 50.8% of revenue; **female** customers 52.0% – both close to 50/50 |

**Selected recommendations** (see the report for all eight):

1. **Staff and stock for Saturdays; promote Mondays** – Saturday earns 37% more per day.
2. **Copy what works between branches** – each branch leads different categories; Health and
   beauty at Branch A ($12.6K) is the weakest combination vs $20.0K at Branch B.
3. **Grow Health and beauty with female shoppers** – 62% of its revenue comes from men,
   the opposite of most categories.
4. **Encourage bigger baskets** – 8+ item transactions are 30% of transactions but 49% of revenue.

**Data-quality note:** the dataset's `gross income` column equals the 5% tax and the
"gross margin" is a constant 4.76%, so they are not real profit data. This project
therefore analyses **revenue** and draws no profit conclusions.

## Dashboard

The dashboard's design follows a dark-navy, glass-card reference design. Every
number on it is calculated live from the data.

**Features**

- **Six pages:** Dashboard · Sales trends · Products · Customers · Branches · Reports
- **Filters:** date range, branch and product category – every KPI, chart and insight updates
- **KPI cards** with sparklines and **% change vs the previous period of the same length**
- **Key insights** written automatically from the filtered data
- **Reports page:** the full insights report regenerated for the current filters
- **Downloads:** filtered transactions as CSV, report as Markdown
- Graceful handling of empty or very small selections

| Sales trends | Customers |
|---|---|
| ![Sales trends](assets/screenshots/sales_trends.png) | ![Customers](assets/screenshots/customers.png) |
| **Products** | **Branches** |
| ![Products](assets/screenshots/products.png) | ![Branches](assets/screenshots/branches.png) |

**Design decision:** the reference design plotted revenue and transactions on two
different y-axes in one chart. Dual-axis charts can make any two series look
related, so revenue is plotted on its own and the transaction count appears in the
tooltip and in a separate chart on the *Sales trends* page.

## Technologies

| Tool | Used for |
|---|---|
| Python 3.13 | Main language |
| Pandas, NumPy | Data loading, cleaning, aggregation |
| Matplotlib, Seaborn | Static charts in the notebook (`visualizations/`) |
| Plotly | Interactive dashboard charts |
| Streamlit | Dashboard web app |
| Jupyter | Exploratory data analysis notebook |
| pytest + Streamlit AppTest | Automated tests (84 tests) |
| Git & GitHub | Version control |

Tested with Python 3.13, pandas 3.1, NumPy 2.5, Plotly 7.2 and Streamlit 1.68.

## Project structure

```text
supermarket-sales-analysis/
├── data/
│   ├── raw/                       # original Kaggle CSV (never modified)
│   └── processed/                 # cleaned dataset (generated)
├── notebooks/
│   └── exploratory_data_analysis.ipynb
├── src/                           # all data logic – no UI code
│   ├── data_loader.py             # load + verify the raw CSV
│   ├── data_cleaning.py           # clean, validate, engineer features
│   ├── analysis.py                # every business calculation
│   └── report.py                  # generates reports/business_insights.md
├── dashboard/                     # Streamlit app – no business calculations
│   ├── app.py                     # entry point: data, filters, navigation
│   ├── components.py              # KPI cards, insight strip, styling
│   ├── charts.py                  # Plotly chart builders
│   └── app_pages/                 # one file per dashboard page
├── tests/                         # pytest suite (data, analysis, report, dashboard)
├── visualizations/                # PNG charts exported by the notebook
├── reports/                       # data dictionary + generated insights report
├── assets/                        # logo, design reference, screenshots
├── .streamlit/config.toml         # dark dashboard theme
├── config.py                      # paths, palette and constants
├── requirements.txt               # dashboard runtime dependencies
└── requirements-dev.txt          # + notebook, plotting and test dependencies
```

## Installation (Windows PowerShell)

```powershell
# 1. Get the code
git clone https://github.com/<your-username>/supermarket-sales-analysis.git
cd supermarket-sales-analysis

# 2. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
python -m pip install -r requirements-dev.txt
```

If `data/raw/` is empty, download the dataset from
[Kaggle](https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales) and place
`supermarket_sales - Sheet1.csv` in `data/raw/` (keep the original file name).

> macOS/Linux: activate with `source .venv/bin/activate`; all other commands are the same.

## Usage

```powershell
python -m src.data_loader          # data-understanding report for the raw file
python -m src.data_cleaning        # build data/processed/supermarket_sales_clean.csv
python -m src.report               # regenerate reports/business_insights.md
python -m pytest                   # run all 84 tests
streamlit run dashboard/app.py     # open the dashboard at http://localhost:8501
```

Open the notebook with `python -m jupyter notebook notebooks/exploratory_data_analysis.ipynb`,
or re-run it end-to-end with
`python -m nbconvert --to notebook --execute --inplace notebooks/exploratory_data_analysis.ipynb`.

## Analysis workflow

1. **Data collection** – real Kaggle CSV, verified by column list and SHA-256.
2. **Data understanding** – types, missing values (none), duplicates (none), business meaning
   of every column ([data dictionary](reports/data_dictionary.md)).
3. **Data cleaning** – snake_case columns, date/time conversion, duplicate and invalid-row
   handling, validation of categories, ranges and price × quantity + tax arithmetic, new
   features (month, week, weekday, weekend, hour, time of day).
4. **Exploratory analysis** – overall performance, category, branch/city, customer type,
   gender, payment, daily/weekly/monthly trends, weekday and hour patterns, ratings,
   basket size, correlations ([notebook](notebooks/exploratory_data_analysis.ipynb)).
5. **Business intelligence** – answers and recommendations calculated from the data.
6. **Dashboard** – interactive Streamlit app reusing the same analysis functions.
7. **Testing** – unit tests compare results with values computed directly from the raw
   CSV; dashboard tests drive the real app headlessly with Streamlit's AppTest.

## Deployment (Streamlit Community Cloud)

1. Push the repository to GitHub (including `data/` – the app needs the CSV).
2. On [share.streamlit.io](https://share.streamlit.io), create an app from the repo with
   main file **`dashboard/app.py`**.
3. Streamlit Cloud installs `requirements.txt` and applies `.streamlit/config.toml`.

If `data/processed/` is missing, the app rebuilds it automatically from `data/raw/`.

## Limitations

- Only three months of data, so seasonality cannot be assessed.
- No real cost data, so no profit analysis.
- Many group differences are only a few percent; with 1,000 transactions some may be
  due to chance.
- Observational data: findings are associations, and recommendations should be tested
  (e.g. A/B promotions) before roll-out.

## Data source & licence

Data: *Supermarket Sales* by Aung Pyae, published on
[Kaggle](https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales). Please check the
licence on the dataset page before redistributing the CSV.
