# Data Dictionary – Supermarket Sales

**Source:** [Kaggle – Supermarket Sales (aungpyaeap)](https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales)
**File:** `data/raw/supermarket_sales - Sheet1.csv` (kept exactly as downloaded)
**SHA-256:** `901aa9d1999df4c620b547a34b250912610a04342686c62cc2dfb82b163812a8`
**Size:** 1,000 rows × 17 columns · one row = one sales transaction (invoice)
**Period:** 1 Jan 2019 – 30 Mar 2019 (89 days, sales recorded on every day)

| Column | Type (raw) | Business meaning | Values / range |
|---|---|---|---|
| Invoice ID | text | Unique transaction identifier | 1,000 unique |
| Branch | text | Store branch | A, B, C |
| City | text | City of the branch (1 city per branch) | A = Yangon, B = Mandalay, C = Naypyitaw |
| Customer type | text | Loyalty-card member or walk-in customer | Member, Normal |
| Gender | text | Customer gender | Female, Male |
| Product line | text | Product category of the purchase | 6 categories |
| Unit price | number | Price of one item (USD) | 10.08 – 99.96 |
| Quantity | integer | Number of items bought | 1 – 10 |
| Tax 5% | number | 5% sales tax on `Unit price × Quantity` | 0.51 – 49.65 |
| Total | number | Amount paid incl. tax (**revenue**) | 10.68 – 1,042.65 |
| Date | text → date | Purchase date (`M/D/YYYY`) | 2019-01-01 – 2019-03-30 |
| Time | text → time | Purchase time (`HH:MM`) | 10:00 – 20:59 |
| Payment | text | Payment method | Cash, Credit card, Ewallet |
| cogs | number | `Unit price × Quantity` (sales before tax) | 10.17 – 993.00 |
| gross margin percentage | number | Constant 4.76% for every row | single value |
| gross income | number | Equal to `Tax 5%` on every row | 0.51 – 49.65 |
| Rating | number | Customer satisfaction score | 4.0 – 10.0 |

## Data quality findings (Stage 2)

- **No missing values and no duplicate rows**; every Invoice ID is unique.
- **`Date` and `Time` are stored as text** → must be converted to datetime (Stage 3).
- **Internal arithmetic is consistent:** `cogs = Unit price × Quantity`, `Tax 5% = 0.05 × cogs`, `Total = cogs + Tax 5%` (verified on all rows).
- **Limitation – profit columns are not real profit.** `gross income` is identical to `Tax 5%`, and `gross margin percentage` is the constant 0.05 / 1.05 = 4.76%. They are a by-product of how the dataset was built, not actual cost data, so this project does **not** draw profit conclusions from them. `Total` is used as revenue.
- Categories are well balanced (branches 328–340 rows, members/normal ≈ 50/50, gender ≈ 50/50), which means differences between groups will be small – insights must be stated with that in mind.
