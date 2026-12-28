import csv
import json
from pathlib import Path

import pytest

from src.analysis import remittance_shock_scenario
from src.build_dashboard import ROOT, build_dashboard


def test_export_preserves_saved_values_and_common_year(tmp_path):
    snapshot = sorted((ROOT / "data").glob("remittance_pct_gdp_*.csv"))[-1]
    output = tmp_path / "data.json"
    payload = build_dashboard(snapshot, output)
    assert json.loads(output.read_text()) == payload
    with snapshot.open() as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        assert payload["countries"][row["country_iso3"]]["values"][row["year"]] == float(row["remittance_pct_gdp"])
    year = str(payload["comparison_years"][-1])
    assert all(year in country["values"] for country in payload["countries"].values())
    baseline = payload["countries"]["NPL"]["values"][year]
    assert remittance_shock_scenario(baseline, 25)["direct_gdp_points_lost"] == 8.08
    assert (tmp_path / "snapshot.csv").read_bytes() == snapshot.read_bytes()


@pytest.mark.parametrize("rows", [
    "NPL,Nepal,2025,nan\nIND,India,2025,3.8\n",
    "NPL,Nepal,2025,32\nNPL,Nepal,2025,33\nIND,India,2025,3.8\n",
    "NPL,Nepal,2025,32\nIND,India,2024,3.8\n",
])
def test_export_rejects_unusable_snapshot(tmp_path, rows):
    snapshot = tmp_path / "remittance_pct_gdp_20261228T065821Z.csv"
    snapshot.write_text("country_iso3,country_name,year,remittance_pct_gdp\n" + rows)
    with pytest.raises(ValueError):
        build_dashboard(snapshot, tmp_path / "data.json")
