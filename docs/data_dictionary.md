# Data Dictionary — `telco_churn_segmented.csv`

Source dataset: **IBM Telco Customer Churn** (`WA_Fn-UseC_-Telco-Customer-Churn.csv`, Kaggle: `blastchar/telco-customer-churn`).

- **Raw rows:** 7,043 (21 columns)
- **Cleaned rows:** 7,032 (11 rows removed where `TotalCharges` was blank and `tenure = 0`)
- **Segmented file:** `data/cleaned/telco_churn_segmented.csv` (7,032 rows, 24 columns)

## Original Columns (21)

| Column | Type | Description | Values / Range |
|---|---|---|---|
| `customerID` | Text | Unique customer identifier | e.g., `7590-VHVEG` |
| `gender` | Categorical | Customer gender | `Female`, `Male` |
| `SeniorCitizen` | Integer | Whether the customer is a senior citizen | `0` (No), `1` (Yes) |
| `Partner` | Categorical | Whether the customer has a partner | `Yes`, `No` |
| `Dependents` | Categorical | Whether the customer has dependents | `Yes`, `No` |
| `tenure` | Integer | Months the customer has stayed with the company | `1` to `72` (after cleaning) |
| `PhoneService` | Categorical | Whether the customer has phone service | `Yes`, `No` |
| `MultipleLines` | Categorical | Whether the customer has multiple phone lines | `Yes`, `No`, `No phone service` |
| `InternetService` | Categorical | Internet service provider type | `DSL`, `Fiber optic`, `No` |
| `OnlineSecurity` | Categorical | Online security add-on | `Yes`, `No`, `No internet service` |
| `OnlineBackup` | Categorical | Online backup add-on | `Yes`, `No`, `No internet service` |
| `DeviceProtection` | Categorical | Device protection add-on | `Yes`, `No`, `No internet service` |
| `TechSupport` | Categorical | Tech support add-on | `Yes`, `No`, `No internet service` |
| `StreamingTV` | Categorical | Streaming TV add-on | `Yes`, `No`, `No internet service` |
| `StreamingMovies` | Categorical | Streaming movies add-on | `Yes`, `No`, `No internet service` |
| `Contract` | Categorical | Contract term | `Month-to-month`, `One year`, `Two year` |
| `PaperlessBilling` | Categorical | Whether the customer uses paperless billing | `Yes`, `No` |
| `PaymentMethod` | Categorical | Billing payment method | `Electronic check`, `Mailed check`, `Bank transfer (automatic)`, `Credit card (automatic)` |
| `MonthlyCharges` | Float | Monthly amount charged to the customer (USD) | Numeric |
| `TotalCharges` | Float | Total amount charged to the customer (USD); converted from text during cleaning | Numeric |
| `Churn` | Categorical | Target column: whether the customer left | `Yes`, `No` |

## Engineered Columns (3)

Added in `notebooks/03_segmentation.ipynb` for descriptive segmentation and BI reporting:

| Column | Type | Formula / Rule | Values / Range |
|---|---|---|---|
| `risk_score` | Integer | +1 each for `Contract == "Month-to-month"`, `PaymentMethod == "Electronic check"`, `tenure <= 12`, `InternetService == "Fiber optic"` | `0` to `4` |
| `is_churn` | Integer | Binary numeric encoding of `Churn` (`1` if `Yes`, `0` if `No`) | `0`, `1` |
| `risk_segment` | Categorical | `Low Risk` (score 0–1), `Medium Risk` (score 2), `High Risk` (score 3–4) | `Low Risk`, `Medium Risk`, `High Risk` |
