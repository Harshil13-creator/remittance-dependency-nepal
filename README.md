# Remittance Dependency: Nepal vs. Peer Labor-Exporting Economies

Nepal's economy runs on remittances way more than people usually realize when they compare it
to other countries that send a lot of workers abroad. In 2025, personal remittances equaled
32.3% of Nepal's GDP, versus 8.5% for the Philippines, 7.4% for Bangladesh, 7.6% for Sri Lanka,
and 3.9% for India. That's not a small gap, it's roughly 3-4x. If inflows dropped 25% (not a
crazy scenario if Gulf hiring slows down), that's about 8 percentage points of GDP-equivalent
income gone directly.

## Why I built this

Everyone cites "Nepal depends on remittances" but I hadn't seen it actually benchmarked against
comparable countries using one consistent data source. This pulls the real World Bank series for
Nepal and a few other major labor-exporting economies, compares them, and runs a basic scenario
for what a realistic shock would mean.

## Data

[World Bank Open Data API](https://api.worldbank.org/v2/country/NPL/indicator/BX.TRF.PWKR.DT.GD.ZS),
indicator `BX.TRF.PWKR.DT.GD.ZS` (personal remittances received, % of GDP), no key needed. Every
run saves a timestamped CSV of whatever the API actually returned to `data/`, so every number
here traces back to a real API call, not something typed in by hand.

Philippines, Bangladesh, Sri Lanka, and India were picked because they're the closest real
comparisons (big diaspora workforces sending money home), not a random list.

## Running it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.main                  # default: 20% shock
python -m src.main --shock 25       # or pick your own shock size
python -m pytest                    # 11 tests, API parsing (mocked) + the scenario math
```

## Limits

- This is annual data, not monthly. NRB publishes monthly macro bulletins but their site was
  returning a 503 when I checked, so I haven't actually confirmed it's a usable structured
  source yet. That's a separate thing to follow up on, not something I've folded in here.
- The shock scenario is first-order only. It tells you how much income disappears directly, not
  what happens to GDP growth next year. It doesn't account for reduced spending dragging the
  economy down further, exchange rate effects, any of that.
- GDP and remittance figures for all five countries come from World Bank's own aggregation of
  IMF Balance of Payments and national accounts data, so any error in those source numbers
  carries through here too.
