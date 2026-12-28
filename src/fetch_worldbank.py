"""
Thin client for the World Bank Open Data API — no API key required, no rate limiting
observed in practice. Used here for Nepal's remittance and macroeconomic indicators.

API docs: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392
"""

from __future__ import annotations

import requests

BASE_URL = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

# Indicators used by this project:
#   BX.TRF.PWKR.DT.GD.ZS — Personal remittances, received (% of GDP)
#   NY.GDP.MKTP.CD        — GDP (current US$)
#   SP.POP.TOTL           — Population, total


def fetch_indicator(country_iso3: str, indicator: str, per_page: int = 200) -> list[dict]:
    """
    Fetches every available year for one country/indicator pair.
    Returns a list of {"date": "YYYY", "value": float|None, ...} records,
    oldest-first, skipping years with no reported value.
    """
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
