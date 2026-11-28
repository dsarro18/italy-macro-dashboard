"""Indicator catalogue: one entry per dashboard series.

Every series comes from a primary/official source via its public API:
  - Eurostat dissemination API (JSON-stat 2.0) - republishes ISTAT / EC data unchanged
  - ECB Data Portal API (SDMX CSV)
"""

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
ECB = "https://data-api.ecb.europa.eu/service/data"
START = "2010"  # sample: covers 2011-12 sovereign crisis, COVID, 2022 energy shock, today

SERIES = [
    {
        "id": "gdp",
        "title": "Real GDP growth",
        "unit": "% change on previous quarter",
        "freq": "Quarterly",
        "transform": "Chain-linked volumes, seasonally and calendar adjusted (SCA); "
                     "growth rate published by the source (not computed here).",
        "source": "ISTAT quarterly national accounts, via Eurostat (namq_10_gdp)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/namq_10_gdp/default/table",
        "fetch": ("eurostat", "namq_10_gdp",
                  {"geo": "IT", "unit": "CLV_PCH_PRE", "s_adj": "SCA", "na_item": "B1GQ"}),
        "decimals": 1,
    },
    {
        "id": "hicp",
        "title": "HICP inflation",
        "unit": "% change on same month a year earlier",
        "freq": "Monthly",
        "transform": "Annual rate of change of the all-items HICP (ECOICOP ver.2, from 2026 "
                     "Eurostat's official classification; history back-cast by Eurostat).",
        "source": "ISTAT, via Eurostat (prc_hicp_minr)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table",
        "fetch": ("eurostat", "prc_hicp_minr",
                  {"geo": "IT", "unit": "RCH_A", "coicop18": "TOTAL"}),
        "decimals": 1,
    },
    {
        "id": "unemp",
        "title": "Unemployment rate",
        "unit": "% of labour force, ages 15-74",
        "freq": "Monthly",
        "transform": "Seasonally adjusted; level as published.",
        "source": "ISTAT labour force survey, via Eurostat (une_rt_m)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/une_rt_m/default/table",
        "fetch": ("eurostat", "une_rt_m",
                  {"geo": "IT", "s_adj": "SA", "age": "TOTAL", "sex": "T", "unit": "PC_ACT"}),
        "decimals": 1,
    },
    {
        "id": "ip",
        "title": "Industrial production",
        "unit": "Index, 2021 = 100",
        "freq": "Monthly",
        "transform": "Volume index for mining, manufacturing and energy (NACE B-D), seasonally and "
                     "calendar adjusted. Base year 2021 = 100 as published; tooltip adds the "
                     "year-on-year % change computed here as 100*(I_t / I_t-12 - 1).",
        "source": "ISTAT, via Eurostat (sts_inpr_m)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/sts_inpr_m/default/table",
        "fetch": ("eurostat", "sts_inpr_m",
                  {"geo": "IT", "s_adj": "SCA", "nace_r2": "B-D", "unit": "I21"}),
        "decimals": 1,
    },
    {
        "id": "esi",
        "title": "Economic sentiment",
        "unit": "Index, long-term average = 100",
        "freq": "Monthly",
        "transform": "Composite of industry, services, consumer, retail and construction "
                     "confidence surveys, seasonally adjusted; scaled by the source so the long-run "
                     "mean is 100 and std. dev. is 10.",
        "source": "European Commission (DG ECFIN) business and consumer surveys, via Eurostat (ei_bssi_m_r2)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/ei_bssi_m_r2/default/table",
        "fetch": ("eurostat", "ei_bssi_m_r2",
                  {"geo": "IT", "indic": "BS-ESI-I", "s_adj": "SA"}),
        "decimals": 1,
    },
    {
        "id": "spread",
        "title": "BTP-Bund 10-year spread",
        "unit": "Basis points",
        "freq": "Monthly (average of daily yields)",
        "transform": "Computed here: 100 x (Italy 10y yield - Germany 10y yield). Both are the "
                     "EMU convergence-criterion benchmark government bond yields, % p.a.",
        "source": "ECB long-term interest rate statistics (IRS), supplied by Banca d'Italia and Bundesbank",
        "source_url": "https://data.ecb.europa.eu/data/datasets/IRS",
        "fetch": ("ecb_spread", "IRS", {"a": "M.IT.L.L40.CI.0000.EUR.N.Z",
                                       "b": "M.DE.L.L40.CI.0000.EUR.N.Z"}),
        "decimals": 0,
    },
    {
        "id": "eurusd",
        "title": "Euro exchange rate",
        "unit": "US dollars per 1 euro (EUR/USD)",
        "freq": "Daily (TARGET business days)",
        "transform": "ECB euro foreign exchange reference rate, set around 14:10 CET. "
                     "Quotation: USD per EUR, so a rise means the euro appreciates.",
        "source": "European Central Bank (EXR)",
        "source_url": "https://data.ecb.europa.eu/data/datasets/EXR",
        "fetch": ("ecb", "EXR", {"key": "D.USD.EUR.SP00.A"}),
        "decimals": 4,
    },
    {
        "id": "debt",
        "title": "Government debt",
        "unit": "% of GDP",
        "freq": "Quarterly",
        "transform": "General government consolidated gross debt (Maastricht definition), "
                     "end of quarter, ratio to GDP of the last four quarters.",
        "source": "Banca d'Italia / ISTAT, via Eurostat (gov_10q_ggdebt)",
        "source_url": "https://ec.europa.eu/eurostat/databrowser/view/gov_10q_ggdebt/default/table",
        "fetch": ("eurostat", "gov_10q_ggdebt",
                  {"geo": "IT", "unit": "PC_GDP", "sector": "S13", "na_item": "GD"}),
        "decimals": 1,
    },
]
