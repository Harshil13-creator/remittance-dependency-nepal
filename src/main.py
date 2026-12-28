"""
CLI entry point: fetches live remittance-dependency data for Nepal and peer labor-exporting
economies from the World Bank Open Data API, prints a comparison, and runs a shock scenario.

Usage:
    python -m src.main
    python -m src.main --shock 30     # model a 30% drop in remittance inflows
"""

from __future__ import annotations

import argparse
import datetime
import os

from src.analysis import build_comparison_table, remittance_shock_scenario
from src.fetch_worldbank import fetch_many

INDICATOR_PCT_GDP = "BX.TRF.PWKR.DT.GD.ZS"

# Peer labor-exporting economies, chosen for genuine comparability (large diaspora workforces
# remitting to a home economy), not an arbitrary country list.
COUNTRIES = {
    "NPL": "Nepal",
    "PHL": "Philippines",
    "BGD": "Bangladesh",
    "LKA": "Sri Lanka",
    "IND": "India",
}


def snapshot_raw_data(raw: dict[str, list[dict]], out_dir: str) -> str:
    """Saves the raw API response to data/ with a timestamp, so every number in any report
    is traceable back to exactly what the API returned and when."""
    os.makedirs(out_dir, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(out_dir, f"remittance_pct_gdp_{timestamp}.csv")

    with open(path, "w") as f:
        f.write("country_iso3,country_name,year,remittance_pct_gdp\n")
        for iso3, records in raw.items():
            name = COUNTRIES.get(iso3, iso3)
            for r in records:
                f.write(f"{iso3},{name},{r['date']},{r['value']}\n")

    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shock", type=float, default=20.0, help="Percent drop in remittance inflows to model (default: 20)")
    parser.add_argument("--no-snapshot", action="store_true", help="Skip saving a dated CSV snapshot to data/")
    args = parser.parse_args()

    print(f"Fetching live remittances-as-%-of-GDP data for {len(COUNTRIES)} countries from World Bank API...\n")
    raw = fetch_many(list(COUNTRIES.keys()), INDICATOR_PCT_GDP)

    renamed = {COUNTRIES[iso3]: records for iso3, records in raw.items()}
    table = build_comparison_table(renamed)
    print("Remittances as % of GDP, most recent years available:\n")
    print(table.round(1).to_string())

    latest_nepal = float(table["Nepal"].dropna().iloc[-1])
    latest_year = table["Nepal"].dropna().index[-1]
    print(f"\nLatest Nepal figure: {latest_nepal:.1f}% of GDP (year {latest_year})\n")

    scenario = remittance_shock_scenario(latest_nepal, args.shock)
    print(f"Scenario — a {args.shock:.0f}% drop in remittance inflows:")
    for k, v in scenario.items():
        print(f"  {k}: {v}")

    if not args.no_snapshot:
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        path = snapshot_raw_data(raw, data_dir)
        print(f"\nRaw data snapshot saved to: {path}")


if __name__ == "__main__":
    main()
