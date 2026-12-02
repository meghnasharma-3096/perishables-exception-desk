"""Forecasting comparison: simple methods versus a small neural network. Offline script; the site only reads the saved results.
  python -m analysis.forecast          needs numpy and scikit-learn; writes data/analysis/forecast_results.json
Synthetic demand only (analysis/demand.py). The question: does the extra complexity pay?
"""
import json
import statistics

from analysis.demand import PRODUCTS, series
from contracts.validate import ROOT

DAYS, TEST = 120, 28
LAGS = 7


def mae(actual, pred):
    return statistics.mean(abs(a - p) for a, p in zip(actual, pred))


def mape(actual, pred):
    return statistics.mean(abs(a - p) / a for a, p in zip(actual, pred) if a) * 100


def simple_forecasts(y):
    """One-step-ahead forecasts for the last TEST days using only earlier days."""
    n = len(y)
    out = {"naive (yesterday)": [], "7-day average": [], "same weekday last week": [], "exponential smoothing": []}
    for t in range(n - TEST, n):
        out["naive (yesterday)"].append(y[t - 1])
        out["7-day average"].append(sum(y[t - 7:t]) / 7)
        out["same weekday last week"].append(y[t - 7])
        level = y[0]
        for v in y[1:t]:
            level = 0.3 * v + 0.7 * level
        out["exponential smoothing"].append(level)
    return out


def features(y, t, mean):
    onehot = [1.0 if t % 7 == k else 0.0 for k in range(7)]
    return [v / mean for v in y[t - LAGS:t]] + onehot


def neural_forecast(y, seeds=5):
    from sklearn.neural_network import MLPRegressor
    mean = statistics.mean(y[:DAYS - TEST])
    train_t = range(LAGS, len(y) - TEST)
    X = [features(y, t, mean) for t in train_t]
    Y = [y[t] / mean for t in train_t]
    preds = []
    for seed in range(seeds):
        model = MLPRegressor(hidden_layer_sizes=(16, 8), max_iter=3000, random_state=seed).fit(X, Y)
        preds.append([model.predict([features(y, t, mean)])[0] * mean for t in range(len(y) - TEST, len(y))])
    return [statistics.mean(col) for col in zip(*preds)]


def run():
    per_method = {}
    for product in PRODUCTS:
        y = series(product, DAYS, "forecast")
        actual = y[-TEST:]
        methods = simple_forecasts(y)
        methods["neural network (16-8)"] = neural_forecast(y)
        for name, pred in methods.items():
            per_method.setdefault(name, []).append((mae(actual, pred), mape(actual, pred)))
    table = [{"method": m, "mae_units": round(statistics.mean(v[0] for v in rows), 2), "mape_percent": round(statistics.mean(v[1] for v in rows), 2)}
             for m, rows in per_method.items()]
    table.sort(key=lambda r: r["mape_percent"])
    simple = [r for r in table if not r["method"].startswith("neural")]
    nn = next(r for r in table if r["method"].startswith("neural"))
    best = simple[0]
    gap = (best["mape_percent"] - nn["mape_percent"]) / best["mape_percent"] * 100
    verdict = (f"The neural network {'beat' if gap > 0 else 'did not beat'} the best simple method ({best['method']}): "
               f"MAPE {nn['mape_percent']}% against {best['mape_percent']}% ({abs(gap):.1f}% {'better' if gap > 0 else 'worse'}). "
               + ("Complexity paid a little, on this synthetic data." if gap > 5 else
                  "On this synthetic data the extra complexity did not clearly pay, so a simple method is the safer default."))
    return {"note": "SYNTHETIC demand, generated with weekly pattern, trend and noise. Not real data.",
            "setup": {"products": list(PRODUCTS), "history_days": DAYS - TEST, "test_days": TEST, "metric": "one-step-ahead forecast error"},
            "results": table, "verdict": verdict}


if __name__ == "__main__":
    result = run()
    path = ROOT / "data" / "analysis" / "forecast_results.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    for r in result["results"]:
        print(f"{r['method']:28} MAPE {r['mape_percent']:6.2f}%   MAE {r['mae_units']:7.2f}")
    print(result["verdict"])
