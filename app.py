import io
from datetime import datetime, timezone
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="UAE TradeFlow Intelligence",page_icon="📦",layout="wide")
API="https://releaseeuaestat.fcsc.gov.ae/rest/data/FCSA,DF_TRADE_TOT_MTH,5.1.0/.M......."
SOURCE="https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0"
st.markdown("""<div style="padding:24px 28px;border-radius:20px;background:linear-gradient(110deg,#102a43,#176b87);color:white"><div style="font-size:12px;letter-spacing:2px">UAE ECONOMIC INTELLIGENCE</div><h1 style="margin:7px 0;color:white">TradeFlow</h1><div>Official foreign-trade statistics · Market monitoring · Analyst workbench</div></div>""",unsafe_allow_html=True)
st.caption("Federal Competitiveness and Statistics Centre (FCSC) · UAE.Stat · Monthly observations · AED")
@st.cache_data(ttl=3600,show_spinner="Retrieving official UAE trade statistics…")
def load_data(start_period):
    response=requests.get(API,params={"startPeriod":start_period,"dimensionAtObservation":"AllDimensions"},headers={"Accept":"application/vnd.sdmx.data+csv;version=1.0.0"},timeout=60)
    response.raise_for_status()
    if not response.text.strip(): raise ValueError("The official API returned an empty response.")
    df=pd.read_csv(io.StringIO(response.text))
    # SDMX-CSV uses OBS_VALUE; retain all dimensions for transparent slicing.
    value_col=next((c for c in df.columns if c.upper() in ("OBS_VALUE","OBSERVATION_VALUE","VALUE")),None)
    if value_col is None: raise ValueError(f"SDMX-CSV response has no observation-value column. Returned columns: {list(df.columns)}")
    df=df.rename(columns={value_col:"value_aed"})
    df["value_aed"]=pd.to_numeric(df["value_aed"],errors="coerce")
    time_col=next((c for c in df.columns if c.upper() in ("TIME_PERIOD","TIME")),None)
    if time_col is None: raise ValueError(f"No TIME_PERIOD column in source response. Columns: {list(df.columns)}")
    df["period"]=pd.to_datetime(df[time_col],errors="coerce")
    df=df.dropna(subset=["value_aed","period"])
    if df.empty: raise ValueError("The API returned no numeric observations for the selected period.")
    return df,datetime.now(timezone.utc).isoformat()

with st.sidebar:
    st.header("Data controls")
    start=st.selectbox("Start period",["2015-01","2017-01","2020-01","2023-01","2025-01"],index=1)
    st.markdown(f"[Official data explorer]({SOURCE})")
try:
    df,refresh_time=load_data(start)
    st.success(f"Official source connected · {len(df):,} observations retrieved · refreshed {refresh_time}")
    dimensions=[c for c in df.columns if c not in ("value_aed","period") and not c.upper().startswith(("STRUCTURE","ACTION","OBS_STATUS","OBS_CONF","OBS_PRE_BREAK","OBS_COM","DECIMALS","UNIT_MULT"))]
    with st.expander("Filter official trade dimensions",expanded=True):
        selections={}
        for col in dimensions:
            values=sorted(df[col].dropna().astype(str).unique())
            if 1<len(values)<=80:
                chosen=st.multiselect(col.replace("_"," ").title(),values,default=values if len(values)<=12 else [])
                if chosen: selections[col]=chosen
        view=df.copy()
        for col,chosen in selections.items(): view=view[view[col].astype(str).isin(chosen)]
    if view.empty: st.warning("No records match the selected dimensions.")
    else:
        # Summaries are descriptive; source dimensions are not relabelled as economic concepts.
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Observations",f"{len(view):,}")
        c2.metric("Latest period",view.period.max().strftime("%b %Y"))
        c3.metric("Distinct periods",view.period.nunique())
        c4.metric("Source dimensions",len(dimensions))
        st.subheader("Trade value trend")
        series_col=next((c for c in dimensions if view[c].nunique()>1 and view[c].nunique()<=15),None)
        if series_col:
            trend=view.groupby(["period",series_col],dropna=False,as_index=False).value_aed.sum()
            fig=px.line(trend,x="period",y="value_aed",color=series_col,markers=True,labels={"period":"Month","value_aed":"Trade value (AED)",series_col:series_col.replace("_"," ").title()})
        else:
            trend=view.groupby("period",as_index=False).value_aed.sum()
            fig=px.line(trend,x="period",y="value_aed",markers=True,labels={"period":"Month","value_aed":"Trade value (AED)"})
        st.plotly_chart(fig,use_container_width=True)
        left,right=st.columns(2)
        with left:
            st.subheader("Latest available observations")
            latest=view[view.period==view.period.max()].sort_values("value_aed",ascending=False)
            st.dataframe(latest.head(30),use_container_width=True,hide_index=True)
        with right:
            st.subheader("Month-on-month movement")
            monthly=view.groupby("period",as_index=False).value_aed.sum().sort_values("period")
            monthly["change_pct"]=monthly.value_aed.pct_change()*100
            st.plotly_chart(px.bar(monthly.tail(24),x="period",y="change_pct",labels={"period":"Month","change_pct":"Change (%)"}),use_container_width=True)
        st.subheader("Official source observations")
        st.dataframe(view.sort_values("period",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("Download filtered official data",view.to_csv(index=False).encode(),"uae_trade_official_extract.csv","text/csv")
    with st.expander("Source, definitions and limitations"):
        st.markdown(f"**Publisher:** FCSC · **Dataset:** Foreign Trade - Monthly · **Dataflow:** `DF_TRADE_TOT_MTH` · [Source explorer]({SOURCE})")
        st.write("Values and dimensions are taken from the live SDMX-CSV response. No missing observations are imputed. Interpret month-on-month movements with seasonality, policy changes and revisions in mind.")
        st.warning("These are aggregate statistical observations, not individual shipments. The app does not provide container tracking, live vessel positions, customs declarations or shipment ETA predictions.")
except Exception as exc:
    st.error("The official FCSC API could not be retrieved or parsed.")
    st.code(str(exc))
    st.markdown(f"Use the [official UAE.Stat explorer]({SOURCE}) to verify availability and series dimensions.")
