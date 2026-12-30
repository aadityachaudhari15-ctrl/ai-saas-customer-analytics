# AI SaaS Customer Analytics: Churn Analysis

[![Live Streamlit App](https://img.shields.io/badge/Live%20Demo-Streamlit%20App-FF4B4B?logo=streamlit&logoColor=white)](https://ai-saas-customer-analytics-4l8st2x9fjcq5hhacha8hr.streamlit.app)

An end-to-end, beginner-friendly data analytics project on the IBM Telco Customer Churn dataset.
It covers data cleaning, EDA, SQL analysis, customer segmentation, a Power BI dashboard, a
basic churn prediction model, and a live multi-page Streamlit web app.

> Note on the title: "AI" refers to the basic machine learning model (Logistic Regression)
> used in this project. This is an analytics project, not a production AI product.

## Objective
Understand customer behaviour, find which customer groups have a higher churn rate, create
risk segments, and train a basic model that predicts whether a customer will churn.
(Churn = a customer stops using the service.)

## Dataset
- IBM Telco Customer Churn (Kaggle: blastchar/telco-customer-churn)
- 7,043 rows and 21 columns; 7,032 rows after cleaning
- Target column: Churn (Yes / No)

## Tools Used
Python (Pandas, NumPy, Matplotlib, Seaborn, scikit-learn, joblib), Streamlit (Apache ECharts),
Jupyter Notebook, MySQL Workbench (SQL), Power BI Desktop

## Project Structure
```
AI_SaaS_Customer_Analytics/
|-- data/
|   |-- raw/          original Kaggle file
|   |-- cleaned/      cleaned and segmented CSV files
|-- models/           saved model, scaler, feature columns and metrics.json
|-- notebooks/        01_data_cleaning, 02_eda, 03_segmentation, 04_churn_model
|-- pages/            Churn Analysis, Customer Segmentation, Churn Prediction, Business Insights
|-- sql/              telco_churn_queries.sql
|-- powerbi/          Churn_dashboard.pbix
|-- images/           charts and dashboard screenshot
|-- docs/             business_summary.md, data_dictionary.md
|-- .streamlit/       config.toml (custom dark navy theme)
|-- .gitattributes    excludes notebooks from GitHub language stats
|-- .gitignore        ignores venv, cache and notebook checkpoints
|-- app.py            Streamlit entry point (Business Overview)
|-- config.py         shared paths, theme colors and segment settings
|-- utils.py          cached data/model loaders and prediction helper
|-- requirements.txt
|-- README.md
```

## Workflow
1. Data cleaning (Python, Pandas)
2. Exploratory data analysis (charts and KPIs)
3. SQL analysis (MySQL)
4. Customer segmentation (rule-based risk score)
5. Power BI dashboard
6. Churn prediction (Logistic Regression)

## 1. Data Cleaning
- TotalCharges was stored as text; converted it to numbers.
- 11 rows had a blank TotalCharges. All of them had tenure = 0 (brand new customers), so
  they were removed. Rows: 7,043 -> 7,032.
- No duplicate rows and no duplicate customerID were found.
- Category values (Yes/No, Contract, PaymentMethod, etc.) were consistent.
- Output: data/cleaned/telco_churn_cleaned.csv

## 2. Key Findings (from this dataset)
- Total customers: 7,032 | Churned: 1,869 | Churn rate: 26.58%
- Churned customers had an average tenure of 17.98 months (stayed: 37.65 months).
- Churned customers paid a higher average monthly charge: 74.44 (stayed: 61.31).

| Contract | Customers | Churned | Churn rate |
|---|---|---|---|
| Month-to-month | 3,875 | 1,655 | 42.71% |
| One year | 1,472 | 166 | 11.28% |
| Two year | 1,685 | 48 | 2.85% |

| Payment method | Customers | Churned | Churn rate |
|---|---|---|---|
| Electronic check | 2,365 | 1,071 | 45.29% |
| Mailed check | 1,604 | 308 | 19.20% |
| Bank transfer (automatic) | 1,542 | 258 | 16.73% |
| Credit card (automatic) | 1,521 | 232 | 15.25% |

| Internet service | Customers | Churned | Churn rate |
|---|---|---|---|
| Fiber optic | 3,096 | 1,297 | 41.89% |
| DSL | 2,416 | 459 | 19.00% |
| No internet | 1,520 | 113 | 7.43% |

| Tenure segment | Customers | Churned | Churn rate |
|---|---|---|---|
| New (0-12 months) | 2,175 | 1,037 | 47.68% |
| Mid (13-36 months) | 1,856 | 474 | 25.54% |
| Loyal (37+ months) | 3,001 | 358 | 11.93% |

These are patterns (associations) in the data. They do not prove what caused customers to leave.

## 3. SQL Analysis
All queries are in `sql/telco_churn_queries.sql`. Concepts used: SELECT, WHERE, COUNT, SUM,
AVG, ROUND, GROUP BY, ORDER BY, CASE WHEN and JOIN (with a small contract_info table).
Results were cross-checked with Python (for example 1,869 churned customers and a 42.71%
churn rate for month-to-month contracts).

## 4. Customer Segmentation
A rule-based risk score (0 to 4). One point is added for each of these:
- Month-to-month contract
- Electronic check payment
- Tenure of 12 months or less
- Fiber optic internet

| Segment | Score | Customers | Churned | Churn rate |
|---|---|---|---|---|
| Low Risk | 0-1 | 3,295 | 210 | 6.37% |
| Medium Risk | 2 | 1,818 | 522 | 28.71% |
| High Risk | 3-4 | 1,919 | 1,137 | 59.25% |

The High Risk group is about 27% of customers but contains about 61% of all churned customers.
The score was built from patterns in the same dataset, so it describes the data. It is not a
prediction.

## 5. Power BI Dashboard
![Power BI Dashboard](images/dashboard.png)

- KPI cards: Total Customers, Churned Customers, Churn Rate
- Charts: churn rate by Contract, PaymentMethod, risk_segment and InternetService
- Slicers: Contract, InternetService, risk_segment
- File: `powerbi/Churn_dashboard.pbix`

## 6. Churn Prediction Model
- Model: Logistic Regression (scikit-learn)
- Preparation: one-hot encoding (30 features), StandardScaler, 80/20 train-test split
  (stratified, random_state = 42). Test set = 1,407 customers.

| Metric | Value |
|---|---|
| Accuracy | 0.8038 |
| Precision | 0.6476 |
| Recall | 0.5749 |
| F1 score | 0.6091 |
| Baseline accuracy (always predict "No") | 0.7342 |

Confusion matrix (rows = actual, columns = predicted; order: Stayed, Left):
```
[[916 117]
 [159 215]]
```
![Confusion Matrix](images/confusion_matrix.png)

The model is better than the baseline, but it is a basic model. It found 215 of the 374 customers
who left (recall 57.49%) and missed 159.

## 7. Interactive Streamlit Dashboard
Live app: [https://ai-saas-customer-analytics-4l8st2x9fjcq5hhacha8hr.streamlit.app](https://ai-saas-customer-analytics-4l8st2x9fjcq5hhacha8hr.streamlit.app)

- **Business Overview (`app.py`):** KPI cards, active vs churned donut chart, monthly revenue lost, and profile comparison.
- **Churn Analysis (`pages/1_Churn_Analysis.py`):** Live sidebar filters and interactive charts for Contract, Internet Service, Payment Method, Tenure, and Monthly Charges.
- **Customer Segmentation (`pages/2_Customer_Segmentation.py`):** Low/Medium/High Risk metrics, Score 0–4 breakdown, and filterable retention priority table with CSV export.
- **Churn Prediction (`pages/3_Churn_Prediction.py`):** Live customer churn simulator powered by `utils.predict_churn()` plus model metrics and confusion matrix loaded from `models/metrics.json`.
- **Business Insights (`pages/4_Business_Insights.py`):** Key findings, interactive what-if revenue recovery simulator, pilot recommendations, and limitations.

## Limitations
- Public sample dataset, not a real company's internal data.
- Findings show association, not cause.
- Basic model: no hyperparameter tuning and only one algorithm tried.
- Segment rules were chosen from patterns in the same dataset.

## How to Run
1. Install Python (3.12 recommended).
2. `pip install -r requirements.txt`
3. Run the Streamlit dashboard:
   ```bash
   streamlit run app.py
   ```
4. To re-run the notebooks, install `jupyter`, `ipykernel`, `matplotlib`, and `seaborn`, then open
   notebooks 01 to 04 in order. Notebooks 01 and 02 use paths relative to the project folder;
   notebooks 03 and 04 find the data folder automatically.

## Author
Aaditya Chaudhari
