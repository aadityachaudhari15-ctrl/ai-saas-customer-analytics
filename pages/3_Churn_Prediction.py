import pandas as pd
import streamlit as st

import config
from utils import load_model_artifacts, predict_churn

# Page configuration
st.set_page_config(
    page_title=f"{config.APP_TITLE} — Churn prediction",
    page_icon=":material/psychology:",
    layout="wide",
)

st.title("Churn prediction", icon=":material/psychology:", anchor=False)
st.caption(
    "Estimate churn probability for an individual customer using the trained "
    "Logistic Regression model (baseline analytics model, not a production decision engine)."
)

# Load trained model metadata and real metrics from models/metrics.json
try:
    _, _, _, metrics = load_model_artifacts()
except FileNotFoundError as exc:
    st.error(str(exc), title="Model artifacts missing")
    st.stop()

# Section 1: Interactive prediction form
with st.card(
    "Customer profile simulator",
    icon=":material/person_search:",
    caption="Enter customer attributes and click Predict churn risk",
):
    with st.form("churn_prediction_form"):
        c1, c2, c3 = st.columns(3, gap="medium")

        with c1:
            st.markdown("**Account & billing**")
            contract = st.selectbox(
                "Contract type",
                ["Month-to-month", "One year", "Two year"],
                index=0,
            )
            tenure = st.slider("Tenure (months)", min_value=1, max_value=72, value=6)
            monthly_charges = st.number_input(
                "Monthly charges ($)",
                min_value=15.0,
                max_value=130.0,
                value=75.0,
                step=0.5,
            )
            payment_method = st.selectbox(
                "Payment method",
                [
                    "Electronic check",
                    "Mailed check",
                    "Bank transfer (automatic)",
                    "Credit card (automatic)",
                ],
                index=0,
            )
            paperless_billing = st.segmented_control(
                "Paperless billing",
                ["Yes", "No"],
                default="Yes",
                required=True,
            )

        with c2:
            st.markdown("**Customer demographics**")
            gender = st.segmented_control(
                "Gender",
                ["Female", "Male"],
                default="Female",
                required=True,
            )
            senior_citizen = st.segmented_control(
                "Senior citizen",
                ["No", "Yes"],
                default="No",
                required=True,
            )
            partner = st.segmented_control(
                "Partner",
                ["No", "Yes"],
                default="No",
                required=True,
            )
            dependents = st.segmented_control(
                "Dependents",
                ["No", "Yes"],
                default="No",
                required=True,
            )
            phone_service = st.segmented_control(
                "Phone service",
                ["Yes", "No"],
                default="Yes",
                required=True,
            )
            multiple_lines = st.selectbox(
                "Multiple lines",
                ["No", "Yes"],
                index=0,
                help="Automatically set to 'No phone service' if phone service is No.",
            )

        with c3:
            st.markdown("**Internet & add-on services**")
            internet_service = st.selectbox(
                "Internet service",
                ["Fiber optic", "DSL", "No"],
                index=0,
                help="If set to 'No', add-on services below are treated as 'No internet service'.",
            )
            online_security = st.selectbox("Online security", ["No", "Yes"], index=0)
            online_backup = st.selectbox("Online backup", ["No", "Yes"], index=0)
            device_protection = st.selectbox("Device protection", ["No", "Yes"], index=0)
            tech_support = st.selectbox("Tech support", ["No", "Yes"], index=0)
            streaming_tv = st.selectbox("Streaming TV", ["No", "Yes"], index=0)
            streaming_movies = st.selectbox("Streaming movies", ["No", "Yes"], index=0)

        submitted = st.form_submit_button(
            "Predict churn risk",
            type="primary",
            icon=":material/bolt:",
            width="stretch",
        )

