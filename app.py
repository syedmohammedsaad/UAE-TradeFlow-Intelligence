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
YEARLY["year"] = pd.to_numeric(YEARLY["year"], errors="raise").astype(int)
YEARLY["year_label"] = YEARLY["year"].astype(str)
MONTHLY["month_date"] = pd.to_datetime(MONTHLY["month"].astype(str) + "-01", format="%Y-%m-%d", errors="raise")
for frame, cols in [(YEARLY, METRICS), (MONTHLY, METRICS)]:
    for col in cols:
        frame[col] = pd.to_numeric(frame[col], errors="raise")

st.markdown("""
<style>
.block-container{padding:1.4rem clamp(1rem,3vw,2.5rem) 3rem;max-width:1500px}
.hero{padding:28px 32px;border-radius:18px;background:linear-gradient(115deg,#10283f,#126b78);color:#fff;margin-bottom:18px}
.hero .eyebrow{font-size:11px;letter-spacing:2px;color:#9de5d1;font-weight:700}
.hero h1{font-size:38px;margin:6px 0;color:#fff}.hero p{margin:0;color:#d9e8f3}
div[data-testid="stMetric"]{background:#101d2d;border:1px solid #253b50;padding:14px;border-radius:14px}
@media(max-width:760px){.block-container{padding:.9rem .8rem 2rem}.hero{padding:20px 18px}.hero h1{font-size:29px}.hero p{font-size:13px}div[data-testid="stMetric"]{padding:10px}div[data-testid="stMetricLabel"] p{font-size:12px}div[data-testid="stMetricValue"]{font-size:20px;white-space:normal;overflow-wrap:anywhere}}
</style>
<div class="hero"><div class="eyebrow">UAE ECONOMIC INTELLIGENCE · FCSC / UAE.STAT</div><h1>TradeFlow Intelligence</h1><p>Foreign-trade performance · Trade composition · Official statistics</p></div>
""", unsafe_allow_html=True)
st.caption("Source: Federal Competitiveness and Statistics Centre (FCSC), UAE.Stat · Currency: AED")
st.subheader("Explore the data")
metric = st.radio("Trade indicator", METRICS, horizontal=True, key="trade_metric", help="Tap an indicator to update all charts. No typing or search field is required.")
with st.expander("Downloads and official source"):
    st.markdown("[Official UAE.Stat dataset](https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0&lc=en)")
    d1,d2=st.columns(2)
    d1.download_button("Download yearly extract", YEARLY.drop(columns=["year_label"]).to_csv(index=False).encode(), "uae_trade_yearly.csv", "text/csv", use_container_width=True)
    d2.download_button("Download 2026 monthly extract", MONTHLY.drop(columns=["month_date"]).to_csv(index=False).encode(), "uae_trade_monthly_2026.csv", "text/csv", use_container_width=True)

latest_month = MONTHLY["month"].iloc[-1]
y2025 = YEARLY.loc[YEARLY["year"].eq(2025), "Total Trade"]
y2026_ytd = MONTHLY["Total Trade"].sum()
k1,k2 = st.columns(2)
k1.metric("Latest monthly period", latest_month)
k2.metric("2025 total trade", f"AED {float(y2025.iloc[0])/1e12:.2f}T" if not y2025.empty else "—")
k3,k4 = st.columns(2)
k3.metric("2026 YTD trade", f"AED {y2026_ytd/1e12:.2f}T", help="January–September 2026 only.")
k4.metric("Monthly observations", f"{len(MONTHLY):,}")

st.subheader("Annual trade performance")
st.caption("2017–2025 are full-year totals. 2026 is year-to-date through September.")
annual = YEARLY.copy()
annual["coverage"] = annual["year"].map(lambda y: "Jan–Sep YTD" if y == 2026 else "Full year")
fig = px.bar(annual, x="year_label", y=metric, color="coverage", category_orders={"year_label": annual["year_label"].tolist()}, labels={"year_label":"Year",metric:"Value (AED)","coverage":"Coverage"}, hover_data={"year":True,"coverage":True})
fig.update_xaxes(type="category", tickangle=0)
fig.update_layout(height=420, yaxis_tickformat=",.2s", legend_title_text="Period coverage", margin=dict(t=25,b=25))
st.plotly_chart(fig, use_container_width=True, config={"responsive":True,"displayModeBar":False})

st.subheader("Monthly trade movement · 2026")
monthly_fig = px.line(MONTHLY, x="month_date", y=metric, markers=True, labels={"month_date":"Month",metric:"Value (AED)"})
monthly_fig.update_xaxes(type="date", tickformat="%b", dtick="M1")
monthly_fig.update_layout(height=380, yaxis_tickformat=",.2s", margin=dict(t=20,b=30))
st.plotly_chart(monthly_fig, use_container_width=True, config={"responsive":True,"displayModeBar":False})

st.subheader("Trade composition · 2026 YTD")
composition = pd.DataFrame({"Trade flow":["Imports","Non-Oil Exports","Re-Exports"],"Value AED":[MONTHLY[c].sum() for c in ["Imports","Non-Oil Exports","Re-Exports"]]})
st.plotly_chart(px.pie(composition,names="Trade flow",values="Value AED",hole=.58),use_container_width=True,config={"responsive":True,"displayModeBar":False})
st.subheader("Latest monthly snapshot")
latest = MONTHLY.iloc[-1][METRICS].rename_axis("Trade flow").reset_index(name="Value (AED)")
latest["Value (AED)"] = latest["Value (AED)"].map(lambda v:f"{v:,.0f}")
st.dataframe(latest,use_container_width=True,hide_index=True)

with st.expander("Data coverage, provenance and interpretation"):
    st.markdown("""
    - Publisher: Federal Competitiveness and Statistics Centre (FCSC), UAE.
    - Dataset: Foreign Trade – Monthly, dataflow DF_TRADE_TOT_MTH, version 5.1.0.
    - Annual coverage: 2017–2025; partial-year 2026 coverage: January–September.
    - Unit: AED. 2026 is incomplete and must not be compared directly with full-year totals.
    - These are aggregate trade statistics, not shipment-level customs records, container tracking, vessel AIS or delivery ETAs.
    - No missing observations or synthetic trade values are added.
    """)
st.caption("Built with Python · Pandas · Plotly · Streamlit")
