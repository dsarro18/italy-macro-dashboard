"""Independent verification: re-pull observations from each series through a SECOND channel
and compare with what the dashboard stored.

  Eurostat series  -> Eurostat SDMX 2.1 REST endpoint (SDMX-CSV), not the JSON-stat API used by refresh
  BTP-Bund spread  -> Eurostat's copy of the convergence yields (irt_lt_mcby_m), not the ECB API
  EUR/USD          -> ECB's official reference-rate file eurofxref-hist.zip, not the ECB data API

Checks the latest observation and one historical observation (Jan 2019 / 2019-Q1 / 2 Jan 2019).
Writes data/verification.json and data/verification.md.  Run after refresh.py.
"""
import datetime as dt
import io
import json
import os
import urllib.request
import zipfile

import pandas as pd

from pipeline.fetch import UA, _get
from pipeline.series import SERIES

ROOT = os.path.dirname(os.path.abspath(__file__))
SDMX = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
TOL = {"spread": 0.6, "eurusd": 1e-6}  # spread: source rounds yields to 3 decimals


def stored(sid):
    return pd.read_csv(os.path.join(ROOT, "data", f"{sid}.csv"), index_col=0, dtype={0: str}).iloc[:, 0]


def sdmx_series(dataset, params):
    # dimension order = JSON-stat id order; ask the API once for it
    js = json.loads(_get(f"https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset}?"
                         + "&".join(f"{k}={v}" for k, v in params.items()) + "&lastTimePeriod=1"))
    key = ".".join(list(js["dimension"][d]["category"]["index"])[0] for d in js["id"] if d != "time")
    url = f"{SDMX}/{dataset}/{key}?format=SDMX-CSV&startPeriod=2019"
    df = pd.read_csv(io.StringIO(_get(url)))
    return pd.Series(df["OBS_VALUE"].values, index=df["TIME_PERIOD"].astype(str)).dropna(), url


def ecb_refrate():
    url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]))
    return pd.Series(df["USD"].values, index=df["Date"].astype(str)).dropna(), url


def main():
    rows = []
    for spec in SERIES:
        sid = spec["id"]
        mine = stored(sid)
        kind, flow, p = spec["fetch"]
        if kind == "eurostat":
            other, url = sdmx_series(flow, p)
        elif sid == "spread":
            it, url = sdmx_series("irt_lt_mcby_m", {"geo": "IT"})
            de, _ = sdmx_series("irt_lt_mcby_m", {"geo": "DE"})
            other = ((it - de) * 100).dropna()
            url += " (IT minus DE)"
        else:
            other, url = ecb_refrate()
        hist = {"Q": "2019-Q1", "M": "2019-01", "D": "2019-01-02"}[
            "Q" if "-Q" in mine.index[-1] else ("D" if len(mine.index[-1]) == 10 else "M")]
        for label, period in (("latest", mine.index[-1]), ("historical", hist)):
            a = float(mine.get(period, float("nan")))
            b = float(other.get(period, float("nan")))
            ok = abs(a - b) <= TOL.get(sid, 1e-9)
            rows.append({"series": sid, "check": label, "period": period, "dashboard": a,
                         "independent_source": b, "match": bool(ok), "check_url": url})
    stamp = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    json.dump({"checked_at": stamp, "rows": rows}, open(os.path.join(ROOT, "data", "verification.json"), "w"), indent=2)
    md = [f"# Automated cross-check ({stamp})", "",
          "| Series | Check | Period | Dashboard | Independent source | Match |", "|---|---|---|---|---|---|"]
    md += [f"| {r['series']} | {r['check']} | {r['period']} | {r['dashboard']:g} | {r['independent_source']:g} | "
           f"{'yes' if r['match'] else '**NO**'} |" for r in rows]
    md += ["", "Independent endpoints used:", ""] + sorted({f"- `{r['check_url']}`" for r in rows})
    open(os.path.join(ROOT, "data", "verification.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:len(rows) + 4]))
    bad = [r for r in rows if not r["match"]]
    print(f"\n{len(rows) - len(bad)}/{len(rows)} checks passed")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
