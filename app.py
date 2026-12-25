import io
from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from data_utils import parse_sdmx_csv, parse_uploaded_trade_file

st.set_page_config(page_title="UAE TradeFlow Intelligence", page_icon="📦", layout="wide")
API = "https://releaseeuaestat.fcsc.gov.ae/rest/data/FCSA,DF_TRADE_TOT_MTH,5.1.0/.M......."
SOURCE = "https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en"
st.markdown("""<div style="padding:24px 28px;border-radius:20px;background:linear-gradient(110deg,#102a43,#176b87);color:white"><div style="font-size:12px;letter-spacing:2px">UAE ECONOMIC INTELLIGENCE</div><h1 style="margin:7px 0;color:white">TradeFlow</h1><div>Official foreign-trade statistics · Market monitoring · Analyst workbench</div></div>""", unsafe_allow_html=True)
st.caption("Federal Competitiveness and Statistics Centre (FCSC) · UAE.Stat · Monthly observations · AED")

with st.sidebar:
    st.header("Data controls")
    start = st.selectbox("Start period", ["2026-01", "2025-01", "2023-01", "2020-01"], index=0)
    st.markdown(f"[Official data explorer]({SOURCE})")

@st.cache_data(ttl=3600, show_spinner="Retrieving official UAE trade statistics…")
def load_official_data(start_period):
    response = requests.get(
        API,
        params={"startPeriod": start_period, "dimensionAtObservation": "AllDimensions"},
        headers={
            "Accept": "text/csv, application/vnd.sdmx.data+csv;version=2.0.0, application/vnd.sdmx.data+csv;version=1.0.0, */*",
            "User-Agent": "Mozilla/5.0 (compatible; UAE-TradeFlow-Intelligence/1.0)",
            "Referer": SOURCE,
        },
        timeout=45,
    )
    response.raise_for_status()
    return parse_sdmx_csv(response.text), datetime.now(timezone.utc).isoformat()

df = None
source_label = None
api_error = None
try:
    df, refreshed = load_official_data(start)
    source_label = f"Live FCSC API · refreshed {refreshed}"
except (requests.RequestException, ValueError, pd.errors.ParserError) as exc:
    api_error = str(exc)

if df is not None:
    st.success(f"Official source connected · {len(df):,} observations · {source_label}")
else:
    st.warning("Live FCSC API access is currently unavailable from this deployment. No synthetic data is shown.")
    with st.expander("API diagnostic"):
        st.code(api_error or "Unknown source error")
    st.markdown(f"Download the dataset from the [official UAE.Stat Foreign Trade – Monthly explorer]({SOURCE}), then upload its CSV/XLSX export below.")
    uploaded = st.file_uploader("Upload official UAE.Stat export", type=["csv", "xlsx"])
    if uploaded is not None:
        try:
            df = parse_uploaded_trade_file(uploaded)
            source_label = f"User-uploaded official export · {uploaded.name}"
            st.success(f"Loaded {len(df):,} source observations. Verify the source date and metadata before interpreting.")
        except Exception as exc:
            st.error(f"Could not parse the uploaded file: {exc}")

if df is None:
    st.info("The dashboard will activate when the live source is reachable or a valid official export is uploaded.")
    st.stop()

st.caption(f"Data provenance: {source_label}")
dimensions = [c for c in df.columns if c not in ("value_aed", "period", "period_raw") and not str(c).upper().startswith(("STRUCTURE", "ACTION", "OBS_STATUS", "OBS_CONF", "OBS_PRE_BREAK", "OBS_COM", "DECIMALS", "UNIT_MULT"))]
with st.expander("Filter source dimensions", expanded=True):
    selections = {}
    for col in dimensions:
        values = sorted(df[col].dropna().astype(str).unique())
        if 1 < len(values) <= 80:
            selected = st.multiselect(col.replace("_", " ").title(), values, default=values if len(values) <= 12 else [])
            if selected:
                selections[col] = selected
view = df.copy()
for col, selected in selections.items():
    view = view[view[col].astype(str).isin(selected)]

if view.empty:
    st.warning("No records match the selected dimensions.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Observations", f"{len(view):,}")
c2.metric("Latest period", view.period.max().strftime("%b %Y"))
c3.metric("Distinct periods", view.period.nunique())
c4.metric("Source dimensions", len(dimensions))
st.subheader("Trade value trend")
series_col = next((c for c in dimensions if view[c].nunique() > 1 and view[c].nunique() <= 15), None)
if series_col:
    trend = view.groupby(["period", series_col], dropna=False, as_index=False).value_aed.sum()
    fig = px.line(trend, x="period", y="value_aed", color=series_col, markers=True, labels={"period":"Month", "value_aed":"Trade value (AED)", series_col:series_col.replace("_"," ").title()})
else:
    trend = view.groupby("period", as_index=False).value_aed.sum()
    fig = px.line(trend, x="period", y="value_aed", markers=True, labels={"period":"Month", "value_aed":"Trade value (AED)"})
st.plotly_chart(fig, use_container_width=True)
left, right = st.columns(2)
with left:
    st.subheader("Latest available observations")
    st.dataframe(view[view.period == view.period.max()].sort_values("value_aed", ascending=False).head(30), use_container_width=True, hide_index=True)
with right:
    st.subheader("Month-on-month movement")
    monthly = view.groupby("period", as_index=False).value_aed.sum().sort_values("period")
    monthly["change_pct"] = monthly.value_aed.pct_change() * 100
    st.plotly_chart(px.bar(monthly.tail(24), x="period", y="change_pct", labels={"period":"Month", "change_pct":"Change (%)"}), use_container_width=True)
st.subheader("Source observations")
st.dataframe(view.sort_values("period", ascending=False), use_container_width=True, hide_index=True)
st.download_button("Download filtered data", view.to_csv(index=False).encode("utf-8"), "uae_trade_official_extract.csv", "text/csv")
with st.expander("Source, definitions and limitations"):
    st.markdown(f"**Publisher:** FCSC · **Dataset:** Foreign Trade - Monthly · **Dataflow:** `DF_TRADE_TOT_MTH` · [Official explorer]({SOURCE})")
    st.write("Values and dimensions are taken from the official source export or live SDMX response. No missing observations are imputed.")
    st.warning("These are aggregate statistics, not individual shipments, container tracking, vessel AIS, customs declarations or shipment ETA predictions.")