if submitted:
    # Normalize dependent service values to match training dataset categories
    norm_multiple_lines = "No phone service" if phone_service == "No" else multiple_lines
    if internet_service == "No":
        norm_security = "No internet service"
        norm_backup = "No internet service"
        norm_protection = "No internet service"
        norm_tech = "No internet service"
        norm_tv = "No internet service"
        norm_movies = "No internet service"
    else:
        norm_security = online_security
        norm_backup = online_backup
        norm_protection = device_protection
        norm_tech = tech_support
        norm_tv = streaming_tv
        norm_movies = streaming_movies

    # Estimate TotalCharges consistently with tenure * MonthlyCharges
    estimated_total = round(float(tenure) * float(monthly_charges), 2)

    user_input = {
        "gender": gender,
        "SeniorCitizen": 1 if senior_citizen == "Yes" else 0,
        "Partner": partner,
        "Dependents": dependents,
        "tenure": int(tenure),
        "PhoneService": phone_service,
        "MultipleLines": norm_multiple_lines,
        "InternetService": internet_service,
        "OnlineSecurity": norm_security,
        "OnlineBackup": norm_backup,
        "DeviceProtection": norm_protection,
        "TechSupport": norm_tech,
        "StreamingTV": norm_tv,
        "StreamingMovies": norm_movies,
        "Contract": contract,
        "PaperlessBilling": paperless_billing,
        "PaymentMethod": payment_method,
        "MonthlyCharges": float(monthly_charges),
        "TotalCharges": estimated_total,
    }

    try:
        label, prob = predict_churn(user_input)
    except Exception as exc:
        st.error(f"Prediction failed: {exc}", title="Prediction error")
        st.stop()

    prob_pct = round(prob * 100, 1)

    # Rule-based score (0-4) for direct comparison with the Segmentation page
    rule_score = (
        int(contract == "Month-to-month")
        + int(payment_method == "Electronic check")
        + int(tenure <= 12)
        + int(internet_service == "Fiber optic")
    )
    if rule_score <= 1:
        rule_segment = "Low Risk"
    elif rule_score == 2:
        rule_segment = "Medium Risk"
    else:
        rule_segment = "High Risk"

    # Risk tier from probability
    if prob >= 0.60:
        tier_text = "High churn probability"
        tier_color = config.COLORS["churn"]
        advice = (
            "Consider proactive outreach: offer an annual contract incentive "
            "or automatic payment discount, and review add-on support needs."
        )
    elif prob >= 0.30:
        tier_text = "Moderate churn probability"
        tier_color = config.RISK_COLORS["Medium Risk"]
        advice = (
            "Monitor engagement closely. Onboarding check-ins or bundling "
            "security/support add-ons may help improve retention."
        )
    else:
        tier_text = "Low churn probability"
        tier_color = config.COLORS["retained"]
        advice = (
            "Low immediate churn signal under this model. Continue standard "
            "relationship and service quality touchpoints."
        )

    st.space("small")
    r1, r2 = st.columns([1, 1], gap="medium")

    with r1.card(
        "Predicted churn probability",
        icon=":material/speed:",
        caption=f"Estimated TotalCharges used: ${estimated_total:,.2f}",
    ):
        st.echarts_chart(
            {
                "series": [
                    {
                        "type": "gauge",
                        "startAngle": 200,
                        "endAngle": -20,
                        "radius": "92%",
                        "center": ["50%", "58%"],
                        "min": 0,
                        "max": 100,
                        "progress": {"show": True, "width": 18, "itemStyle": {"color": tier_color}},
                        "axisLine": {"lineStyle": {"width": 18}},
                        "axisTick": {"show": False},
                        "splitLine": {"show": False},
                        "axisLabel": {"show": False},
                        "pointer": {"show": False},
                        "title": {"show": False},
                        "detail": {
                            "valueAnimation": True,
                            "offsetCenter": [0, "0%"],
                            "fontSize": 36,
                            "fontWeight": 700,
                            "formatter": "{value}%",
                            "color": tier_color,
                        },
                        "data": [{"value": prob_pct}],
                    }
                ]
            },
            height=230,
            alt=f"Predicted churn probability is {prob_pct} percent ({tier_text}).",
        )

    with r2.card(
        "Prediction summary",
        icon=":material/fact_check:",
        caption="Default model decision threshold is 50%",
    ):
        st.metric(
            "Model prediction",
            "Likely to churn" if label == "Yes" else "Likely to stay",
            delta=f"{prob_pct:.1f}% churn probability",
            delta_color="off",
        )
        st.markdown(f"**Risk tier:** {tier_text}")
        st.markdown(f"**Rule-based risk score:** {rule_score} / 4 ({rule_segment})")
        st.info(advice, icon=":material/tips_and_updates:")

