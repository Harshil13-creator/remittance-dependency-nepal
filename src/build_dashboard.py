"""Build the dashboard data from a saved CSV; no network access required."""

import argparse
import csv
import datetime as dt
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_dashboard(snapshot: Path, output: Path) -> dict:
    countries = {}
    with snapshot.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            value = float(row["remittance_pct_gdp"])
            if not math.isfinite(value) or value < 0:
                raise ValueError("Remittance values must be finite and nonnegative")
            country = countries.setdefault(row["country_iso3"], {"name": row["country_name"], "values": {}})
            year = str(int(row["year"]))
            if year in country["values"]:
                raise ValueError(f"Duplicate country/year: {row['country_iso3']}/{year}")
            country["values"][year] = value
    if "NPL" not in countries or len(countries) < 2:
        raise ValueError("The snapshot needs Nepal and at least one peer economy")
    years = sorted(set.intersection(*(set(country["values"]) for country in countries.values())), key=int)
    if not years:
        raise ValueError("No common comparison year is available")
    captured = dt.datetime.strptime(snapshot.stem.removeprefix("remittance_pct_gdp_"), "%Y%m%dT%H%M%SZ")
    payload = {
        "indicator": "BX.TRF.PWKR.DT.GD.ZS",
        "snapshot": snapshot.name,
        "captured_at": captured.replace(tzinfo=dt.timezone.utc).isoformat(),
        "comparison_years": [int(year) for year in years],
        "countries": countries,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    # Keep the download beside the generated JSON so a static host serves both.
    (output.parent / "snapshot.csv").write_bytes(snapshot.read_bytes())
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Defaults to the latest saved CSV")
    args = parser.parse_args()
    snapshots = sorted((ROOT / "data").glob("remittance_pct_gdp_*.csv"))
    if args.snapshot is None and not snapshots:
        parser.error("No saved snapshot found. Run python -m src.main first.")
    snapshot = args.snapshot if args.snapshot is not None else snapshots[-1]
    destination = ROOT / "web" / "data.json"
    build_dashboard(snapshot, destination)
    print(f"Built {destination} from {snapshot.name}")


if __name__ == "__main__":
    main()
