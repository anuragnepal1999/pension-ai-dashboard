# Global Pension Fund Dashboard

AI-powered actuarial analytics dashboard built for Aon apprenticeship interview.

## What it does
- Tracks funded status of global pension plans across USA, UK, Canada, Germany
- Visualizes assets vs liabilities with color-coded charts
- Automatically scores each plan as High, Medium, or Low Risk
- 5-Year funded status forecast for each plan
- Contribution Rate Calculator - shows how much each plan needs annually to reach 100% funded
- What-If Scenario Analysis - drag sliders to see how investment returns affect funded status
- AI Assistant powered by Claude that answers questions about the data in plain English

## Tech Stack
- Python
- Streamlit
- Plotly
- Pandas
- NumPy
- Anthropic Claude API

## How to run
pip install anthropic pandas streamlit plotly numpy
streamlit run app.py

## Features Demo
- Drag the recovery period slider to see contribution needs change in real time
- Drag the investment return slider to model different market scenarios
- Ask the AI assistant questions like:
  - Which plans are underfunded?
  - What is the total deficit?
  - Which plan needs the most urgent attention?
  - How much does Plan D need to contribute annually?
