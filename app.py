import pandas as pd
import streamlit as st

import config
from utils import load_data

# Page configuration
st.set_page_config(
    page_title=f"{config.APP_TITLE} — Business overview",
    page_icon=":material/analytics:",
    layout="wide",
)

# Header
st.title("Business overview", icon=":material/analytics:", anchor=False)
st.caption(
    "Customer retention snapshot on the cleaned IBM Telco Customer Churn dataset "
    "(patterns show association, not causation)."
)

# Load cleaned, segmented data via cached helper
df = load_data()

# Core KPI calculations (no hardcoded numbers)
total_customers = len(df)
churned_customers = int((df["Churn"] == "Yes").sum())
active_customers = total_customers - churned_customers
churn_rate = churned_customers / total_customers * 100

monthly_revenue_at_risk = float(
    df.loc[df["Churn"] == "Yes", "MonthlyCharges"].sum()
)
avg_tenure_active = float(df.loc[df["Churn"] == "No", "tenure"].mean())
avg_tenure_churned = float(df.loc[df["Churn"] == "Yes", "tenure"].mean())
avg_monthly_active = float(df.loc[df["Churn"] == "No", "MonthlyCharges"].mean())
avg_monthly_churned = float(df.loc[df["Churn"] == "Yes", "MonthlyCharges"].mean())

# KPI row (4 equal-width cards)
k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Total customers",
    f"{total_customers:,}",
    border=True,
    height="stretch",
    help="Total rows in telco_churn_segmented.csv after data cleaning.",
)
k2.metric(
    "Active customers",
    f"{active_customers:,}",
    border=True,
    height="stretch",
    help="Customers with Churn = 'No'.",
)
k3.metric(
    "Churned customers",
    f"{churned_customers:,}",
    border=True,
    height="stretch",
    help="Customers with Churn = 'Yes'.",
)
k4.metric(
    "Churn rate",
    f"{churn_rate:.2f}%",
    border=True,
    height="stretch",
    help="Churned customers divided by total customers.",
)

st.space("small")

# Main row: Donut chart + Executive snapshot card
left_col, right_col = st.columns([3, 2], gap="medium")

status_df = pd.DataFrame(
    {
        "Status": ["Active", "Churned"],
        "Customers": [active_customers, churned_customers],
    }
)

with left_col.card(
    "Active vs churned customers",
    icon=":material/donut_large:",
    caption="Share of customer base by retention status",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["retained"], config.COLORS["churn"]],
            "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
            "legend": {"bottom": 0},
            "dataset": {"source": status_df},
            "series": [
                {
                    "name": "Customers",
                    "type": "pie",
                    "radius": ["50%", "76%"],
                    "center": ["50%", "44%"],
                    "avoidLabelOverlap": True,
                    "itemStyle": {"borderWidth": 2},
                    "label": {"show": True, "formatter": "{b}\n{d}%"},
                    "encode": {"itemName": "Status", "value": "Customers"},
                }
            ],
        },
        height=320,
        alt=(
            f"Of {total_customers:,} customers, {active_customers:,} "
            f"({100 - churn_rate:.2f}%) stayed and {churned_customers:,} "
            f"({churn_rate:.2f}%) churned."
        ),
    )

with right_col.card(
    "Retention snapshot",
    icon=":material/insights:",
    caption="Average profile comparison from cleaned dataset",
):
    st.metric(
        "Monthly revenue lost (churned)",
        f"${monthly_revenue_at_risk:,.2f}",
        help="Sum of MonthlyCharges across all churned customers.",
    )
    st.divider()
    snapshot_df = pd.DataFrame(
        {
            "Metric": ["Avg. tenure (months)", "Avg. monthly charge ($)"],
            "Active": [round(avg_tenure_active, 2), round(avg_monthly_active, 2)],
            "Churned": [round(avg_tenure_churned, 2), round(avg_monthly_churned, 2)],
        }
    )
    st.dataframe(
        snapshot_df,
        hide_index=True,
        width="stretch",
        alt="Churned customers have shorter tenure and higher average monthly charges than active customers.",
    )
    st.caption(
        "Use the Churn Analysis, Customer Segmentation, and Churn Prediction "
        "pages as they are added to explore drivers and individual risk."
    )
