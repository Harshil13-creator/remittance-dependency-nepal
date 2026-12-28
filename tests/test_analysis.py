import pytest

from src.analysis import build_comparison_table, records_to_series, remittance_shock_scenario


def test_records_to_series_indexes_by_year_and_sorts():
    records = [
        {"date": "2022", "value": 22.8},
        {"date": "2021", "value": 22.3},
        {"date": "2023", "value": 26.2},
    ]
    series = records_to_series(records)
    assert list(series.index) == [2021, 2022, 2023]
    assert series.loc[2023] == 26.2


def test_build_comparison_table_keeps_only_latest_n_years():
    data = {
        "Nepal": [{"date": str(y), "value": float(y)} for y in range(2015, 2024)],
        "India": [{"date": str(y), "value": float(y) / 10} for y in range(2015, 2024)],
    }
    table = build_comparison_table(data, latest_n=3)
    assert list(table.index) == [2021, 2022, 2023]
    assert set(table.columns) == {"Nepal", "India"}


class TestRemittanceShockScenario:
    def test_computes_direct_gdp_points_lost(self):
        result = remittance_shock_scenario(latest_remittance_pct_gdp=26.0, shock_pct_drop=20)
        assert result["direct_gdp_points_lost"] == 5.2
        assert result["remaining_remittance_pct_gdp"] == 20.8

    def test_zero_shock_changes_nothing(self):
        result = remittance_shock_scenario(26.0, 0)
        assert result["direct_gdp_points_lost"] == 0
        assert result["remaining_remittance_pct_gdp"] == 26.0

    def test_full_shock_zeroes_it_out(self):
        result = remittance_shock_scenario(26.0, 100)
        assert result["remaining_remittance_pct_gdp"] == 0

    @pytest.mark.parametrize("bad_shock", [-1, 101, 150])
    def test_rejects_out_of_range_shock(self, bad_shock):
        with pytest.raises(ValueError):
            remittance_shock_scenario(26.0, bad_shock)

    @pytest.mark.parametrize("baseline", [-1, float("nan"), float("inf")])
    def test_rejects_invalid_baseline(self, baseline):
        with pytest.raises(ValueError):
            remittance_shock_scenario(baseline, 25)

    @pytest.mark.parametrize("shock", [float("nan"), float("inf")])
    def test_rejects_nonfinite_shock(self, shock):
        with pytest.raises(ValueError):
            remittance_shock_scenario(26, shock)
