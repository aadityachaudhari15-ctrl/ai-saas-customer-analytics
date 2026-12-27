import numpy as np
import pandas as pd
import streamlit as st

import config
from utils import load_data

# Page configuration
st.set_page_config(
    page_title=f"{config.APP_TITLE} — Churn analysis",
    page_icon=":material/bar_chart:",
    layout="wide",
)

st.title("Churn analysis", icon=":material/bar_chart:", anchor=False)
st.caption(
    "Explore which customer groups have higher churn rates across contract type, "
    "payment method, internet service, tenure, and monthly charges "
    "(patterns show association, not causation)."
)

# Load cleaned, segmented data via cached helper
df = load_data()

# Sidebar filters (empty selection means "all")
with st.sidebar:
    st.header("Filters", icon=":material/tune:")
    contract_options = sorted(df["Contract"].dropna().unique().tolist())
    selected_contracts = st.pills(
        "Contract type",
        contract_options,
        selection_mode="multi",
        key="ca_contract_filter",
    )

    internet_options = sorted(df["InternetService"].dropna().unique().tolist())
    selected_internet = st.pills(
        "Internet service",
        internet_options,
        selection_mode="multi",
        key="ca_internet_filter",
    )

    payment_options = sorted(df["PaymentMethod"].dropna().unique().tolist())
    selected_payments = st.multiselect(
        "Payment method",
        payment_options,
        key="ca_payment_filter",
        placeholder="All payment methods",
    )

# Apply active filters
filtered = df.copy()
if selected_contracts:
    filtered = filtered[filtered["Contract"].isin(selected_contracts)]
if selected_internet:
    filtered = filtered[filtered["InternetService"].isin(selected_internet)]
if selected_payments:
    filtered = filtered[filtered["PaymentMethod"].isin(selected_payments)]

# Summarize active filters
active_filters = []
if selected_contracts:
    active_filters.append(f"Contract: {', '.join(selected_contracts)}")
if selected_internet:
    active_filters.append(f"Internet: {', '.join(selected_internet)}")
if selected_payments:
    active_filters.append(f"Payment: {', '.join(selected_payments)}")
if active_filters:
    st.caption(f"Active filters — {' | '.join(active_filters)}")

# Handle empty filter result cleanly
if filtered.empty:
    st.info(
        "No customers match the selected filters. Clear one or more filters to view charts.",
        title="No matching rows",
    )
    st.stop()


