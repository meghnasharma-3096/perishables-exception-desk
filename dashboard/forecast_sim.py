"""Forecasting, simulation and consistency results. Pre-computed on synthetic data; no key, no waiting."""
import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard import ui

SIM = ROOT / "data" / "analysis" / "simulation_results.json"
FORE = ROOT / "data" / "analysis" / "forecast_results.json"
REPEAT = ROOT / "score" / "results" / "repeat_runs.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def pct(x):
    return f"{x * 100:.1f}%"


def section(n, heading, sub):
    st.markdown(f'<div style="margin:30px 0 12px"><div class="eyebrow">{n}</div>'
                f'<div style="font-size:1.25rem;font-weight:600;letter-spacing:-.01em">{ui.esc(heading)}</div>'
                f'<div class="ui-sub" style="margin:2px 0 0">{ui.esc(sub)}</div></div>', unsafe_allow_html=True)


def forecast_sim():
    ui.title("Does it work?", "Three tests. All use made-up data, so read them as a test of method, not a promise of savings.")
    sim, fore, repeat = load(SIM), load(FORE), load(REPEAT)

    section("1 · Simulation", "Does the desk beat phone and email?", "30 simulated runs of 56 days, 5 perishable products.")
    if sim is None:
        st.info("Not generated yet. Run: python -m analysis.simulate")
    else:
        a, manual, desk, calm = sim["assumptions"], sim["regimes"]["manual"], sim["regimes"]["desk"], sim["no_disruption_reference"]
        gain = (desk["fill_rate"]["mean"] - manual["fill_rate"]["mean"]) * 100
        st.markdown(ui.grid([
            ui.kpi("Orders filled · phone and email", pct(manual["fill_rate"]["mean"]),
                   detail=f'Typical range {pct(manual["fill_rate"]["p5"])} to {pct(manual["fill_rate"]["p95"])}'),
            ui.kpi("Orders filled · the desk", pct(desk["fill_rate"]["mean"]),
                   detail=f'+{gain:.1f} points · better in {sim["desk_minus_manual"]["runs_where_desk_better_fill"]} of {a["runs"]} runs'),
            ui.kpi("Spoiled stock · phone vs desk", f'{pct(manual["waste_rate"]["mean"])} → {pct(desk["waste_rate"]["mean"])}',
                   detail=f'With no disruptions at all: {pct(calm["fill_rate"]["mean"])} filled')], 3), unsafe_allow_html=True)
        with st.expander("Assumptions behind the simulation"):
            rows = [["Runs and days", f'{a["runs"]} runs, {a["days"]} days each'],
                    ["Shelf life", f'{a["shelf_life_days"]} days'],
                    ["Orders disrupted", f'{a["chance_an_order_is_disrupted"] * 100:.0f}% of orders'],
                    ["Phone and email", f'{a["manual_chance_exception_is_missed"] * 100:.0f}% of problems missed, reply takes {min(a["manual_response_lag_days"])} to {max(a["manual_response_lag_days"])} days'],
                    ["The desk", f'{a["desk_chance_handled_on_its_own"] * 100:.0f}% handled alone, {a["desk_chance_exception_is_missed"] * 100:.0f}% missed'],
                    ["Replacement rule", "Same for both. Only speed and misses differ."]]
            st.markdown(ui.table(["Assumption", "Value"], rows), unsafe_allow_html=True)

    section("2 · Forecasting", "Is a neural network worth it?", "Predicting next-day demand from 92 days of history, tested on the next 28.")
    if fore is None:
        st.info("Not generated yet. Run: python -m analysis.forecast")
    else:
        results = sorted(fore["results"], key=lambda r: r["mape_percent"])
        st.markdown(ui.bars([(r["method"].title() if "network" not in r["method"] else "Neural network", r["mape_percent"]) for r in results],
                            highlight="Neural network"), unsafe_allow_html=True)
        st.caption("Average error in percent. Shorter bar is better.")
        best, simple = results[0], next(r for r in results if "network" not in r["method"])
        if "network" in best["method"]:
            st.markdown(f'<div class="note good">The network is a little better: {best["mape_percent"]:.1f}% error against {simple["mape_percent"]:.1f}% for the best simple method. '
                        'A small gain for a lot more complexity. The desk does not use forecasts to decide.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="note warn">The best simple method wins: {simple["mape_percent"]:.1f}% against {best["mape_percent"]:.1f}%.</div>', unsafe_allow_html=True)

    if repeat:
        section("3 · Consistency", "Does the agent give the same answer twice?", f'Each practice case run {repeat["repeats"]} times with {repeat["model"]}.')
        st.markdown(ui.grid([
            ui.kpi("Cases with the same answer every time", f'{repeat["cases_fully_consistent"]} of {repeat["cases"]}'),
            ui.kpi("Overall agreement", pct(repeat["agreement_rate"])),
            ui.kpi("Made-up policy clauses cited", repeat["unknown_clauses_cited"], "act"),
            ui.kpi("Cost of all runs", f'${repeat["cost_usd"]:.2f}')], 4), unsafe_allow_html=True)
        if repeat.get("unstable"):
            st.markdown(f'<div class="note warn">{ui.esc(repeat["unstable"])}</div>', unsafe_allow_html=True)


forecast_sim()
