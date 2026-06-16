# Crude Oil Forecast

Streamlit application for technical analysis and crude oil price forecasting (symbol `CL=F`) across multiple time intervals.

## Features

- Historical data dashboard with technical indicators.
- Forecast vs actual comparison page.
- News section.
- Detailed technical analysis page.

## Project Structure

- `app.py` - Streamlit entry point.
- `pages/` - Streamlit pages (forecast, news, technical analysis).
- `utils.py` - utility functions for data processing, indicators, and modeling.
- `daily_forecast.py` - daily forecasting logic.
- `data/` - CSV files with historical data and forecasts.
- `models/` + `model_*.pkl` files - trained models.
- `images/` - logos and UI assets.

## Run Locally

1. Create a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the application:

```bash
streamlit run app.py
```

## GitHub Notes

The `.gitignore` file excludes local/cache artifacts (`__pycache__`, `.DS_Store`, etc.) to keep the repository clean.