def churn_summary(data: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Aggregate customers, churned count, and churn rate (%) for a category column."""
    summary = (
        data.assign(is_churn_flag=(data["Churn"] == "Yes").astype(int))
        .groupby(group_col, observed=False)
        .agg(
            Customers=("is_churn_flag", "count"),
            Churned=("is_churn_flag", "sum"),
        )
        .reset_index()
    )
    summary["ChurnRate"] = (summary["Churned"] / summary["Customers"] * 100).round(2)
    return summary.sort_values("ChurnRate", ascending=False).reset_index(drop=True)


# Filtered KPI row
total_customers = len(filtered)
churned_customers = int((filtered["Churn"] == "Yes").sum())
churn_rate = churned_customers / total_customers * 100
monthly_rev_lost = float(filtered.loc[filtered["Churn"] == "Yes", "MonthlyCharges"].sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers", f"{total_customers:,}", border=True, height="stretch")
k2.metric("Churned", f"{churned_customers:,}", border=True, height="stretch")
k3.metric("Churn rate", f"{churn_rate:.2f}%", border=True, height="stretch")
k4.metric("Monthly revenue lost", f"${monthly_rev_lost:,.0f}", border=True, height="stretch")

st.space("small")

# Row 1: Contract & Internet service
col1, col2 = st.columns(2, gap="medium")

contract_df = churn_summary(filtered, "Contract")
with col1.card(
    "Churn rate by contract",
    icon=":material/description:",
    caption="Percent of customers who left per contract length",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["churn"]],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 48, "right": 20, "top": 32, "bottom": 36},
            "dataset": {"source": contract_df},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "bar",
                    "barMaxWidth": 64,
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "Contract",
                        "y": "ChurnRate",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=280,
        alt="Churn rate by contract type, highest on month-to-month contracts.",
    )

internet_df = churn_summary(filtered, "InternetService")
with col2.card(
    "Churn rate by internet service",
    icon=":material/wifi:",
    caption="Percent of customers who left per internet plan",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["primary"]],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 48, "right": 20, "top": 32, "bottom": 36},
            "dataset": {"source": internet_df},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "bar",
                    "barMaxWidth": 64,
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "InternetService",
                        "y": "ChurnRate",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=280,
        alt="Churn rate by internet service, highest for fiber optic users.",
    )

st.space("small")

# Row 2: Payment method (horizontal bar chart for clean label readability)
payment_df = churn_summary(filtered, "PaymentMethod").sort_values(
    "ChurnRate", ascending=True
)
with st.card(
    "Churn rate by payment method",
    icon=":material/payments:",
    caption="Electronic check users show a much higher churn rate than automatic payments",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["accent"]],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 190, "right": 56, "top": 16, "bottom": 32},
            "dataset": {"source": payment_df},
            "xAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "yAxis": {"type": "category"},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "bar",
                    "barMaxWidth": 32,
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "ChurnRate",
                        "y": "PaymentMethod",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=250,
        alt="Horizontal bar chart of churn rate by payment method, highest for electronic check.",
    )

st.space("small")

# Row 3: Tenure bands & Monthly charges distribution
col3, col4 = st.columns(2, gap="medium")

tenure_bins = [-1, 12, 24, 36, 48, 60, 72]
tenure_labels = ["0-12 mo", "13-24 mo", "25-36 mo", "37-48 mo", "49-60 mo", "61-72 mo"]
tenure_data = filtered.assign(
    TenureBand=pd.cut(filtered["tenure"], bins=tenure_bins, labels=tenure_labels)
)
tenure_df = churn_summary(tenure_data, "TenureBand").sort_values("TenureBand")
tenure_df["TenureBand"] = tenure_df["TenureBand"].astype(str)

with col3.card(
    "Churn rate by tenure",
    icon=":material/schedule:",
    caption="Early-tenure customers (first 12 months) leave at a higher rate",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["churn"]],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 48, "right": 20, "top": 32, "bottom": 36},
            "dataset": {"source": tenure_df},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "line",
                    "smooth": True,
                    "symbolSize": 8,
                    "lineStyle": {"width": 3},
                    "areaStyle": {"opacity": 0.15},
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "TenureBand",
                        "y": "ChurnRate",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=300,
        alt="Churn rate drops steadily as customer tenure increases from 0-12 months to 61-72 months.",
    )

# Monthly charges histogram (Active vs Churned)
charge_edges = np.arange(15, 125, 10)
charge_labels = [f"${int(a)}-${int(b)}" for a, b in zip(charge_edges[:-1], charge_edges[1:])]
active_counts, _ = np.histogram(
    filtered.loc[filtered["Churn"] == "No", "MonthlyCharges"].dropna(),
    bins=charge_edges,
)
churned_counts, _ = np.histogram(
    filtered.loc[filtered["Churn"] == "Yes", "MonthlyCharges"].dropna(),
    bins=charge_edges,
)
charges_df = pd.DataFrame(
    {
        "ChargeBand": charge_labels,
        "Active": active_counts,
        "Churned": churned_counts,
    }
)

with col4.card(
    "Monthly charges distribution",
    icon=":material/attach_money:",
    caption="Customer count across monthly billing tiers (active vs churned)",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["retained"], config.COLORS["churn"]],
            "legend": {"top": 0},
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 50, "right": 18, "top": 36, "bottom": 48},
            "dataset": {"source": charges_df},
            "xAxis": {"type": "category", "axisLabel": {"rotate": 30}},
            "yAxis": {"type": "value"},
            "series": [
                {
                    "name": "Active",
                    "type": "bar",
                    "encode": {"x": "ChargeBand", "y": "Active"},
                },
                {
                    "name": "Churned",
                    "type": "bar",
                    "encode": {"x": "ChargeBand", "y": "Churned"},
                },
            ],
        },
        height=300,
        alt="Churned customers cluster more heavily in higher monthly charge bands ($70 and above).",
    )
