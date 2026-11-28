"""Download functions. Each returns (pandas.Series indexed by period string, source 'updated' stamp)."""
import io
import json
import time
import urllib.parse
import urllib.request

import pandas as pd

from .series import ECB, EUROSTAT, START

UA = {"User-Agent": "italy-macro-dashboard/1.0 (academic project)"}


def _get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read().decode("utf-8")
            if body.strip():
                return body
            last = RuntimeError("empty response")
        except Exception as e:  # network hiccup -> retry with backoff
            last = e
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"GET failed after {tries} tries: {url} ({last})")


def eurostat(dataset, params):
    since = START + ("-Q1" if dataset.startswith(("namq", "gov_10q")) else "-01")
    q = urllib.parse.urlencode({**params, "sinceTimePeriod": since})
    url = f"{EUROSTAT}/{dataset}?{q}"
    d = json.loads(_get(url))
    if "error" in d:
        raise RuntimeError(f"Eurostat error {d['error']}")
    # all non-time dimensions are pinned to one value, so value index == time index
    for dim in d["id"]:
        if dim != "time" and len(d["dimension"][dim]["category"]["index"]) != 1:
            raise RuntimeError(f"{dataset}: dimension {dim} not unique")
    tix = d["dimension"]["time"]["category"]["index"]
    vals = {p: d["value"].get(str(i)) for p, i in tix.items()}
    s = pd.Series(vals, dtype="float").dropna().sort_index()
    return s, d.get("updated"), url


def ecb(flow, key):
    url = f"{ECB}/{flow}/{key}?startPeriod={START}-01-01&format=csvdata"
    df = pd.read_csv(io.StringIO(_get(url)))
    s = pd.Series(df["OBS_VALUE"].values, index=df["TIME_PERIOD"].astype(str)).astype(float)
    return s.dropna().sort_index(), None, url


def fetch(spec):
    kind, flow, p = spec["fetch"]
    if kind == "eurostat":
        return eurostat(flow, p)
    if kind == "ecb":
        return ecb(flow, p["key"])
    if kind == "ecb_spread":
        a, _, ua = ecb(flow, p["a"])
        b, _, ub = ecb(flow, p["b"])
        s = ((a - b) * 100).dropna().round(1)
        return s, None, f"{ua} minus {ub}"
    raise ValueError(kind)
