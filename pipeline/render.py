"""Render one self-contained HTML dashboard (data embedded) from the latest refresh."""
import json
import os

import pandas as pd

from .series import SERIES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def plabel(p):
    if "-Q" in p:
        return f"Q{p[-1]} {p[:4]}"
    parts = p.split("-")
    if len(parts) == 2:
        return f"{MON[int(parts[1]) - 1]} {parts[0]}"
    return f"{int(parts[2])} {MON[int(parts[1]) - 1]} {parts[0]}"


def headline(data, fc):
    g = data["gdp"]
    h = data["hicp"]
    gv, q = g.iloc[-1], plabel(g.index[-1])
    phrase = "stalled" if abs(gv) < 0.05 else (f"grew {gv:.1f}%" if gv > 0 else f"shrank {abs(gv):.1f}%")
    verb = "climbed" if h.iloc[-1] > h.iloc[-2] else ("eased" if h.iloc[-1] < h.iloc[-2] else "held")
    title = f"Italy’s economy {phrase} in {q} as inflation {verb} to {h.iloc[-1]:.1f}%"
    sub = ""
    if "gdp" in fc:
        f = fc["gdp"]["forecast"][0]
        sub = (f"The sentiment-based nowcast puts {plabel(f['period'])} growth at {f['point']:+.1f}% "
               f"(80% range {f['lo']:+.1f}% to {f['hi']:+.1f}%), based on {f['note']}.")
    return title, sub


def build(data, meta, fc, out_path):
    series = []
    for spec in SERIES:
        sid = spec["id"]
        if sid not in data:
            continue
        s = data[sid]
        m = meta["series"].get(sid, {})
        series.append({
            "id": sid, "title": spec["title"], "unit": spec["unit"], "freq": spec["freq"],
            "transform": spec["transform"], "source": spec["source"], "url": spec["source_url"],
            "dec": spec["decimals"], "latest": s.index[-1], "latestLabel": plabel(s.index[-1]),
            "stale": bool(m.get("stale")), "sourceUpdated": m.get("source_updated"),
            "p": list(s.index), "v": [round(float(x), 4) for x in s.values],
        })
    logp = os.path.join(ROOT, "data", "refresh_log.csv")
    log = pd.read_csv(logp).fillna("").tail(24).to_dict("records") if os.path.exists(logp) else []
    title, sub = headline(data, fc)
    payload = {"series": series, "meta": {k: v for k, v in meta.items() if k != "series"},
               "fc": fc, "log": log, "title": title, "sub": sub}
    js = json.dumps(payload, default=str, separators=(",", ":")).replace("</", "<\\/")
    tpl = open(os.path.join(os.path.dirname(__file__), "template.html"), encoding="utf-8").read()
    html = tpl.replace("__TITLE__", title.replace("&", "&amp;").replace("<", "&lt;")).replace("__DATA__", js)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    open(out_path, "w", encoding="utf-8").write(html)
