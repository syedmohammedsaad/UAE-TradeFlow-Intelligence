# UAE TradeFlow Intelligence
### UAE foreign-trade observatory | Official statistics, analyst-ready exploration

A Streamlit analyst workbench for exploring the UAE's published monthly foreign-trade statistics using FCSC / UAE.Stat data.

> **Bundled data:** The dashboard opens with source-derived official FCSC/UAE.Stat extracts: annual totals for 2017–2025 and monthly observations for January–September 2026. The 2026 series is marked year-to-date, not full-year. No synthetic observations are added.

## Live deployment
[Open UAE TradeFlow Intelligence](https://uae-tradeflow-intelligence-dejch3hwybssdhewfg5g7b.streamlit.app/)

## What it supports
- Annual trade-value trends for 2017–2025 and a separate 2026 YTD view.
- Monthly trade trends for January–September 2026.
- Tap-to-select trade indicators (no searchable dropdown or keyboard input).
- Trade-flow composition across imports, non-oil exports and re-exports.
- Downloadable annual and monthly source-derived extracts.
- Explicit coverage labels, source attribution and interpretation limits.

## Official source
- Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
- Dataset: **Foreign Trade - Monthly**, dataflow `DF_TRADE_TOT_MTH`, version `5.1.0`.
- [Official UAE.Stat explorer](https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en).

## Data coverage
- Annual series: 2017–2025 full-year totals.
- Monthly series: January–September 2026 (year-to-date).
- All displayed amounts are AED.
- The 2026 series is not a complete calendar year.


## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deployment configuration
- Entrypoint: `app.py` · Branch: `main` · Dependencies: `requirements.txt`.
- [Streamlit Community Cloud](https://share.streamlit.io/).

## Data visualisation preview

![UAE-TradeFlow-Intelligence source-data visualisation](assets/dashboard-preview.svg)

> Static chart preview generated from the bundled repository CSV data. Open the live Streamlit dashboard above for the interactive version.

## Limitations
This is aggregate monthly trade statistics, not shipment tracking, container status, customs declarations, vessel AIS or ETA prediction. Month-on-month movement is descriptive, not causal. No missing observations are fabricated or imputed.

## Stack
Python · Streamlit · Pandas · Plotly · Requests · SDMX
