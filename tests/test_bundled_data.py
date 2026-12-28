from pathlib import Path
import pandas as pd

def test_bundled_trade_extracts_have_expected_coverage():
    root=Path(__file__).resolve().parents[1]/"data"
    yearly=pd.read_csv(root/"trade_yearly.csv")
    monthly=pd.read_csv(root/"trade_monthly_2026.csv")
    assert yearly.year.min()==2017
    assert yearly.loc[yearly.year.eq(2025)].shape[0]==1
    assert monthly.month.min()=="2026-01"
    assert monthly.month.max()=="2026-09"
    assert monthly["Total Trade"].notna().all()
    assert (monthly["Total Trade"]>0).all()
