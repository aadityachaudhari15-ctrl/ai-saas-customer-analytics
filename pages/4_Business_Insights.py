import pandas as pd
import streamlit as st

import config
from utils import load_data, load_model_artifacts

# Page configuration
st.set_page_config(
    page_title=f"{config.APP_TITLE} — Business insights",
    page_icon=":material/lightbulb:",
    layout="wide",
)

st.title("Business insights & recommendations", icon=":material/lightbulb:", anchor=False)
st.caption(
    "Key patterns translated into testable retention ideas and an illustrative "
    "revenue-impact simulator. Findings show association in historical data, not causation."
)

# Load data and model metrics dynamically (no hardcoded numbers)
df = load_data()
if "is_churn" not in df.columns:
    df = df.assign(is_churn=(df["Churn"] == "Yes").astype(int))

try:
    _, _, _, metrics = load_model_artifacts()
except FileNotFoundError:
    metrics = None

# Helper to compute exact churn rate for a boolean mask
def group_rate(mask: pd.Series) -> tuple[int, int, float]:
    subset = df.loc[mask]
    count = len(subset)
    churned = int(subset["is_churn"].sum())
    rate = (churned / count * 100) if count else 0.0
    return count, churned, rate


mtm_n, mtm_ch, mtm_rate = group_rate(df["Contract"] == "Month-to-month")
two_n, two_ch, two_rate = group_rate(df["Contract"] == "Two year")
ec_n, ec_ch, ec_rate = group_rate(df["PaymentMethod"] == "Electronic check")
auto_n, auto_ch, auto_rate = group_rate(
    df["PaymentMethod"].isin(["Bank transfer (automatic)", "Credit card (automatic)"])
)
cc_n, cc_ch, cc_rate = group_rate(df["PaymentMethod"] == "Credit card (automatic)")
bt_n, bt_ch, bt_rate = group_rate(df["PaymentMethod"] == "Bank transfer (automatic)")
new_n, new_ch, new_rate = group_rate(df["tenure"] <= 12)
fiber_n, fiber_ch, fiber_rate = group_rate(df["InternetService"] == "Fiber optic")
high_n, high_ch, high_rate = group_rate(df["risk_segment"] == "High Risk")

total_churned = int(df["is_churn"].sum())
high_churn_share = (high_ch / total_churned * 100) if total_churned else 0.0
high_cust_share = (high_n / len(df) * 100) if len(df) else 0.0
mtm_vs_two = (mtm_rate / two_rate) if two_rate else 0.0

# Section 1: Key empirical findings
st.subheader("Key findings at a glance", icon=":material/query_stats:", anchor=False)

f1, f2, f3, f4 = st.columns(4)
f1.metric(
    "Month-to-month",
    f"{mtm_rate:.2f}%",
    delta=f"{mtm_vs_two:.1f}x vs 2-year",
    delta_color="off",
    border=True,
    height="stretch",
    help=f"{mtm_ch:,} of {mtm_n:,} month-to-month customers churned vs {two_ch:,} of {two_n:,} on two-year contracts ({two_rate:.2f}%).",
)
f2.metric(
    "Electronic check",
    f"{ec_rate:.2f}%",
    delta=f"vs {auto_rate:.1f}% auto-pay",
    delta_color="off",
    border=True,
    height="stretch",
    help=(
        f"{ec_ch:,} of {ec_n:,} electronic check users churned vs "
        f"{auto_ch:,} of {auto_n:,} combined automatic payments "
        f"(Bank transfer: {bt_rate:.2f}%, Credit card: {cc_rate:.2f}%)."
    ),
)
f3.metric(
    "0–12 mo tenure",
    f"{new_rate:.2f}%",
    delta=f"{new_ch:,} churned",
    delta_color="off",
    border=True,
    height="stretch",
    help=f"{new_ch:,} of {new_n:,} customers in their first 12 months left.",
)
f4.metric(
    "High Risk share",
    f"{high_churn_share:.1f}%",
    delta=f"{high_cust_share:.1f}% of base",
    delta_color="off",
    border=True,
    height="stretch",
    help=f"Fiber optic users also show elevated churn ({fiber_rate:.2f}%, {fiber_ch:,} of {fiber_n:,}).",
)

st.space("small")

# Section 2: Interactive "What-If" Retention Simulator
st.subheader("What-if retention impact simulator", icon=":material/calculate:", anchor=False)
st.caption(
    "Illustrative estimate assuming the selected group's historical churn rate continues. "
    "Use this to size a retention pilot, not as a guaranteed forecast."
)

