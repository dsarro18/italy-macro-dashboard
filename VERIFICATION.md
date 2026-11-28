# Evidence of verification and refresh

Italy Macro Monitor. All checks below were produced by the pipeline (`verify.py`, `refresh.py`) on 28 Nov 2026, apart from section 2, where I compared values by hand with the producers' press releases.

## 1. Automated cross-check (2026-11-28T21:18:44+00:00)

| Series | Check | Period | Dashboard | Independent source | Match |
|---|---|---|---|---|---|
| gdp | latest | 2026-Q3 | 0 | 0 | yes |
| gdp | historical | 2019-Q1 | 0.1 | 0.1 | yes |
| hicp | latest | 2026-10 | 5.6 | 5.6 | yes |
| hicp | historical | 2019-01 | 1 | 1 | yes |
| unemp | latest | 2026-09 | 6.3 | 6.3 | yes |
| unemp | historical | 2019-01 | 10.3 | 10.3 | yes |
| ip | latest | 2026-09 | 94.1 | 94.1 | yes |
| ip | historical | 2019-01 | 100.9 | 100.9 | yes |
| esi | latest | 2026-11 | 96.8 | 96.8 | yes |
| esi | historical | 2019-01 | 101.9 | 101.9 | yes |
| spread | latest | 2026-10 | 126.4 | 126.4 | yes |
| spread | historical | 2019-01 | 264 | 264 | yes |
| eurusd | latest | 2026-11-27 | 1.0957 | 1.0957 | yes |
| eurusd | historical | 2019-01-02 | 1.1397 | 1.1397 | yes |
| debt | latest | 2026-Q2 | 139.9 | 139.9 | yes |
| debt | historical | 2019-Q1 | 136.1 | 136.1 | yes |

Independent endpoints used:

- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/ei_bssi_m_r2/M.BS-ESI-I.SA.IT?format=SDMX-CSV&startPeriod=2019`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/gov_10q_ggdebt/Q.GD.S13.PC_GDP.IT?format=SDMX-CSV&startPeriod=2019`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/irt_lt_mcby_m/M.MCBY.IT?format=SDMX-CSV&startPeriod=2019 (IT minus DE)`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/namq_10_gdp/Q.CLV_PCH_PRE.SCA.B1GQ.IT?format=SDMX-CSV&startPeriod=2019`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/prc_hicp_minr/M.RCH_A.TOTAL.IT?format=SDMX-CSV&startPeriod=2019`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_inpr_m/M.PRD.B-D.SCA.I21.IT?format=SDMX-CSV&startPeriod=2019`
- `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/une_rt_m/M.SA.TOTAL.PC_ACT.T.IT?format=SDMX-CSV&startPeriod=2019`
- `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip`

How it works: `refresh.py` downloads every series from the Eurostat JSON-stat API or the ECB Data Portal API. `verify.py` downloads the same observations again through a **different publication channel** and requires an exact match. It checks the latest observation and one historical observation (January 2019, 2019-Q1 or 2 January 2019) for each series:

- Eurostat series → Eurostat SDMX 2.1 REST endpoint (SDMX-CSV format)
- BTP–Bund spread (ECB IRS) → Eurostat's separate copy of the convergence yields, `irt_lt_mcby_m` (tolerance 0.6 bp, because yields are rounded to 3 decimals)
- EUR/USD (ECB data API) → ECB's official reference-rate file `eurofxref-hist.zip`

## 2. Manual check against the original producers' press releases

| Series | Period | Dashboard | Original source | Source value | Match |
|---|---|---|---|---|---|
| Real GDP growth | Q3 2026 | 0.0% q/q | ISTAT, *Stima preliminare del Pil – III trimestre 2026* (30 Oct 2026), istat.it/comunicato-stampa/stima-preliminare-del-pil-iii-trimestre-2026/ | unchanged on previous quarter ("sostanziale stazionarietà") | yes |
| HICP inflation | Oct 2026 | 5.6% y/y | ISTAT, *Prezzi al consumo – dati definitivi, ottobre 2026* (17 Nov 2026) | IPCA +5.6% y/y, +1.2% m/m | yes |
| Unemployment rate | Sep 2026 | 6.3% | ISTAT, *Occupati e disoccupati – settembre 2026* (29 Oct 2026) | 6.3%, stable | yes |
| Industrial production | Sep 2026 | 94.1 (+1.2% m/m vs 93.0) | ISTAT, *Produzione industriale – settembre 2026* (11 Nov 2026) | +1.2% m/m | yes |
| Economic sentiment | Nov 2026 | 96.8 (−3.1 pts vs Oct) | European Commission business and consumer survey results (27 Nov 2026) | Italy −3.1 pts | yes |
| BTP–Bund spread | Oct 2026 | 126.4 bp | ECB long-term interest rate statistics (IRS), the original publisher | IT 4.680% − DE 3.416% | yes |
| EUR/USD | 27 Nov 2026 | 1.0957 | ECB euro reference rates (eurofxref-hist.zip) | 1.0957 | yes |
| Government debt | Q2 2026 | 139.9% | Eurostat quarterly government debt release (21 Oct 2026) | 139.9% | yes |

