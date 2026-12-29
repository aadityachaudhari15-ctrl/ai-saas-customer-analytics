# Executive Business Summary — Customer Churn Analytics

## 1. Objective
Analyze customer retention patterns in the cleaned **IBM Telco Customer Churn** dataset (7,032 customers after removing 11 blank `TotalCharges` rows with `tenure = 0`), segment customers by descriptive risk factors, and establish a baseline churn prediction model with an interactive dashboard.

> **Important note:** All findings reflect historical patterns (**association, not causation**). Any retention offer should be tested with a small pilot group before broad rollout.

## 2. Headline Snapshot
| Metric | Value |
|---|---|
| Total customers (cleaned) | 7,032 |
| Active customers (`Churn = No`) | 5,163 (73.42%) |
| Churned customers (`Churn = Yes`) | 1,869 (26.58%) |
| Monthly revenue lost (churned) | $139,130.85 |
| Avg. tenure — Active vs Churned | 37.65 mo vs 17.98 mo |
| Avg. monthly charge — Active vs Churned | $61.31 vs $74.44 |

## 3. High-Churn Segments Observed
- **Contract type:** Month-to-month contracts show **42.71%** churn (1,655 / 3,875) vs **11.28%** on one-year (166 / 1,472) and **2.85%** on two-year contracts (48 / 1,685).
- **Payment method:** Electronic check users show **45.29%** churn (1,071 / 2,365) vs **15.25%** for automatic credit card (232 / 1,521) and **16.73%** for automatic bank transfer (258 / 1,542).
- **Internet service:** Fiber optic customers show **41.89%** churn (1,297 / 3,096) vs **19.00%** for DSL (459 / 2,416) and **7.43%** for no internet service (113 / 1,520).
- **Tenure band:** First-year customers (0–12 months) show **47.68%** churn (1,037 / 2,175) vs **11.93%** for loyal customers with 37+ months (358 / 3,001).

## 4. Rule-Based Risk Segmentation (Descriptive)
One point is assigned for each factor: month-to-month contract, electronic check payment, tenure <= 12 months, and fiber optic internet (total score 0–4).

| Risk Segment | Score | Customers | Churned | Churn Rate |
|---|---|---|---|---|
| Low Risk | 0–1 | 3,295 | 210 | 6.37% |
| Medium Risk | 2 | 1,818 | 522 | 28.71% |
| High Risk | 3–4 | 1,919 | 1,137 | 59.25% |

- The **High Risk** group makes up **27.3%** of customers but accounts for **60.8%** of all churned customers.
- Among currently active accounts, **782** fall in the High Risk group representing **$60,787/month** in recurring charges.

## 5. Baseline Prediction Model (Logistic Regression)
Evaluated on **1,407** held-out test customers (trained on **5,625** rows, stratified 80/20 split, default 0.50 threshold):

| Metric | Value |
|---|---|
| Accuracy | 80.38% |
| Majority-class baseline accuracy | 73.42% |
| Precision | 64.76% |
| Recall | 57.49% |
| F1 score | 60.91% |

Confusion matrix `[[916, 117], [159, 215]]`: the model identified **215 of 374** churners and missed **159**.

## 6. Recommended Retention Pilots
1. **Contract upgrade incentives:** Test targeted incentives to move active High Risk month-to-month customers onto 1-year plans, tracking 90-day retention.
2. **Automatic payment onboarding:** Reduce friction to switch electronic check users to automatic credit card or bank transfer billing.
3. **First-year check-ins (0–12 months):** Schedule day 30, 90, and 180 check-ins for newly acquired fiber optic and higher-billing customers.
4. **Support & security bundles:** Evaluate bundling Online Security or Tech Support for high-monthly-charge accounts.

## 7. Limitations & Next Steps
- Public sample dataset (IBM Telco Customer Churn), not live company production data.
- Rule-based score was built from patterns in the same dataset (descriptive, not predictive).
- Baseline model has not yet undergone hyperparameter tuning, class-imbalance handling, or threshold optimization.
- Revenue impact estimates in the Streamlit simulator are illustrative and exclude offer/campaign costs.
