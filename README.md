# Remittance Dependency: Nepal vs. Peer Labor-Exporting Economies

**Finding:** Nepal's economy depends on remittances at roughly 3–4x the rate of its closest
peers. In 2025, personal remittances equaled **32.3% of Nepal's GDP** — versus 8.5% for the
Philippines, 7.4% for Bangladesh, 7.6% for Sri Lanka, and 3.9% for India (World Bank data).
A 25% drop in remittance inflows (a plausible scenario under a Gulf labor-market slowdown)
would directly remove about **8 percentage points of GDP-equivalent income** — larger than
most countries' entire annual GDP growth rate.

## Why this matters

Nepal's remittance dependency is widely cited in news coverage, but rarely benchmarked
against comparable economies with the same real data source side by side. This project pulls
the actual World Bank series for Nepal and four other major labor-exporting economies, runs
the comparison, and models what a realistic shock (e.g. reduced Gulf hiring, a regional labor
market downturn) would mean in GDP-share terms.

## Data source

[World Bank Open Data API](https://api.worldbank.org/v2/country/NPL/indicator/BX.TRF.PWKR.DT.GD.ZS) —
indicator `BX.TRF.PWKR.DT.GD.ZS` ("Personal remittances, received, % of GDP"), no API key
required. Every run saves a timestamped CSV snapshot of exactly what the API returned to
`data/`, so every number here is traceable back to its source call.

Peer countries (Philippines, Bangladesh, Sri Lanka, India) were chosen because they are
genuinely comparable cases — large diaspora workforces remitting to a home economy — not an
arbitrary comparison set.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.main                  # default: models a 20% inflow shock
python -m src.main --shock 25       # model a different shock size
python -m pytest                    # 11 tests — API parsing (mocked) + scenario math
```

## Scope and limits

- This indicator is **annual**, not monthly — for finer-grained recent trends, Nepal Rastra
  Bank publishes monthly macroeconomic bulletins, but as of this writing their site was
  returning HTTP 503 and hadn't been verified as a structured, scrapable source. That's a
  clearly separate follow-up, not folded into this analysis until confirmed.
- The shock scenario is a **first-order estimate**: it answers "how many GDP-percentage-points
  of direct income disappear", not "what happens to GDP growth next year" — it doesn't model
  second-round effects like reduced consumption spending further depressing output, or
  exchange-rate effects.
- All five countries' underlying data uses current-US$ GDP and remittance figures as reported
  by World Bank's own source aggregation (IMF Balance of Payments and national accounts data).
