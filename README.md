# Remittance dependence in Nepal

How much does Nepal actually depend on remittances compared to its neighbors?
I pulled World Bank numbers for Nepal, Bangladesh, India, the Philippines, and
Sri Lanka and lined them all up on one measure: personal remittances received
as a % of GDP.

Nepal's 2025 number in the saved snapshot is 32.3%. Philippines is at 8.5%,
Sri Lanka 7.6%, Bangladesh 7.4%, India 3.9%. So Nepal is roughly 4.4x
Bangladesh and 8.4x India on this measure. Worth saying clearly: these are
ratios against GDP, not a share of what the country actually produces.

There's also a slider in the dashboard for "what if remittances dropped 25%" —
a 25% fall works out to about 8.08 points of GDP in lost income if you hold
GDP itself fixed. That's an exposure number, not a forecast that GDP would
actually fall by that much.

## Running the dashboard

```bash
python3 -m src.build_dashboard
python3 -m http.server 4173 --directory web
# http://localhost:4173
```

Charts, a year-by-year comparison table, and the shock slider, all plain
HTML/CSS/JS, no frontend framework. It reads from the committed snapshot so it
works offline and doesn't depend on the World Bank API being up when someone
opens the page. Snapshot was pulled 28 Dec 2026, 06:58 UTC; latest year both
sides have data for is 2025. Not a live feed — the page says so.

## Refreshing the data

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --shock 25
python -m pytest
```

Fetches the series (handles the API's pagination), prints the comparison and
shock scenario, saves a dated CSV under `data/`. Needs network access. After
fetching, run `python -m src.build_dashboard` again and redeploy whatever
changed under `web/`. Old snapshot lying around? Point at it with
`--snapshot path/to/snapshot.csv`.

## Deploying

`vercel.json` is set up to serve the prebuilt `web/` folder directly — import
the repo, pick "Other" as the framework, leave the build command blank, output
directory `web`. No Python, no API key, no database needed to serve it.

## Where the numbers come from, and their limits

Source: [World Bank — personal remittances received (% of GDP)](https://data.worldbank.org/indicator/BX.TRF.PWKR.DT.GD.ZS),
indicator `BX.TRF.PWKR.DT.GD.ZS`. The committed CSV is exactly what the API
returned; the downloadable CSV on the dashboard is a copy of that file, nothing
recalculated.

These five countries aren't really comparable in any deep sense — different
economies, different migration patterns, different reasons people leave. This
is a side-by-side, not a matched study, and I'm not pretending otherwise.

The shock scenario only scales remittance inflows and holds GDP fixed. It says
nothing about what would happen to consumption, imports, the exchange rate, or
actual household welfare if remittances really dropped. Annual figures also
flatten a lot of household-level variation, and the World Bank revises these
numbers sometimes. The test suite checks the parsing, the pagination, the
scenario math, and that the dashboard's export matches the saved CSV — it
doesn't go back and audit whether the World Bank's own numbers are right.