with st.card(
    "Estimate monthly & annual revenue saved",
    icon=":material/savings:",
    caption="Adjust target segment and relative churn reduction",
):
    s_left, s_right = st.columns([1, 1], gap="medium")

    with s_left:
        target_group = st.selectbox(
            "Target active customer group",
            [
                "Active High Risk accounts",
                "Active Month-to-month accounts",
                "Active Electronic check accounts",
            ],
            index=0,
        )

    with s_right:
        reduction_pct = st.slider(
            "Relative churn reduction (%)",
            min_value=5,
            max_value=40,
            value=15,
            step=5,
            help="Example: 20% relative reduction turns a 50% churn rate into 40%.",
        )

    # Map selection to active customer pool and its historical churn rate
    if target_group == "Active High Risk accounts":
        active_pool = df.loc[(df["risk_segment"] == "High Risk") & (df["Churn"] == "No")]
        _, _, base_churn_rate_pct = group_rate(df["risk_segment"] == "High Risk")
    elif target_group == "Active Month-to-month accounts":
        active_pool = df.loc[(df["Contract"] == "Month-to-month") & (df["Churn"] == "No")]
        _, _, base_churn_rate_pct = group_rate(df["Contract"] == "Month-to-month")
    else:
        active_pool = df.loc[(df["PaymentMethod"] == "Electronic check") & (df["Churn"] == "No")]
        _, _, base_churn_rate_pct = group_rate(df["PaymentMethod"] == "Electronic check")

    pool_count = len(active_pool)
    avg_mrr = float(active_pool["MonthlyCharges"].mean()) if pool_count else 0.0
    base_rate = base_churn_rate_pct / 100.0

    expected_churners = pool_count * base_rate
    prevented_churners = expected_churners * (reduction_pct / 100.0)
    current_risk_mrr = expected_churners * avg_mrr
    saved_mrr = prevented_churners * avg_mrr
    remaining_risk_mrr = current_risk_mrr - saved_mrr
    saved_arr = saved_mrr * 12

    m1, m2, m3 = st.columns(3, gap="medium")
    m1.metric(
        "Accounts saved (est.)",
        f"{prevented_churners:,.0f}",
        border=True,
        height="stretch",
        help=f"From {pool_count:,} active accounts at {base_churn_rate_pct:.2f}% historical churn rate.",
    )
    m2.metric(
        "Monthly revenue saved",
        f"${saved_mrr:,.0f}",
        border=True,
        height="stretch",
        help="Prevented churners multiplied by average monthly charge in this active segment.",
    )
    m3.metric(
        "Annualized impact",
        f"${saved_arr:,.0f}",
        border=True,
        height="stretch",
        help="Monthly revenue saved multiplied by 12 months (gross, before offer costs).",
    )

    scenario_df = pd.DataFrame(
        {
            "Category": [
                "Baseline risk (monthly)",
                "Remaining risk (after pilot)",
                "Estimated saved (monthly)",
            ],
            "Amount": [
                round(current_risk_mrr, 0),
                round(remaining_risk_mrr, 0),
                round(saved_mrr, 0),
            ],
        }
    )

    st.echarts_chart(
        {
            "color": [
                config.COLORS["churn"],
                config.RISK_COLORS["Medium Risk"],
                config.COLORS["retained"],
            ],
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "grid": {"left": 70, "right": 32, "top": 28, "bottom": 36},
            "dataset": {"source": scenario_df},
            "xAxis": {"type": "category", "axisLabel": {"interval": 0}},
            "yAxis": {"type": "value", "axisLabel": {"formatter": "${value}"}},
            "series": [
                {
                    "name": "USD per month",
                    "type": "bar",
                    "colorBy": "data",
                    "barMaxWidth": 72,
                    "label": {"show": True, "position": "top", "formatter": "${@Amount}"},
                    "encode": {"x": "Category", "y": "Amount"},
                }
            ],
        },
        height=240,
        alt=(
            f"Illustrative scenario for {target_group} with {reduction_pct}% relative churn reduction: "
            f"${current_risk_mrr:,.0f} baseline monthly risk drops by ${saved_mrr:,.0f} to ${remaining_risk_mrr:,.0f}."
        ),
    )

st.space("small")

# Section 3: Recommended pilots & honest limitations
left_col, right_col = st.columns([3, 2], gap="medium")

with left_col.card(
    "Suggested retention pilots",
    icon=":material/rocket_launch:",
    caption="Test each idea with a small pilot group before full rollout",
):
    st.markdown(
        """
1. **Contract upgrade incentive (Month-to-month)**
   Offer a targeted discount or value bundle to move active High Risk month-to-month customers onto 1-year plans, tracking retention over 90 days.
2. **Auto-pay migration nudge (Electronic check)**
   Encourage automatic bank transfer or credit card billing with a small billing credit or smoother payment setup during onboarding.
3. **First-year onboarding check-ins (0–12 months)**
   Schedule proactive check-ins at day 30, 90, and 180 for new fiber optic and high-billing customers to resolve issues early.
4. **Support & security bundling**
   Test bundling online security or tech support on higher-monthly-charge accounts to strengthen perceived value.
"""
    )

with right_col.card(
    "Project limitations",
    icon=":material/warning:",
    caption="Context to keep in mind when interpreting results",
):
    model_note = (
        f"Baseline Logistic Regression ({metrics['accuracy']:.2%} accuracy, "
        f"{metrics['recall']:.2%} recall) misses {metrics['confusion_matrix'][1][0]:,} "
        "churners on the test set; no hyperparameter tuning or threshold optimization yet."
        if metrics
        else "Baseline Logistic Regression model; no tuning or threshold optimization yet."
    )
    st.markdown(
        f"""
- **Public sample dataset:** IBM Telco Customer Churn data, not a real company's internal production logs.
- **Association, not causation:** Higher churn in a segment does not prove that changing that attribute will prevent churn.
- **Rule-based score:** The 0–4 risk score was defined from patterns in the same dataset, so it is descriptive rather than predictive.
- **Model scope:** {model_note}
- **Simulator assumptions:** Revenue estimates exclude discount/campaign costs and assume historical rates persist.
"""
    )
