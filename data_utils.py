import io
import pandas as pd

VALUE_NAMES = {"OBS_VALUE", "OBSERVATION_VALUE", "VALUE"}
TIME_NAMES = {"TIME_PERIOD", "TIME"}

def parse_sdmx_csv(content: str) -> pd.DataFrame:
    """Parse an SDMX-CSV payload without inventing or imputing observations."""
    if not content or not content.strip():
        raise ValueError("The source returned an empty response.")
    frame = pd.read_csv(io.StringIO(content))
    value_col = next((c for c in frame.columns if str(c).strip().upper() in VALUE_NAMES), None)
    time_col = next((c for c in frame.columns if str(c).strip().upper() in TIME_NAMES), None)
    if value_col is None or time_col is None:
        raise ValueError(f"Expected an SDMX observation value and time column; received: {list(frame.columns)}")
    frame = frame.rename(columns={value_col: "value_aed", time_col: "period_raw"})
    frame["value_aed"] = pd.to_numeric(frame["value_aed"], errors="coerce")
    frame["period"] = pd.to_datetime(frame["period_raw"], errors="coerce")
    frame = frame.dropna(subset=["value_aed", "period"]).copy()
    if frame.empty:
        raise ValueError("The source response contained no valid numeric observations.")
    return frame

def parse_uploaded_trade_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        content = uploaded_file.getvalue().decode("utf-8-sig")
    elif name.endswith((".xlsx", ".xls")):
        raw = pd.read_excel(uploaded_file)
        raw.columns = [str(c).strip() for c in raw.columns]
        value_col = next((c for c in raw.columns if c.strip().upper() in VALUE_NAMES), None)
        time_col = next((c for c in raw.columns if c.strip().upper() in TIME_NAMES), None)
        if value_col is None or time_col is None:
            raise ValueError("Excel file must contain TIME_PERIOD and OBS_VALUE (or equivalent SDMX column names).")
        raw = raw.rename(columns={value_col: "OBS_VALUE", time_col: "TIME_PERIOD"})
        return parse_sdmx_csv(raw.to_csv(index=False))
    else:
        raise ValueError("Upload a CSV or XLSX export from the official UAE.Stat explorer.")
    return parse_sdmx_csv(content)
