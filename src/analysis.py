# How exposed is Nepal's economy to a remittance shock, and how does that compare
# to other labor-exporting economies.

from __future__ import annotations

import math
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
    """Rough estimate of what a drop in remittance inflows (say, a Gulf labor market
    slowdown) costs directly, in GDP percentage points. Doesn't model second-round effects
    like reduced spending dragging GDP down further, so it's answering "how much income
    disappears" not "what happens to GDP growth next year"."""
    if not math.isfinite(latest_remittance_pct_gdp) or latest_remittance_pct_gdp < 0:
        raise ValueError("latest_remittance_pct_gdp must be finite and nonnegative")
    if not math.isfinite(shock_pct_drop) or not 0 <= shock_pct_drop <= 100:
        raise ValueError("shock_pct_drop must be between 0 and 100")

    direct_gdp_points_lost = latest_remittance_pct_gdp * (shock_pct_drop / 100)
    return {
        "baseline_remittance_pct_gdp": round(latest_remittance_pct_gdp, 2),
        "shock_pct_drop": shock_pct_drop,
        "direct_gdp_points_lost": round(direct_gdp_points_lost, 2),
        "remaining_remittance_pct_gdp": round(latest_remittance_pct_gdp - direct_gdp_points_lost, 2),
    }
