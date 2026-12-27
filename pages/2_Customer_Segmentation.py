import pandas as pd
import streamlit as st

import config
from utils import load_data

# Page configuration
st.set_page_config(
    page_title=f"{config.APP_TITLE} — Customer segmentation",
    page_icon=":material/groups:",
    layout="wide",
)

st.title("Customer segmentation", icon=":material/groups:", anchor=False)
st.caption(
    "Rule-based risk score (0 to 4) adding 1 point each for: month-to-month contract, "
    "electronic check payment, tenure of 12 months or less, and fiber optic internet. "
    "This describes patterns in the dataset; it is not a prediction."
)

# Load cleaned, segmented data via cached helper
df = load_data()

# Ensure numeric flag exists safely
if "is_churn" not in df.columns:
    df = df.assign(is_churn=(df["Churn"] == "Yes").astype(int))

# Aggregate by risk_segment in logical Low -> Medium -> High order
seg_summary = (
    df.groupby("risk_segment", observed=False)
    .agg(
        Customers=("is_churn", "count"),
        Churned=("is_churn", "sum"),
        MonthlyRevenue=("MonthlyCharges", "sum"),
    )
    .reindex(config.RISK_ORDER)
    .reset_index()
)
seg_summary["ChurnRate"] = (seg_summary["Churned"] / seg_summary["Customers"] * 100).round(2)

# Top 3 KPI cards (one per segment, consistent structure)
k1, k2, k3 = st.columns(3, gap="medium")
for col, row in zip([k1, k2, k3], seg_summary.itertuples()):
    col.metric(
        f"{row.risk_segment} customers",
        f"{int(row.Customers):,}",
        delta=f"{row.ChurnRate:.2f}% churn",
        delta_color="off",
        border=True,
        height="stretch",
        help=f"{int(row.Churned):,} churned | Monthly revenue: ${row.MonthlyRevenue:,.0f}",
    )

# Dynamic concentration insight
total_customers = len(df)
total_churned = int(df["is_churn"].sum())
high_row = seg_summary.loc[seg_summary["risk_segment"] == "High Risk"].iloc[0]
high_cust_share = high_row["Customers"] / total_customers * 100
high_churn_share = high_row["Churned"] / total_churned * 100
high_active_mrr = float(
    df.loc[(df["risk_segment"] == "High Risk") & (df["Churn"] == "No"), "MonthlyCharges"].sum()
)

st.info(
    f"The **High Risk** group represents **{high_cust_share:.1f}%** of customers "
    f"but accounts for **{high_churn_share:.1f}%** of all churned customers. "
    f"**${high_active_mrr:,.0f}/month** in revenue comes from currently active High Risk accounts.",
    icon=":material/lightbulb:",
)

st.space("small")

# Row 1: Risk segment chart & Risk score (0-4) chart
col1, col2 = st.columns(2, gap="medium")

with col1.card(
    "Churn rate by risk segment",
    icon=":material/bar_chart:",
    caption="Ordered Low to High risk based on rule-based score",
):
    st.echarts_chart(
        {
            "color": [config.RISK_COLORS[seg] for seg in config.RISK_ORDER],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 48, "right": 20, "top": 32, "bottom": 36},
            "dataset": {"source": seg_summary[["risk_segment", "Customers", "Churned", "ChurnRate"]]},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "bar",
                    "colorBy": "data",
                    "barMaxWidth": 72,
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "risk_segment",
                        "y": "ChurnRate",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=300,
        alt="Churn rate rises sharply from Low Risk (6.37%) to Medium Risk (28.71%) to High Risk (59.25%).",
    )

# Aggregate by risk_score (0 to 4)
score_summary = (
    df.groupby("risk_score", observed=False)
    .agg(
        Customers=("is_churn", "count"),
        Churned=("is_churn", "sum"),
    )
    .reset_index()
    .sort_values("risk_score")
)
score_summary["ChurnRate"] = (
    score_summary["Churned"] / score_summary["Customers"] * 100
).round(2)
score_summary["RiskScore"] = "Score " + score_summary["risk_score"].astype(int).astype(str)

with col2.card(
    "Churn rate by risk score (0–4)",
    icon=":material/trending_up:",
    caption="Churn rate across 0 to 4 risk factors",
):
    st.echarts_chart(
        {
            "color": [config.COLORS["churn"]],
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {"type": "shadow"},
            },
            "grid": {"left": 48, "right": 20, "top": 32, "bottom": 36},
            "dataset": {"source": score_summary[["RiskScore", "Customers", "Churned", "ChurnRate"]]},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "{value}%"}},
            "series": [
                {
                    "name": "Churn rate (%)",
                    "type": "bar",
                    "barMaxWidth": 56,
                    "label": {
                        "show": True,
                        "position": "top",
                        "formatter": "{@ChurnRate}%",
                    },
                    "encode": {
                        "x": "RiskScore",
                        "y": "ChurnRate",
                        "tooltip": ["Customers", "Churned", "ChurnRate"],
                    },
                }
            ],
        },
        height=300,
        alt="Churn rate increases steadily with each risk factor, from score 0 (2.99%) to score 4 (71.16%).",
    )

st.space("small")

# Row 2: Actionable Retention Target Table
with st.card(
    "Retention priority table",
    icon=":material/table_view:",
    caption="Top accounts sorted by monthly charges for outreach planning",
):
    c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
    selected_segments = c1.pills(
        "Risk segment",
        config.RISK_ORDER,
        default=["High Risk"],
        selection_mode="multi",
        key="seg_table_risk",
    )
    status_choice = c2.segmented_control(
        "Customer status",
        ["Active only", "Churned only", "All"],
        default="Active only",
        required=True,
        key="seg_table_status",
    )

    table_df = df.copy()
    if selected_segments:
        table_df = table_df[table_df["risk_segment"].isin(selected_segments)]
    if status_choice == "Active only":
        table_df = table_df[table_df["Churn"] == "No"]
    elif status_choice == "Churned only":
        table_df = table_df[table_df["Churn"] == "Yes"]

    display_cols = [
        "customerID",
        "risk_segment",
        "risk_score",
        "Contract",
        "PaymentMethod",
        "InternetService",
        "tenure",
        "MonthlyCharges",
        "Churn",
    ]
    export_df = (
        table_df[display_cols]
        .sort_values(["risk_score", "MonthlyCharges"], ascending=[False, False])
        .reset_index(drop=True)
    )

    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    c3.download_button(
        "Export CSV",
        data=csv_bytes,
        file_name="segmented_customers.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
        disabled=export_df.empty,
    )

    if export_df.empty:
        st.info("No customers match the selected filters.")
    else:
        st.caption(f"Showing **{len(export_df):,}** matching customers (sorted by risk score and monthly charge).")
        st.dataframe(
            export_df,
            hide_index=True,
            width="stretch",
            height=340,
            column_config={
                "customerID": st.column_config.TextColumn("Customer ID"),
                "risk_segment": st.column_config.TextColumn("Risk segment"),
                "risk_score": st.column_config.NumberColumn("Score", format="%d"),
                "PaymentMethod": st.column_config.TextColumn("Payment method"),
                "InternetService": st.column_config.TextColumn("Internet service"),
                "tenure": st.column_config.NumberColumn("Tenure (mo)", format="%d"),
                "MonthlyCharges": st.column_config.NumberColumn("Monthly charge", format="$%.2f"),
            },
            alt="Filtered customer list sorted by risk score and monthly billing for retention outreach.",
        )
