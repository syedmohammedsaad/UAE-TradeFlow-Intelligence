import json
from datetime import datetime, timezone
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="UAE TradeFlow Intelligence", page_icon="📦", layout="wide")
API = "https://releaseeuaestat.fcsc.gov.ae/rest/data/FCSA,DF_TRADE_TOT_MTH,5.1.0/.M.......?startPeriod=2017-01&dimensionAtObservation=AllDimensions"
SOURCE = "https://uaestat.fcsc.gov.ae/vis?df%5Bag%5D=FCSA&df%5Bds%5D=FCSC-RDS&df%5Bid%5D=DF_TRADE_TOT_MTH&df%5Bvs%5D=5.1.0"

@st.cache_data(ttl=3600, show_spinner="Retrieving official UAE trade statistics…")
def load_data():
    r = requests.get(API, headers={"Accept":"application/vnd.sdmx.data+json;version=2.0.0, application/vnd.sdmx.data+json;version=1.0.0, application/json"}, timeout=45)
    r.raise_for_status()
    payload = r.json()
    # SDMX-JSON 2.0 data structure
    data = payload.get("data", payload)
    datasets = data.get("dataSets", [])
    structure = data.get("structure", payload.get("structure", {}))
    dims = structure.get("dimensions", {}).get("observation", [])
    time_dim = next((d for d in dims if d.get("id") in ("TIME_PERIOD","TIME_PERIODS")), None)
    series_dim = next((d for d in dims if d.get("id") in ("MEASURE","TRADE_TYPE","INDICATOR")), None)
    rows = []
    if not datasets or not time_dim:
        raise ValueError("Unexpected SDMX response structure. Please check the official data explorer/API.")
    times = time_dim.get("values", [])
    # Flatten all series and observations, supporting SDMX-JSON 1.x/2.x common layout.
    def walk(node, path=()):
        if isinstance(node, dict):
            if "observations" in node:
                for k, vals in node["observations"].items():
                    rows.append((path, int(k), vals[0] if isinstance(vals, list) else vals))
            else:
                for k,v in node.items():
                    if isinstance(v, dict): walk(v, path+(k,))
    for ds in datasets: walk(ds.get("series", ds))
    if not rows:
        # Try flat observations from SDMX-JSON 2.0
        obs = datasets[0].get("observations", {}) if datasets else {}
        for key, vals in obs.items():
            parts = key.split(":")
            t = int(parts[-1])
            rows.append((tuple(parts[:-1]), t, vals[0] if isinstance(vals,list) else vals))
    if not rows:
        raise ValueError("No observations found in the official response.")
    time_values = [x.get("id", str(i)) for i,x in enumerate(times)]
    out=[]
    for path, ti, val in rows:
        if ti >= len(time_values) or val is None: continue
        out.append({"period":time_values[ti], "value_aed":float(val), "series_key":" / ".join(map(str,path)) or "Total"})
    df=pd.DataFrame(out)
    df["period_date"]=pd.to_datetime(df["period"], errors="coerce")
    df=df.dropna(subset=["period_date"]).sort_values("period_date")
    return df, datetime.now(timezone.utc).isoformat()

st.markdown("<div style='padding:22px 26px;border-radius:18px;background:linear-gradient(110deg,#102a43,#176b87);color:white'><div style='font-size:13px;letter-spacing:2px'>UAE ECONOMIC INTELLIGENCE</div><h1 style='margin:6px 0;color:white'>TradeFlow</h1><div>Official monthly trade statistics · Market monitoring · Analyst workbench</div></div>", unsafe_allow_html=True)
st.caption("Source: UAE Federal Competitiveness and Statistics Centre (FCSC) · Foreign Trade - Monthly · AED")
try:
    df, refreshed=load_data()
    st.success(f"Live source retrieval succeeded · Retrieved {len(df):,} observations · App refresh: {refreshed}")
    st.caption("The source series is an official statistical aggregate, not shipment-level operational data.")
    if df.empty: st.warning("The source returned no non-null observations for this query.")
    else:
        # Selectable source series. Series labels are kept exactly as represented by the API.
        series=sorted(df.series_key.unique())
        selected=st.multiselect("Trade series", series, default=series[:min(5,len(series))])
        view=df[df.series_key.isin(selected)] if selected else df.iloc[0:0]
        latest=df.period_date.max()
        last=view[view.period_date==latest]
        c1,c2,c3=st.columns(3)
        c1.metric("Latest period", latest.strftime("%b %Y"))
        c2.metric("Series displayed", len(selected))
        c3.metric("Observations", f"{len(view):,}")
        if not view.empty:
            st.subheader("Trade value over time")
            st.plotly_chart(px.line(view,x="period_date",y="value_aed",color="series_key",markers=True,labels={"period_date":"Month","value_aed":"Value (AED)","series_key":"Series"}),use_container_width=True)
            left,right=st.columns(2)
            with left:
                st.subheader("Latest available observations")
                st.dataframe(last[["series_key","period","value_aed"]].sort_values("value_aed",ascending=False),use_container_width=True,hide_index=True)
            with right:
                st.subheader("Month-on-month movement")
                wide=view.pivot_table(index="period_date",columns="series_key",values="value_aed",aggfunc="sum").sort_index()
                mom=wide.pct_change()*100
                if len(mom)>1: st.plotly_chart(px.bar(mom.tail(18).reset_index().melt("period_date",var_name="series",value_name="change_pct"),x="period_date",y="change_pct",color="series",barmode="group",labels={"change_pct":"Change (%)","period_date":"Month"}),use_container_width=True)
            st.subheader("Analyst data table")
            st.dataframe(view.sort_values("period_date",ascending=False),use_container_width=True,hide_index=True)
            st.download_button("Download official-data extract (CSV)",view.to_csv(index=False).encode(), "uae_trade_official_extract.csv","text/csv")
        with st.expander("Data source, definitions & limitations"):
            st.markdown(f"**Official source:** [UAE.Stat Foreign Trade - Monthly]({SOURCE})")
            st.write("Values and series labels are taken from the live SDMX response. Missing observations are not imputed. Interpret monthly changes with care; this dashboard does not establish causality.")
except Exception as e:
    st.error("Could not retrieve or parse the official source right now.")
    st.code(str(e))
    st.markdown(f"Open the [official UAE.Stat data explorer]({SOURCE}) to verify source availability.")