st.space("medium")
st.divider()

# Section 2: Model performance (read directly from models/metrics.json)
st.subheader("Model performance", icon=":material/verified:", anchor=False)
st.caption(
    f"Evaluated on {metrics['test_rows']:,} held-out test customers "
    f"(trained on {metrics['train_rows']:,} rows, stratified 80/20 split)."
)

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Accuracy", f"{metrics['accuracy']:.2%}", border=True, height="stretch")
m2.metric("Baseline accuracy", f"{metrics['baseline_accuracy']:.2%}", border=True, height="stretch")
m3.metric("Precision", f"{metrics['precision']:.2%}", border=True, height="stretch")
m4.metric("Recall", f"{metrics['recall']:.2%}", border=True, height="stretch")
m5.metric("F1 score", f"{metrics['f1']:.2%}", border=True, height="stretch")

st.space("small")

cm = metrics["confusion_matrix"]
tn, fp = int(cm[0][0]), int(cm[0][1])
fn, tp = int(cm[1][0]), int(cm[1][1])
total_actual_churn = fn + tp
total_pred_churn = fp + tp

c_left, c_right = st.columns([1, 1], gap="medium")

with c_left.card(
    "Confusion matrix",
    icon=":material/grid_view:",
    caption="Rows = actual outcome, columns = predicted outcome",
):
    heatmap_data = [
        [0, 1, tn],
        [1, 1, fp],
        [0, 0, fn],
        [1, 0, tp],
    ]
    max_val = max(tn, fp, fn, tp)
    st.echarts_chart(
        {
            "tooltip": {"position": "top", "formatter": "Count: {c}"},
            "grid": {"left": 86, "right": 24, "top": 20, "bottom": 52},
            "xAxis": {
                "type": "category",
                "name": "Predicted",
                "nameLocation": "middle",
                "nameGap": 30,
                "data": ["Stayed", "Churned"],
                "splitArea": {"show": True},
            },
            "yAxis": {
                "type": "category",
                "name": "Actual",
                "nameLocation": "middle",
                "nameGap": 62,
                "data": ["Churned", "Stayed"],
                "splitArea": {"show": True},
            },
            "visualMap": {
                "min": 0,
                "max": max_val,
                "show": False,
                "inRange": {"color": ["#162E5E", "#2563EB", "#60A5FA"]},
            },
            "series": [
                {
                    "name": "Customers",
                    "type": "heatmap",
                    "data": heatmap_data,
                    "label": {"show": True, "fontSize": 16, "fontWeight": 700, "color": "#FFFFFF"},
                }
            ],
        },
        height=260,
        alt=(
            f"Confusion matrix on {metrics['test_rows']:,} test customers: "
            f"{tn} stayed predicted stayed, {fp} stayed predicted churned, "
            f"{fn} churned missed, and {tp} churned correctly identified."
        ),
    )

with c_right.card(
    "How to read these metrics",
    icon=":material/info:",
    caption="Honest summary of the baseline Logistic Regression model",
):
    summary_rows = pd.DataFrame(
        {
            "Outcome": [
                "True negative (stayed, predicted stay)",
                "False positive (stayed, predicted churn)",
                "False negative (churned, missed)",
                "True positive (churned, caught)",
            ],
            "Customers": [tn, fp, fn, tp],
        }
    )
    st.dataframe(
        summary_rows,
        hide_index=True,
        width="stretch",
        alt="Breakdown of the four confusion matrix outcomes.",
    )
    st.caption(
        f"The model caught **{tp:,} of {total_actual_churn:,}** churners "
        f"({metrics['recall']:.2%} recall) and missed **{fn:,}**. Out of "
        f"**{total_pred_churn:,}** 'will churn' flags, **{tp:,}** actually churned "
        f"({metrics['precision']:.2%} precision). It beats the "
        f"{metrics['baseline_accuracy']:.2%} majority-class baseline, but does not "
        "yet include hyperparameter tuning or threshold optimization."
    )
