"""Forecasting layer. Refit from scratch on every refresh, so new releases flow straight in.

1. GDP nowcast (bridge equation): quarterly real GDP growth regressed on the quarterly average
   of the Economic Sentiment Indicator (deviation from 100), its quarterly change and lagged GDP
   growth. The ESI is published ~2 months before the first GDP estimate, so it can nowcast the
   quarter GDP hasn't reported yet. COVID quarters (2020Q1-2021Q2) are excluded from estimation.
2. ARIMA(p,d,q) for inflation, unemployment and the BTP-Bund spread, 6 months ahead. d is set by an
   ADF test, p and q (0-2, 0-1) by AIC.
3. Honest scoring: every model gets a rolling, expanding-window one-step backtest against a naive
   "no change" forecast, and the latest release is compared with what the model expected
   one step before it came out (the release "surprise").
"""
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
Z80 = 1.2816
COVID = {f"{y}-Q{q}" for y, q in [(2020, 1), (2020, 2), (2020, 3), (2020, 4), (2021, 1), (2021, 2)]}


def _next_q(p):
    y, q = int(p[:4]), int(p[-1])
    return f"{y + (q == 4)}-Q{q % 4 + 1}"


def _next_m(p, k=1):
    return str(pd.Period(p, "M") + k)


def _rmse(e):
    e = np.asarray(e, float)
    return float(np.sqrt(np.mean(e ** 2)))


# ---------------------------------------------------------------- GDP bridge
def _esi_quarterly(esi):
    m = esi.copy()
    m.index = pd.PeriodIndex(m.index, freq="M")
    g = m.groupby(m.index.asfreq("Q"))
    out = pd.DataFrame({"esi": g.mean(), "n": g.size()})
    out.index = [f"{p.year}-Q{p.quarter}" for p in out.index]
    return out


def _design(gdp, esiq):
    df = pd.DataFrame({"y": gdp}).join(esiq, how="outer").sort_index()
    df["esi_dev"] = df["esi"] - 100
    df["d_esi"] = df["esi"].diff()
    df["y_lag"] = df["y"].shift(1)
    return df


def _fit_bridge(df, upto):
    train = df.loc[:upto].dropna(subset=["y", "esi_dev", "d_esi", "y_lag"])
    train = train[~train.index.isin(COVID) & ~train.index.isin([_next_q(c) for c in COVID])]
    X = sm.add_constant(train[["esi_dev", "d_esi", "y_lag"]])
    return sm.OLS(train["y"], X).fit()


def _predict_bridge(res, row):
    x = pd.DataFrame([[1.0, row["esi_dev"], row["d_esi"], row["y_lag"]]],
                     columns=["const", "esi_dev", "d_esi", "y_lag"])
    pr = res.get_prediction(x).summary_frame(alpha=0.2)
    return float(pr["mean"].iloc[0]), float(pr["obs_ci_lower"].iloc[0]), float(pr["obs_ci_upper"].iloc[0])


def gdp_nowcast(gdp, esi, n_back=12):
    esiq = _esi_quarterly(esi)
    df = _design(gdp, esiq)
    last = gdp.index[-1]
    target = _next_q(last)
    res = _fit_bridge(df, last)
    row = df.loc[target].copy()
    row["y_lag"] = gdp.iloc[-1]
    point, lo, hi = _predict_bridge(res, row)

    # backtest: for each of the last n quarters, fit on data through t-1, predict t
    bt = []
    for t in gdp.index[-n_back:]:
        prev = gdp.index[gdp.index.get_loc(t) - 1]
        r = _fit_bridge(df, prev)
        p, l, h = _predict_bridge(r, df.loc[t])
        bt.append({"period": t, "actual": float(gdp[t]), "forecast": p, "lo": l, "hi": h,
                   "naive": float(gdp[prev])})
    btdf = pd.DataFrame(bt)
    return {
        "model": "Bridge OLS: GDP q/q ~ const + (ESI-100) + dESI + GDP(t-1); 2010-; COVID quarters excluded",
        "coefs": {k: round(float(v), 4) for k, v in res.params.items()},
        "r2": round(float(res.rsquared), 3), "nobs": int(res.nobs),
        "forecast": [{"period": target, "point": point, "lo": lo, "hi": hi,
                      "note": f"{int(esiq.loc[target, 'n']) if target in esiq.index else 0} of 3 months of sentiment data"}],
        "backtest": btdf.to_dict("records"),
        "rmse_model": _rmse(btdf.actual - btdf.forecast),
        "rmse_naive": _rmse(btdf.actual - btdf.naive),
        "surprise": _surprise(bt[-1]),
    }


# ---------------------------------------------------------------- ARIMA
def _choose_order(y):
    d = 0 if adfuller(y.values, autolag="AIC")[1] < 0.05 else 1
    best = None
    for p in range(3):
        for q in range(2):
            if p == q == 0:
                continue
            try:
                r = ARIMA(y.values, order=(p, d, q), trend="c" if d == 0 else "n").fit()
                if best is None or r.aic < best[0]:
                    best = (r.aic, (p, d, q))
            except Exception:
                pass
    return best[1]


def arima_forecast(s, horizon=6, n_back=24):
    y = s.copy()
    order = _choose_order(y)
    trend = "c" if order[1] == 0 else "n"
    res = ARIMA(y.values, order=order, trend=trend).fit()
    fc = res.get_forecast(horizon)
    mean, ci = fc.predicted_mean, fc.conf_int(alpha=0.2)
    fcs = [{"period": _next_m(y.index[-1], k + 1), "point": float(mean[k]),
            "lo": float(ci[k, 0]), "hi": float(ci[k, 1])} for k in range(horizon)]

    bt = []
    for i in range(len(y) - n_back, len(y)):
        r = ARIMA(y.values[:i], order=order, trend=trend).fit()
        f = r.get_forecast(1)
        lo, hi = f.conf_int(alpha=0.2)[0]
        bt.append({"period": y.index[i], "actual": float(y.iloc[i]), "forecast": float(f.predicted_mean[0]),
                   "lo": float(lo), "hi": float(hi), "naive": float(y.iloc[i - 1])})
    btdf = pd.DataFrame(bt)
    return {
        "model": f"ARIMA{order}" + (" with constant" if trend == "c" else "") + f", fit on {y.index[0]}-{y.index[-1]}",
        "forecast": fcs, "backtest": bt,
        "rmse_model": _rmse(btdf.actual - btdf.forecast),
        "rmse_naive": _rmse(btdf.actual - btdf.naive),
        "surprise": _surprise(bt[-1]),
    }


def _surprise(b):
    sd = (b["hi"] - b["lo"]) / (2 * Z80)
    z = (b["actual"] - b["forecast"]) / sd if sd > 0 else 0.0
    return {"period": b["period"], "actual": b["actual"], "expected": b["forecast"],
            "diff": b["actual"] - b["forecast"], "z": float(z),
            "flag": "outside 80% band" if abs(z) > Z80 else "within 80% band"}


def run_all(data):
    out = {"gdp": gdp_nowcast(data["gdp"], data["esi"])}
    for k in ("hicp", "unemp", "spread"):
        out[k] = arima_forecast(data[k])
    return out
