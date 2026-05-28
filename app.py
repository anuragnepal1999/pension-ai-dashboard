import streamlit as st
import pandas as pd
import plotly.express as px
import anthropic
import numpy as np

data = {
    "Plan": ["Plan A", "Plan B", "Plan C", "Plan D"],
    "Assets ($M)": [120, 85, 200, 60],
    "Liabilities ($M)": [150, 80, 210, 90],
    "Funded_Ratio": [0.80, 1.06, 0.95, 0.67],
    "Members": [500, 300, 800, 200],
    "Country": ["USA", "UK", "Canada", "Germany"]
}
df = pd.DataFrame(data)
df["Surplus_Deficit ($M)"] = df["Assets ($M)"] - df["Liabilities ($M)"]

def risk_score(ratio):
    if ratio < 0.75:
        return "High Risk"
    elif ratio < 0.90:
        return "Medium Risk"
    else:
        return "Low Risk"

df["Risk Level"] = df["Funded_Ratio"].apply(risk_score)

st.set_page_config(page_title="Pension AI Dashboard", layout="wide")
st.title("Global Pension Fund Dashboard")
st.caption("Actuarial Analytics + AI Assistant - Aon Apprenticeship Project")

col1, col2, col3 = st.columns(3)
col1.metric("Total Assets", f"${df['Assets ($M)'].sum()}M")
col2.metric("Total Liabilities", f"${df['Liabilities ($M)'].sum()}M")
avg_funded = df["Funded_Ratio"].mean()
col3.metric("Avg Funded Ratio", f"{avg_funded:.0%}")

st.subheader("Funded Status by Plan")
fig = px.bar(df, x="Plan", y="Funded_Ratio",
             color="Funded_Ratio",
             color_continuous_scale=["red","yellow","green"],
             title="Funded Ratio (1.0 = fully funded)")
fig.add_hline(y=1.0, line_dash="dash", line_color="blue",
              annotation_text="100% Funded")
st.plotly_chart(fig, use_container_width=True)

col_a, col_b = st.columns(2)
with col_a:
    fig2 = px.bar(df, x="Plan",
                  y=["Assets ($M)", "Liabilities ($M)"],
                  barmode="group", title="Assets vs Liabilities")
    st.plotly_chart(fig2, use_container_width=True)
with col_b:
    fig3 = px.pie(df, names="Country", values="Members",
                  title="Members by Country")
    st.plotly_chart(fig3, use_container_width=True)

st.subheader("Plan Details")
st.dataframe(df.style.background_gradient(
    subset=["Funded_Ratio"], cmap="RdYlGn"), use_container_width=True)

st.subheader("Funded Status Forecast - 5 Year Projection")
forecast_data = []
for _, row in df.iterrows():
    for year in range(2025, 2031):
        trend = 0.02 if row["Funded_Ratio"] < 1.0 else -0.01
        noise = np.random.uniform(-0.01, 0.01)
        projected = row["Funded_Ratio"] + (year - 2025) * (trend + noise)
        forecast_data.append({
            "Plan": row["Plan"],
            "Year": year,
            "Projected Funded Ratio": round(projected, 3)
        })

forecast_df = pd.DataFrame(forecast_data)
fig4 = px.line(forecast_df, x="Year", y="Projected Funded Ratio",
               color="Plan", markers=True,
               title="5-Year Funded Ratio Forecast by Plan")
fig4.add_hline(y=1.0, line_dash="dash", line_color="blue",
               annotation_text="100% Funded Target")
st.plotly_chart(fig4, use_container_width=True)

st.subheader("Contribution Rate Calculator")
st.caption("How much does each plan need to contribute to reach 100% funded?")

years_to_recover = st.slider("Years to reach full funding", 1, 20, 10)

contrib_data = []
for _, row in df.iterrows():
    if row["Funded_Ratio"] < 1.0:
        deficit = row["Liabilities ($M)"] - row["Assets ($M)"]
        annual_contrib = deficit / years_to_recover
        per_member = (annual_contrib * 1000000) / row["Members"]
        contrib_data.append({
            "Plan": row["Plan"],
            "Country": row["Country"],
            "Deficit ($M)": round(deficit, 1),
            "Annual Contribution Needed ($M)": round(annual_contrib, 2),
            "Per Member Per Year ($)": round(per_member, 0),
            "Risk Level": row["Risk Level"]
        })

if contrib_data:
    contrib_df = pd.DataFrame(contrib_data)
    st.dataframe(contrib_df, use_container_width=True)
    fig5 = px.bar(contrib_df, x="Plan",
                  y="Annual Contribution Needed ($M)",
                  color="Deficit ($M)",
                  color_continuous_scale=["yellow","red"],
                  title=f"Annual Contributions Needed to Fully Fund in {years_to_recover} Years")
    st.plotly_chart(fig5, use_container_width=True)
else:
    st.success("All plans are fully funded! No additional contributions needed.")

st.subheader("What-If Scenario Analysis")
st.caption("How do investment returns affect funded status?")

col_s1, col_s2 = st.columns(2)
with col_s1:
    return_rate = st.slider("Annual Investment Return (%)", -10, 20, 5)
with col_s2:
    years_ahead = st.slider("Years to Project", 1, 10, 5)

scenario_data = []
for _, row in df.iterrows():
    assets = row["Assets ($M)"]
    liabilities = row["Liabilities ($M)"]
    for year in range(0, years_ahead + 1):
        projected_assets = assets * ((1 + return_rate/100) ** year)
        projected_ratio = projected_assets / liabilities
        scenario_data.append({
            "Plan": row["Plan"],
            "Year": 2025 + year,
            "Projected Assets ($M)": round(projected_assets, 1),
            "Funded Ratio": round(projected_ratio, 3)
        })

scenario_df = pd.DataFrame(scenario_data)
fig6 = px.line(scenario_df, x="Year", y="Funded Ratio",
               color="Plan", markers=True,
               title=f"Funded Ratio if Assets Grow at {return_rate}% Per Year")
fig6.add_hline(y=1.0, line_dash="dash", line_color="green",
               annotation_text="100% Funded Target")
st.plotly_chart(fig6, use_container_width=True)

st.subheader("AI Actuarial Assistant")
st.caption("Ask anything about this pension data")

api_key = st.text_input("Anthropic API Key", type="password",
                        placeholder="sk-ant-...")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

question = st.chat_input("e.g. Which plans are underfunded? What is the deficit?")

if question and api_key:
    st.session_state.messages.append({"role": "user", "content": question})
    st.chat_message("user").write(question)

    client = anthropic.Anthropic(api_key=api_key)
    system = f"""You are an actuarial AI assistant for Aon.
You have access to this pension fund data:
{df.to_string()}

Answer questions clearly and concisely. Flag underfunded plans (ratio < 1.0).
Use actuarial terminology where appropriate."""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        system=system,
        messages=[{"role": m["role"], "content": m["content"]}
                  for m in st.session_state.messages]
    )
    answer = response.content[0].text
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.chat_message("assistant").write(answer)
