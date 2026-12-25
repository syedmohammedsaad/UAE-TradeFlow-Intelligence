import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from data_utils import parse_sdmx_csv

def test_parse_sdmx_csv_preserves_real_values_and_periods():
    csv = "TIME_PERIOD,REF_AREA,OBS_VALUE\n2026-01,AE,125.5\n2026-02,AE,140\n"
    result = parse_sdmx_csv(csv)
    assert result["value_aed"].tolist() == [125.5, 140.0]
    assert result["period"].dt.strftime("%Y-%m").tolist() == ["2026-01", "2026-02"]

def test_parse_sdmx_csv_rejects_missing_required_columns():
    with pytest.raises(ValueError, match="Expected an SDMX"):
        parse_sdmx_csv("TIME_PERIOD,REF_AREA\n2026-01,AE\n")

def test_parse_sdmx_csv_rejects_empty_observations():
    with pytest.raises(ValueError, match="no valid numeric"):
        parse_sdmx_csv("TIME_PERIOD,OBS_VALUE\n2026-01,not-a-number\n")
