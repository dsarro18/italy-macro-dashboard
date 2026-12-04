# Automated cross-check (2026-12-04T22:37:37+00:00)

| Series | Check | Period | Dashboard | Independent source | Match |
|---|---|---|---|---|---|
| gdp | latest | 2026-Q3 | 0.1 | 0.1 | yes |
| gdp | historical | 2019-Q1 | 0.1 | 0.1 | yes |
| hicp | latest | 2026-11 | 5.6 | 5.6 | yes |
| hicp | historical | 2019-01 | 1 | 1 | yes |
| unemp | latest | 2026-10 | 6.5 | 6.5 | yes |
| unemp | historical | 2019-01 | 10.3 | 10.3 | yes |
| ip | latest | 2026-09 | 94.1 | 94.1 | yes |
| ip | historical | 2019-01 | 100.9 | 100.9 | yes |
| esi | latest | 2026-11 | 96.8 | 96.8 | yes |
| esi | historical | 2019-01 | 101.9 | 101.9 | yes |
| spread | latest | 2026-10 | 126.4 | 126.4 | yes |
| spread | historical | 2019-01 | 264 | 264 | yes |
| eurusd | latest | 2026-12-04 | 1.0801 | 1.0801 | yes |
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
