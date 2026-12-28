"""
Core analysis: how exposed is Nepal's economy to a remittance shock, and how does that
exposure compare to peer labor-exporting economies.
"""

from __future__ import annotations

import pandas as pd


def records_to_series(records: list[dict]) -> pd.Series:
    """Converts World Bank API records into a year-indexed pandas Series."""
    years = [int(r["date"]) for r in records]
    values = [float(r["value"]) for r in records]
    return pd.Series(values, index=years).sort_index()


def build_comparison_table(remittance_pct_gdp_by_country: dict[str, list[dict]], latest_n: int = 5) -> pd.DataFrame:
    """
    Builds a country x year table of remittances-as-%-of-GDP for the most recent
    `latest_n` years each country has data for.
    """
    series_by_country = {
        country: records_to_series(records) for country, records in remittance_pct_gdp_by_country.items()
    }
    df = pd.DataFrame(series_by_country)
    return df.tail(latest_n)


def remittance_shock_scenario(
    latest_remittance_pct_gdp: float,
    shock_pct_drop: float,
) -> dict:
    """
    Estimates the direct GDP-share impact of a shock to remittance inflows (e.g. a Gulf
    labor-market slowdown cutting inflows by `shock_pct_drop`%).

    This is a first-order estimate only: it does not model second-round effects (reduced
    consumption spending further depressing GDP, exchange-rate effects, etc.) — it answers
    "how many GDP-percentage-points of income disappear directly", not "what happens to GDP
    growth next year".
    """
    if not 0 <= shock_pct_drop <= 100:
        raise ValueError("shock_pct_drop must be between 0 and 100")

    direct_gdp_points_lost = latest_remittance_pct_gdp * (shock_pct_drop / 100)
    return {
        "baseline_remittance_pct_gdp": round(latest_remittance_pct_gdp, 2),
        "shock_pct_drop": shock_pct_drop,
        "direct_gdp_points_lost": round(direct_gdp_points_lost, 2),
        "remaining_remittance_pct_gdp": round(latest_remittance_pct_gdp - direct_gdp_points_lost, 2),
    }
