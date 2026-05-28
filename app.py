import streamlit as st
import pandas as pd
import plotly.express as px
import anthropic

# ── Sample pension data ──────────────────────────────────────────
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

# ── Page config ───────────────────────────────────────────────────
st.set_page_config(page_title="Pension AI Dashboard", layout="wide")
st.title("🏦 Global Pension Fund Dashboard")
st.caption("Actuarial Analytics + AI Assistant — Aon Apprenticeship Project")

# ── KPI cards ────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
col1.metric("Total Assets", f"${df['Assets ($M)'].sum()}M")
col2.metric("Total Liabilities", f"${df['Liabilities ($M)'].sum()}M")
avg_funded = df["Funded_Ratio"].mean()
col3.metric("Avg Funded Ratio", f"{avg_funded:.0%}")

# ── Charts ───────────────────────────────────────────────────────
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

# ── Data table ───────────────────────────────────────────────────
st.subheader("Plan Details")
st.dataframe(df.style.background_gradient(
    subset=["Funded_Ratio"], cmap="RdYlGn"), use_container_width=True)

# ── AI Assistant ─────────────────────────────────────────────────
st.subheader("🤖 AI Actuarial Assistant")
st.caption("Ask anything about this pension data")

api_key = st.text_input("Anthropic API Key", type="password",
                        placeholder="sk-ant-...")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

question = st.chat_input("e.g. Which plans are underfunded? What's the deficit?")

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