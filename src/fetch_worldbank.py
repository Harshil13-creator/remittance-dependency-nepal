# Thin client for the World Bank Open Data API. No key needed, and I haven't hit a rate
# limit on it, unlike NRB's own site which kept 503'ing on me.
# API docs: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

from __future__ import annotations

import requests

BASE_URL = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

# indicators used here:
#   BX.TRF.PWKR.DT.GD.ZS  personal remittances received, % of GDP
#   NY.GDP.MKTP.CD        GDP, current US$
#   SP.POP.TOTL           population, total


def fetch_indicator(country_iso3: str, indicator: str, per_page: int = 200) -> list[dict]:
    """Gets every available year for one country/indicator pair, oldest first,
    skipping years with no value reported."""
    url = BASE_URL.format(country=country_iso3, indicator=indicator)
    resp = requests.get(url, params={"format": "json", "per_page": per_page}, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    if not isinstance(payload, list) or len(payload) < 2:
        raise ValueError(f"Unexpected World Bank API response shape for {country_iso3}/{indicator}")

    records = payload[1] or []
    clean = [r for r in records if r.get("value") is not None]
    clean.sort(key=lambda r: r["date"])
    return clean


def fetch_many(countries: list[str], indicator: str) -> dict[str, list[dict]]:
    return {c: fetch_indicator(c, indicator) for c in countries}
