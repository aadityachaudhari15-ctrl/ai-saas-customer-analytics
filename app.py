import pandas as pd
import streamlit as st

from config import APP_TITLE, DATA_PATH

st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)

# Load the segmented customer data
df = pd.read_csv(DATA_PATH)

total_customers = len(df)
churned_customers = int((df["Churn"] == "Yes").sum())
churn_rate = churned_customers / total_customers

col1, col2, col3 = st.columns(3)
col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Churned Customers", f"{churned_customers:,}")
col3.metric("Churn Rate", f"{churn_rate:.2%}")