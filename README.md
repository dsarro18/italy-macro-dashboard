# Italy Macro Monitor

**Live:** https://dsarro18.github.io/italy-macro-dashboard/ · refreshed twice every weekday by GitHub Actions

A self-refreshing dashboard of eight Italian macro indicators, with a forecasting layer that is refit
every time new data are released.

**Question:** Is Italy sliding into stagflation, and are new releases surprising a statistical baseline?

| # | Indicator | Frequency | Source |
|---|---|---|---|
| 1 | Real GDP growth, % q/q (SCA) | Quarterly | ISTAT via Eurostat `namq_10_gdp` |
| 2 | HICP inflation, % y/y | Monthly | ISTAT via Eurostat `prc_hicp_minr` |
| 3 | Unemployment rate, % (SA) | Monthly | ISTAT via Eurostat `une_rt_m` |
| 4 | Industrial production, 2021=100 (SCA) | Monthly | ISTAT via Eurostat `sts_inpr_m` |
| 5 | Economic Sentiment Indicator, LTA=100 | Monthly | European Commission via Eurostat `ei_bssi_m_r2` |
| 6 | BTP–Bund 10y spread, bp | Monthly | ECB `IRS` (Banca d'Italia, Bundesbank) |
| 7 | EUR/USD, USD per 1 EUR | Daily | ECB `EXR` reference rate |
| 8 | Government debt, % of GDP | Quarterly | Eurostat `gov_10q_ggdebt` |

Sample period: January 2010 to the latest release.

## Run it

```bash
pip install -r requirements.txt
python refresh.py   # fetch -> validate -> save data/ -> refit models -> render docs/index.html
python verify.py    # cross-check every series against an independent endpoint
```

Open `docs/index.html` in a browser. Everything is embedded, so it works offline.

## Automate it (GitHub Actions + Pages)

1. Push this folder to a GitHub repository.
2. Settings → Pages → Deploy from branch → `main` / `/docs`.
3. Settings → Actions → General → Workflow permissions → **Read and write**.
4. Actions → *Refresh Italy dashboard* → **Run workflow** to test it once.

`.github/workflows/refresh.yml` then runs twice each weekday (10:20 and 15:20 UTC), after Eurostat's
11:00 CET release window and the ECB's ~14:10 CET reference rates. Each run commits the new data, logs
and page.

## Forecasting layer (`pipeline/models.py`)

- **GDP nowcast:** an OLS bridge equation linking GDP q/q growth to the sentiment index (level and
  change) and lagged growth, estimated without the COVID quarters. Sentiment comes out about two months
  before GDP, so it nowcasts the quarter GDP hasn't reported yet.
- **ARIMA** for inflation, unemployment and the spread, 6 months ahead, with 80% intervals. The
  differencing order is chosen by an ADF test and the lag order by AIC.
- **Scoring:** an expanding-window one-step backtest against a no-change forecast. Each new release is
  compared with the model's prior forecast (a z-score "surprise"). `data/forecast_log.csv` keeps every
  forecast ever made, so forecasts can be scored in real time.

## Files

```
refresh.py, verify.py        entry points
pipeline/series.py           indicator catalogue (units, frequency, source, transformations)
pipeline/fetch.py            Eurostat / ECB API clients
pipeline/models.py           nowcast, ARIMA, backtests, surprises
pipeline/render.py, template.html   dashboard
data/                        CSVs, meta.json, forecasts.json, refresh_log.csv, forecast_log.csv, verification.*
docs/index.html              the published dashboard
PROMPT.md, VERIFICATION.md   submission documents
```
