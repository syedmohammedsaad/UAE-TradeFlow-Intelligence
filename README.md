# UAE TradeFlow Intelligence
### UAE non-oil trade observatory | Real official statistics, decision-ready analytics

A business-facing trade intelligence product for analysts, strategy teams, importers and exporters. It turns official UAE monthly foreign-trade statistics into an explorable view of imports, non-oil exports, re-exports and total trade.

> **Data integrity:** The app retrieves actual observations from the UAE Federal Competitiveness and Statistics Centre (FCSC) UAE.Stat SDMX API. It does not create synthetic trade records. Coverage and missing values are shown as returned by the source. This is national trade statistics, not shipment-level tracking.

## What it answers
- How are UAE imports, non-oil exports and re-exports changing?
- What is the latest available month and how does it compare with prior periods?
- Which trade components drive total non-oil trade?
- Are there unusual month-on-month movements worth investigating?

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
The app needs internet access to retrieve official data.

## Source & method
- Publisher: Federal Competitiveness and Statistics Centre, UAE.
- Dataset: **Foreign Trade - Monthly**, dataflow `DF_TRADE_TOT_MTH`, version `5.1.0`.
- Source explorer: https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0
- SDMX REST endpoint pattern is documented in the source explorer. This project requests the dataset in SDMX-JSON and parses observations from the returned dimensions.
- Unit: AED. Frequency: monthly. The source explorer currently shows 2026 observations; the app dynamically displays the periods actually returned.

## Business interpretation
The app is designed as a first-line market-monitoring tool. A sharp movement is a **signal for analyst review**, not proof of a cause. Trade composition and growth should be interpreted with seasonality, policy changes and source revisions in mind.

## Product capabilities
- Official-data refresh at runtime; no fabricated sample rows.
- KPI cards, trend analysis, component mix and monthly movement.
- Download the source-derived table as CSV.
- Explicit source attribution, data freshness and limitations.
- Tests for metric calculations and source-data validation.

## Limitations
The public monthly aggregate series does not expose shipment IDs, containers, carrier SLAs, customs declarations or live vessel positions. Therefore, this project does not claim live shipment visibility, shipment ETA prediction or private logistics feeds.

## Dashboard preview

![UAE TRADEFLOW INTELLIGENCE interface preview](assets/dashboard-preview.svg)

> This is an illustrative interface preview, not a screenshot of a running deployment. Charts and metrics populate only after the app connects to or receives the official source data.

## Deployment

- **Target Streamlit URL:** [https://uae-tradeflow-intelligence.streamlit.app](https://uae-tradeflow-intelligence.streamlit.app) — reserved as the intended public URL; it is **not live until Community Cloud deployment is completed**.
- **Deploy from GitHub:** [Open Streamlit Community Cloud](https://share.streamlit.io/).
- Entrypoint: `app.py` · Branch: `main` · Dependencies: `requirements.txt`.
- Step-by-step instructions: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Stack
Python · Streamlit · Pandas · Plotly · Requests · SDMX REST

## Suggested next business use
A trade analyst could use the monthly trend and component mix to prepare a market update, identify trade contractions for follow-up, and shortlist partner markets for deeper HS-code/country-level research where additional official series are available.
