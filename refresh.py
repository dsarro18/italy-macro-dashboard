"""One refresh cycle: fetch -> validate -> save -> refit models -> log forecasts -> render.

Run:  python refresh.py            (writes data/, docs/index.html, appends data/refresh_log.csv)
"""
import datetime as dt
import json
import os
import sys
import traceback

import pandas as pd

from pipeline import fetch, models, render
from pipeline.series import SERIES

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

# sanity ranges: anything outside is treated as a bad pull, not as news
RANGES = {"gdp": (-20, 20), "hicp": (-5, 20), "unemp": (2, 20), "ip": (40, 160), "esi": (50, 130),
          "spread": (-50, 700), "eurusd": (0.8, 1.7), "debt": (90, 200)}


def now_utc():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def main():
    started = now_utc()
    meta_path = os.path.join(DATA, "meta.json")
    prev_meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    data, meta, log_rows, errors = {}, {}, [], []

    for spec in SERIES:
        sid = spec["id"]
        csv = os.path.join(DATA, f"{sid}.csv")
        old = pd.read_csv(csv, index_col=0, dtype={0: str}).iloc[:, 0] if os.path.exists(csv) else None
        try:
            s, updated, url = fetch.fetch(spec)
            lo, hi = RANGES[sid]
            if len(s) < 20:
                raise ValueError(f"only {len(s)} observations")
            if not s.between(lo, hi).all():
                raise ValueError(f"values outside sanity range {lo}-{hi}")
            new_obs = 0 if old is None else len(set(s.index) - set(old.index))
            revised = 0 if old is None else int(
                ((s.reindex(old.index) - old).abs() > 1e-9).sum())
            s.rename(sid).to_csv(csv, index_label="period")
            data[sid] = s
            meta[sid] = {"latest_period": s.index[-1], "latest_value": float(s.iloc[-1]),
                         "n_obs": len(s), "source_updated": updated, "api_url": url,
                         "fetched_at": started.isoformat()}
            log_rows.append([started.isoformat(), sid, "ok", s.index[-1], s.iloc[-1], len(s), new_obs, revised, ""])
        except Exception as e:
            errors.append(sid)
            log_rows.append([started.isoformat(), sid, "FAILED", "", "", "", "", "", str(e)[:200]])
            if old is not None:  # keep last good copy so the dashboard still renders
                data[sid] = old.astype(float)
                meta[sid] = {**prev_meta.get("series", {}).get(sid, {}), "stale": True}
            print(f"[{sid}] FAILED: {e}", file=sys.stderr)

    status = "success" if not errors else ("partial" if data else "failed")
    fc = {}
    if status != "failed":
        try:
            fc = models.run_all(data)
        except Exception:
            traceback.print_exc()
            status = "partial"

    # real-time forecast record: every refresh appends what the model predicted, so future
    # releases can be scored against forecasts that genuinely pre-dated them.
    flog = os.path.join(DATA, "forecast_log.csv")
    rows = [[started.isoformat(), k, data[k].index[-1], f["period"], round(f["point"], 3),
             round(f["lo"], 3), round(f["hi"], 3)] for k, v in fc.items() for f in v["forecast"]]
    if rows:
        pd.DataFrame(rows, columns=["made_at", "series", "info_through", "target", "point", "lo", "hi"]).to_csv(
            flog, mode="a", header=not os.path.exists(flog), index=False)

    finished = now_utc()
    last_ok = finished.isoformat() if status == "success" else prev_meta.get("last_successful_refresh")
    out_meta = {"last_refresh_attempt": finished.isoformat(), "last_successful_refresh": last_ok,
                "status": status, "failed_series": errors, "series": meta}
    json.dump(out_meta, open(meta_path, "w"), indent=2, default=str)
    json.dump(fc, open(os.path.join(DATA, "forecasts.json"), "w"), indent=2, default=str)

    rlog = os.path.join(DATA, "refresh_log.csv")
    pd.DataFrame(log_rows, columns=["run_utc", "series", "status", "latest_period", "latest_value",
                                    "n_obs", "new_obs", "revised_obs", "error"]).to_csv(
        rlog, mode="a", header=not os.path.exists(rlog), index=False)

    render.build(data, out_meta, fc, os.path.join(ROOT, "docs", "index.html"))
    print(f"refresh {status} at {finished.isoformat()} ({(finished - started).seconds}s); failed={errors}")
    return 0 if status != "failed" else 1


if __name__ == "__main__":
    sys.exit(main())