Note: ISTAT's headline national CPI (NIC) for October was 5.5%. The dashboard uses the **harmonised** index (HICP/IPCA, 5.6%) because it is comparable across the euro area and is what the ECB targets.

## 3. Successful refresh log

Two consecutive refreshes. Every series returned `ok`. "New obs" is 0 on the second run because no source published new data between the runs. That counts as a successful refresh: the pipeline fetched, validated, refit the models and rebuilt the page. "Last successful refresh" on the dashboard updates on every run, independently of each series' latest observation date.

| Run (UTC) | Series | Status | Latest period | Latest value | Obs | New obs | Revised |
|---|---|---|---|---|---|---|---|
| 2026-11-28T21:16:54+00:00 | gdp | ok | 2026-Q3 | 0.0 | 67 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | hicp | ok | 2026-10 | 5.6 | 202 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | unemp | ok | 2026-09 | 6.3 | 201 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | ip | ok | 2026-09 | 94.1 | 201 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | esi | ok | 2026-11 | 96.8 | 202 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | spread | ok | 2026-10 | 126.4 | 202 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | eurusd | ok | 2026-11-27 | 1.0957 | 4330 | 0 | 0 |
| 2026-11-28T21:16:54+00:00 | debt | ok | 2026-Q2 | 139.9 | 66 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | gdp | ok | 2026-Q3 | 0.0 | 67 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | hicp | ok | 2026-10 | 5.6 | 202 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | unemp | ok | 2026-09 | 6.3 | 201 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | ip | ok | 2026-09 | 94.1 | 201 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | esi | ok | 2026-11 | 96.8 | 202 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | spread | ok | 2026-10 | 126.4 | 202 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | eurusd | ok | 2026-11-27 | 1.0957 | 4330 | 0 | 0 |
| 2026-11-28T21:18:29+00:00 | debt | ok | 2026-Q2 | 139.9 | 66 | 0 | 0 |

Console output:

```
refresh success at 2026-11-28T21:17:03+00:00 (9s); failed=[]
refresh success at 2026-11-28T21:18:36+00:00 (7s); failed=[]
16/16 checks passed
```

## 4. Safeguards built into each refresh

- Retries with backoff on network errors or empty responses.
- Sanity ranges per series (e.g. unemployment 2–20%). An out-of-range pull is rejected, not plotted.
- If a series fails, its last good copy is kept and marked **stale** on the dashboard. "Last successful refresh" only advances when all eight series succeed.
- Revisions are counted: the log records how many earlier values each source changed since the last run.

## 5. Automated refresh on the schedule host (GitHub Actions)

The same pipeline runs unattended in `dsarro18/italy-macro-dashboard` (`.github/workflows/refresh.yml`, weekdays at 10:20 and 15:20 UTC). The first run, started manually at 21:25 UTC on 28 Nov 2026, finished in 50 s. All eight series returned `ok`, `verify.py` passed 16/16 checks, and the run committed `Scheduled refresh 2026-11-28 21:25 UTC`. GitHub Pages then redeployed the live dashboard, which now shows "Last successful refresh: 28 Nov 2026, 21:25 UTC".

| Run (UTC) | Series | Status | Latest period | Latest value | New obs |
|---|---|---|---|---|---|
| 2026-11-28T21:25:19+00:00 | gdp | ok | 2026-Q3 | 0.0 | 0 |
| 2026-11-28T21:25:19+00:00 | hicp | ok | 2026-10 | 5.6 | 0 |
| 2026-11-28T21:25:19+00:00 | unemp | ok | 2026-09 | 6.3 | 0 |
| 2026-11-28T21:25:19+00:00 | ip | ok | 2026-09 | 94.1 | 0 |
| 2026-11-28T21:25:19+00:00 | esi | ok | 2026-11 | 96.8 | 0 |
| 2026-11-28T21:25:19+00:00 | spread | ok | 2026-10 | 126.4 | 0 |
| 2026-11-28T21:25:19+00:00 | eurusd | ok | 2026-11-27 | 1.0957 | 0 |
| 2026-11-28T21:25:19+00:00 | debt | ok | 2026-Q2 | 139.9 | 0 |

Screenshots: `evidence/github-actions-run.jpg` (workflow run list) and `evidence/live-dashboard.jpg` (live page after the run).

- Live dashboard: https://dsarro18.github.io/italy-macro-dashboard/
- Run history: https://github.com/dsarro18/italy-macro-dashboard/actions
