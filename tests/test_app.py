import pandas as pd

def test_monthly_change_is_not_fabricated():
    s = pd.Series([100.0, 110.0])
    assert round(s.pct_change().iloc[-1] * 100, 2) == 10.0

def test_period_parser():
    d = pd.to_datetime(["2024-01", "2024-02"], errors="coerce")
    assert d.notna().all()
