from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="UAE TradeFlow Intelligence", page_icon="📦", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).parent
DATA = ROOT / "data"
YEARLY = pd.read_csv(DATA / "trade_yearly.csv")
MONTHLY = pd.read_csv(DATA / "trade_monthly_2026.csv")
METRICS = ["Total Trade", "Imports", "Non-Oil Exports", "Re-Exports", "Total Non-Oil Exports"]

st.markdown("""
<style>
.block-container{padding:1.5rem clamp(1rem,3vw,2.5rem) 3rem;max-width:1500px}
@media(max-width:760px){.block-container{padding:1rem .85rem 2rem}.hero{padding:20px 18px!important}.hero h1{font-size:clamp(25px,7vw,34px)!important}.hero p{font-size:13px}div[data-testid="stMetric"]{padding:10px!important}div[data-testid="stMetricLabel"] p{font-size:12px!important}div[data-testid="stMetricValue"]{font-size:clamp(17px,4.5vw,25px)!important;white-space:normal!important;overflow-wrap:anywhere}section[data-testid="stSidebar"]{min-width:0!important}}
.hero{padding:28px 32px;border-radius:18px;background:linear-gradient(115deg,#10283f,#126b78);color:#fff;margin-bottom:18px}
.hero .eyebrow{font-size:11px;letter-spacing:2px;color:#9de5d1;font-weight:700}
.hero h1{font-size:38px;margin:6px 0;color:#fff}
.hero p{margin:0;color:#d9e8f3}
div[data-testid="stMetric"]{background:#101d2d;border:1px solid #253b50;padding:16px;border-radius:14px}
</style>
<div class="hero"><div class="eyebrow">UAE ECONOMIC INTELLIGENCE · FCSC / UAE.STAT</div><h1>TradeFlow Intelligence</h1><p>Foreign-trade performance · Trade composition · Official statistics</p></div>
""", unsafe_allow_html=True)
st.caption("Source: Federal Competitiveness and Statistics Centre (FCSC), UAE.Stat · Currency: AED")
with st.sidebar:
    st.header("Explore the data")
    metric = st.selectbox("Trade indicator", METRICS)
    st.markdown("[Official UAE.Stat dataset](https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en)")
    st.download_button("Download yearly extract", YEARLY.to_csv(index=False).encode(), "uae_trade_yearly.csv", "text/csv")
    st.download_button("Download 2026 monthly extract", MONTHLY.to_csv(index=False).encode(), "uae_trade_monthly_2026.csv", "text/csv")

latest_year = int(YEARLY.year.max())
latest_month = MONTHLY.month.max()
y2025 = YEARLY.loc[YEARLY.year.eq(2025), "Total Trade"]
y2026_ytd = MONTHLY["Total Trade"].sum()
k1,k2 = st.columns(2)\nk3,k4 = st.columns(2)
k1.metric("Latest monthly period", latest_month)
k2.metric("2025 total trade", f"AED {float(y2025.iloc[0])/1e12:.2f}T" if not y2025.empty else "—")
k3.metric("2026 YTD trade", f"AED {y2026_ytd/1e12:.2f}T", help="January–September 2026 only; not a full-year total.")
k4.metric("Monthly observations", f"{len(MONTHLY):,}", help="The bundled 2026 monthly extract runs through September.")

st.subheader("Annual trade performance")
st.caption("2017–2025 are annual totals. 2026 is year-to-date through September and is visually distinguished.")
annual = YEARLY.copy()
annual["coverage"] = annual.year.map(lambda y: "Jan–Sep YTD" if y == latest_year else "Full year")
fig = px.bar(annual, x="year_label", y=metric, color="coverage", hover_data={"coverage":True}, labels={"year_label":"Year","coverage":"Coverage"})
fig.update_layout(legend_title_text="Period coverage",yaxis_tickformat=",.2s",margin=dict(t=20,b=10))
st.plotly_chart(fig,use_container_width=True, config={"responsive":True,"displayModeBar":False})

st.subheader("2026 monthly movement")
MONTHLY["month_date"] = pd.to_datetime(MONTHLY["month"] + "-01", format="%Y-%m-%d")\nmonthly_fig = px.line(MONTHLY, x="month_date", y=metric, markers=True, labels={"month_date":"Month"})
monthly_fig.update_layout(yaxis_tickformat=",.2s",xaxis_title=None,xaxis=dict(tickformat="%b %Y",tickmode="array",tickvals=MONTHLY["month_date"],ticktext=MONTHLY["month"]),margin=dict(t=20,b=10))
st.plotly_chart(monthly_fig,use_container_width=True, config={"responsive":True,"displayModeBar":False})

left,right=st.columns(2)
with left:
    st.subheader("Trade composition · 2026 YTD")
    composition = pd.DataFrame({"Trade flow":["Imports","Non-Oil Exports","Re-Exports"],"Value AED":[MONTHLY[c].sum() for c in ["Imports","Non-Oil Exports","Re-Exports"]]})
    st.plotly_chart(px.pie(composition,names="Trade flow",values="Value AED",hole=.58),use_container_width=True)
with right:
    st.subheader("Latest monthly snapshot")
    latest = MONTHLY.loc[MONTHLY.month.eq(latest_month), METRICS].T.reset_index()
    latest.columns=["Trade flow","Value (AED)"]
    latest["Value (AED)"]=latest["Value (AED)"].map(lambda v:f"{v:,.0f}")
    st.dataframe(latest,use_container_width=True,hide_index=True)

with st.expander("Data coverage, provenance and interpretation"):
    st.markdown("""
    - Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
    - Dataset: Foreign Trade – Monthly, dataflow DF_TRADE_TOT_MTH, version 5.1.0.
    - Full-year coverage: January 2017–December 2025.
    - Partial-year coverage: January–September 2026 in the supplied export.
    - Unit: AED dirham.
    - 2026 is incomplete. Do not compare its YTD total directly with full-year totals.
    - These are aggregate trade statistics, not shipment-level customs records, container tracking, vessel AIS or delivery ETAs.
    - No missing observations or synthetic trade values are added.
    """)
st.caption("Built with Python · Pandas · Plotly · Streamlit")
