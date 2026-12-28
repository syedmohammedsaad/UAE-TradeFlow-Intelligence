# UAE TradeFlow Intelligence
### UAE foreign-trade observatory | Official statistics, analyst-ready exploration

A Streamlit analyst workbench for exploring the UAE's published monthly foreign-trade statistics using FCSC / UAE.Stat data.

> **Current data-access status:** The deployed app was tested and displayed HTTP 403 Forbidden from the FCSC SDMX API. The application now surfaces this source error and offers an upload path for an official UAE.Stat CSV/XLSX export. No synthetic trade observations are displayed.

## Live deployment
[Open UAE TradeFlow Intelligence](https://uae-tradeflow-intelligence-dejch3hwybssdhewfg5g7b.streamlit.app/)

## What it supports
- Annual trade-value trends for 2017–2025 and a separate 2026 YTD view.
- Monthly trade trends for January–September 2026.
- Trade-flow composition across imports, non-oil exports and re-exports.
- Downloadable annual and monthly source-derived extracts.
- Explicit coverage labels, source attribution and interpretation limits.

## Official source
- Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
- Dataset: **Foreign Trade - Monthly**, dataflow `DF_TRADE_TOT_MTH`, version `5.1.0`.
- [Official UAE.Stat explorer](https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en).

## Data workflow
1. The app attempts to retrieve the official FCSC SDMX-CSV endpoint.
2. If the endpoint rejects the hosted request (observed HTTP 403), the app shows the diagnostic and does not pretend that live data was loaded.
3. Download the Foreign Trade - Monthly dataset from the official UAE.Stat explorer and upload its CSV/XLSX export.
4. The parser requires an observation value and time-period field. Source dimensions are retained for filtering.
5. Export the filtered source records as CSV.

Uploaded files must be genuine official extracts. Check the export date, unit, dimensions and coverage before using the analysis.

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

> This is an illustrative interface preview, not a screenshot of the deployed application. The screenshot supplied during testing shows the live API 403 diagnostic and CSV/XLSX upload fallback, not a populated dashboard.

## Limitations
This is aggregate monthly trade statistics, not shipment tracking, container status, customs declarations, vessel AIS or ETA prediction. Month-on-month movement is descriptive, not causal. No missing observations are fabricated or imputed.

## Stack
Python · Streamlit · Pandas · Plotly · Requests · SDMX
