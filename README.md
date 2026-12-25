# 🇵🇹 Portuguese State Budget & Fiscal Execution Tracker

An interactive macroeconomic dashboard built with Python and Streamlit to monitor public revenue, government expenditure, and budget deviations in Portugal, enhanced with automated fiscal commentary via the Grok API.

## 🎯 Economic Purpose
Tracking monthly public finance bulletins (DGO) is essential to assess fiscal policy stance and sovereign risk. This tool structures budget execution data against official targets and uses LLM reasoning to synthesize macroeconomic trends (e.g., tax elasticity, expenditure pressure).

## 🛠️ Tech Stack
* **Python 3.10+**
* **Streamlit:** Interactive web dashboard
* **Pandas & Plotly:** Time-series manipulation and dynamic charting
* **xAI / Grok API:** Automated fiscal policy briefings

## 🚀 How to Run
1. Clone the repository:
   ```bash
   git clone https://github.com
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your xAI API key and launch the app:
   ```bash
   export XAI_API_KEY="your_api_key_here"
   streamlit run app.py
   ```
