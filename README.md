# UAE TradeFlow Intelligence
### UAE foreign-trade observatory | Official statistics, analyst-ready exploration

A business-facing analytics dashboard for exploring the UAE's published monthly foreign-trade statistics using FCSC / UAE.Stat data.

> **Data integrity:** The app uses the live official SDMX API when accessible. If the deployment environment is denied API access, upload an export downloaded directly from the official UAE.Stat explorer. No synthetic trade records or imputed observations are generated.

## What it supports
- Monthly trade-value trends using source observations.
- Filtering by dimensions supplied in the source extract.
- Latest-period review and descriptive month-on-month movement.
- CSV export of filtered source-derived records.
- Explicit source attribution and limitations.

## Official source
- Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
- Dataset: **Foreign Trade - Monthly**, dataflow `DF_TRADE_TOT_MTH`, version `5.1.0`.
- [Official UAE.Stat explorer](https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en).

## Live deployment
[Open UAE TradeFlow Intelligence](https://uae-tradeflow-intelligence-dejch3hwybssdhewfg5g7b.streamlit.app/)

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment configuration
- Entrypoint: `app.py` · Branch: `main` · Dependencies: `requirements.txt`.
- [Streamlit Community Cloud](https://share.streamlit.io/).

## Dashboard preview
![TradeFlow dashboard interface preview](assets/dashboard-preview.svg)

> Illustrative interface preview only; not a screenshot of a running app.

## Limitations
This is aggregate monthly trade statistics, not shipment tracking, container status, customs declarations, vessel AIS or ETA prediction. Month-on-month movement is descriptive, not causal.

## Stack
Python · Streamlit · Pandas · Plotly · Requests · SDMX
