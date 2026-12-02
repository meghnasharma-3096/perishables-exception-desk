"""Forecasting and simulation results, pre-computed. Synthetic data and assumptions only. No key, no waiting."""
import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
SIM = ROOT / "data" / "analysis" / "simulation_results.json"
FORE = ROOT / "data" / "analysis" / "forecast_results.json"
REPEAT = ROOT / "score" / "results" / "repeat_runs.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def pct(x):
    return f"{x * 100:.1f}%"


def forecast_sim():
    st.title("Forecasting and simulation")
    st.warning("Synthetic data and assumptions. These are simulated results, not real savings.")
    sim, fore, repeat = load(SIM), load(FORE), load(REPEAT)

    st.header("1. Does the desk help? 30 simulated runs")
    if sim is None:
        st.info("Simulation results not generated yet (python -m analysis.simulate).")
    else:
        a = sim["assumptions"]
        st.caption(f"{a['runs']} runs of {a['days']} days, 5 products. Phone-and-email handling versus the desk. "
                   "Both replace the lost quantity; they differ in speed and in how often an exception is missed.")
        manual, desk, calm = sim["regimes"]["manual"], sim["regimes"]["desk"], sim["no_disruption_reference"]
        cols = st.columns(3)
        cols[0].metric("Fill rate: phone and email", pct(manual["fill_rate"]["mean"]),
                       f"range {pct(manual['fill_rate']['p5'])} to {pct(manual['fill_rate']['p95'])}", delta_color="off")
        cols[1].metric("Fill rate: the desk", pct(desk["fill_rate"]["mean"]),
                       f"range {pct(desk['fill_rate']['p5'])} to {pct(desk['fill_rate']['p95'])}", delta_color="off")
        cols[2].metric("Fill rate with no disruptions", pct(calm["fill_rate"]["mean"]), "reference", delta_color="off")
        cols = st.columns(3)
        cols[0].metric("Waste: phone and email", pct(manual["waste_rate"]["mean"]))
        cols[1].metric("Waste: the desk", pct(desk["waste_rate"]["mean"]))
        d = sim["desk_minus_manual"]
        cols[2].metric("Desk better on fill rate", f"{d['runs_where_desk_better_fill']} of {a['runs']} runs")
        st.bar_chart({"Phone and email": [manual["fill_rate"]["mean"] * 100], "Desk": [desk["fill_rate"]["mean"] * 100]},
                     y_label="Fill rate (%)")
        with st.expander("All assumptions (change any of these and the answer changes)"):
            st.json(a)

    st.header("2. Can we forecast demand? Simple methods against a neural network")
    if fore is None:
        st.info("Forecast results not generated yet (python -m analysis.forecast).")
    else:
        st.caption(f"{fore['setup']['history_days']} days of history, tested on the next {fore['setup']['test_days']} days, "
                   "one day ahead, averaged over 5 products. Lower error is better.")
        st.dataframe(fore["results"], hide_index=True)
        st.bar_chart({r["method"]: [r["mape_percent"]] for r in fore["results"]}, y_label="Error (MAPE %)")
        st.info(fore["verdict"])
        st.caption("The synthetic demand has a weekly pattern a network can learn. Real demand may behave differently, "
                   "so this is a test of method, not a promise. Forecasting is not used by the desk's decisions.")

    if repeat:
        st.header("3. Is the agent consistent? Repeat runs")
        c = st.columns(3)
        c[0].metric("Same answer every time", f"{repeat['cases_fully_consistent']} of {repeat['cases']} cases")
        c[1].metric("Overall agreement", pct(repeat["agreement_rate"]))
        c[2].metric("Unknown clauses cited", repeat["unknown_clauses_cited"])
        st.caption(f"{repeat['repeats']} repeats of each case with {repeat['model']}; cost ${repeat['cost_usd']:.3f}.")


forecast_sim()
