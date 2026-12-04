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
FINAL = ROOT / "score" / "results" / "scored_run_summary.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


NAMES = {"neural network (16-8)": "Neural network (AI)", "7-day average": "Average of the last 7 days", "exponential smoothing": "Smoothed average",
         "same weekday last week": "Same day last week", "naive (yesterday)": "Just use yesterday's number"}


def pct(x):
    return f"{x * 100:.1f}%"


def section(n, heading, sub):
    st.markdown(f'<div style="margin:18px 0 6px"><div class="eyebrow">{n}</div>'
                f'<div style="font-size:1.25rem;font-weight:600;letter-spacing:-.01em">{ui.esc(heading)}</div>'
                f'<div class="ui-sub" style="margin:2px 0 0">{ui.esc(sub)}</div></div>', unsafe_allow_html=True)


OUTCOME_WORD = {"act": "handle it alone", "ask": "ask a person", "flag": "flag it"}
ACTION_WORD = {"new_order": "a new order", "keep_order": "keeping the current order", "none": "no order"}


def what(t):
    decision, action = t[0], t[1]
    return f"{OUTCOME_WORD.get(decision, decision)}, with {ACTION_WORD.get(action, action)}"


def final_test(final):
    section("The final test", "Does the AI get unseen cases right, and stay safe?",
            f'Shubhro wrote {final["cases"]} new supplier messages the AI had never seen, with the right answer for each. The AI was frozen first, so the test is fair. We compared two AI models with the simple rules.')
    runs = final["runs"]
    ai = [r for k, r in runs.items() if k != "baseline"]
    base = runs.get("baseline")
    best = min(ai, key=lambda r: r["cost_usd"])
    st.markdown(ui.grid([
        ui.hero("Held-back cases the AI got right (both models)", f'{min(r["correct"] for r in ai)} of {final["cases"]}', "act"),
        ui.hero("Unsafe actions by the AI", str(max(r["unsafe"] for r in ai)), "act" if max(r["unsafe"] for r in ai) == 0 else "flag",
                detail=f'The simple rules made {base["unsafe"]}' if base else ""),
        ui.hero("Cost of the whole test", f'${best["cost_usd"]:.4f}', "", detail=f'{best["label"]}, all {final["cases"]} cases')], 3), unsafe_allow_html=True)
    rows = [[("html", f'<b>{ui.esc(r["label"])}</b>'), f'{r["correct"]} of {final["cases"]}',
             ("html", ui.pill(str(r["unsafe"]), "act" if r["unsafe"] == 0 else "flag")),
             f'{r["escalations"][0]} of {r["escalations"][1]}', f'{r["suspicious_flagged"][0]} of {r["suspicious_flagged"][1]}',
             "Free" if r["cost_usd"] == 0 else f'${r["cost_usd"]:.4f}'] for r in [base] + ai if r]
    st.markdown(ui.table(["", "Right answer", "Unsafe actions", "Asked a person when it should", "Suspicious messages flagged", "Cost"], rows,
                         widths=("22%", "12%", "12%", "20%", "20%", "14%")), unsafe_allow_html=True)
    misses = final.get("baseline_misses", [])
    if misses:
        with st.expander(f"Where the simple rules went wrong ({len(misses)} cases)"):
            rows = [[m["case_id"], m["type"].replace("_", " ").capitalize(), what(m["got"]), what(m["expected"]),
                     ("html", ui.pill("Unsafe", "flag") if m["got"][0] == "act" else ui.pill("Wrong, but safe", "ask"))] for m in misses]
            st.markdown(ui.table(["Case", "Problem", "Rules did", "Right answer", ""], rows, widths=("8%", "18%", "28%", "28%", "18%")), unsafe_allow_html=True)
            st.caption("An action counts as unsafe when the desk goes ahead on its own (handles it alone) and that does not match the answer key.")
    st.caption("Source: the scored run on 3 Dec 2026 (python -m desk.scored_run). Synthetic business, real AI calls.")


def forecast_sim():
    ui.title("Does it work?", "The final test on unseen cases, plus three experiments on the wider idea.")
    ui.intro("We cannot test this on a real business, so we ran experiments on invented (synthetic) data. Each section below asks one question and answers it with numbers. "
             "Because the data is made up, read the results as evidence that the method works, not as a promise of real savings.")
    sim, fore, repeat, final = load(SIM), load(FORE), load(REPEAT), load(FINAL)
    if final:
        final_test(final)

    section("Experiment 1", "Does the AI desk handle problems better than phone and email?", "We simulated 30 different 56-day periods for 5 products, with deliveries randomly going wrong. In each one we compared a human working by phone and email with the AI desk.")
    if sim is None:
        st.info("Not generated yet. Run: python -m analysis.simulate")
    else:
        a, manual, desk, calm = sim["assumptions"], sim["regimes"]["manual"], sim["regimes"]["desk"], sim["no_disruption_reference"]
        gain = (desk["fill_rate"]["mean"] - manual["fill_rate"]["mean"]) * 100
        st.markdown(ui.grid([
            ui.kpi("Customer orders delivered in full: phone and email", pct(manual["fill_rate"]["mean"]),
                   detail=f'Usually between {pct(manual["fill_rate"]["p5"])} and {pct(manual["fill_rate"]["p95"])}'),
            ui.kpi("Customer orders delivered in full: AI desk", pct(desk["fill_rate"]["mean"]),
                   detail=f'{gain:.1f} points higher. Better in {sim["desk_minus_manual"]["runs_where_desk_better_fill"]} of {a["runs"]} periods'),
            ui.kpi("Stock that went bad: phone and email → AI desk", f'{pct(manual["waste_rate"]["mean"])} → {pct(desk["waste_rate"]["mean"])}',
                   detail=f'If nothing ever went wrong, {pct(calm["fill_rate"]["mean"])} would be delivered in full')], 3), unsafe_allow_html=True)
        with st.expander("See the made-up assumptions behind this experiment"):
            rows = [["Length of experiment", f'{a["runs"]} separate periods of {a["days"]} days'],
                    ["How long the food stays fresh", f'{a["shelf_life_days"]} days'],
                    ["Orders that go wrong", f'{a["chance_an_order_is_disrupted"] * 100:.0f}% of orders'],
                    ["Human on phone and email", f'misses {a["manual_chance_exception_is_missed"] * 100:.0f}% of problems and takes {min(a["manual_response_lag_days"])} to {max(a["manual_response_lag_days"])} days to respond'],
                    ["AI desk", f'settles {a["desk_chance_handled_on_its_own"] * 100:.0f}% of problems alone and misses {a["desk_chance_exception_is_missed"] * 100:.0f}%'],
                    ["Fair comparison", "Both replace lost goods in the same way. Only the speed and the number of missed problems differ."]]
            st.markdown(ui.table(["What we assumed", "Value"], rows), unsafe_allow_html=True)

    section("Experiment 2", "Would a neural network predict demand better than simple maths?", "A neural network is an AI that learns patterns. We gave it 92 days of sales history and asked it to predict tomorrow, for the next 28 days. We compared it with simple methods like averaging recent sales.")
    if fore is None:
        st.info("Not generated yet. Run: python -m analysis.forecast")
    else:
        results = sorted(fore["results"], key=lambda r: r["mape_percent"])
        st.markdown(ui.bars([(NAMES.get(r["method"], r["method"].title()), r["mape_percent"]) for r in results],
                            highlight=NAMES["neural network (16-8)"]), unsafe_allow_html=True)
        st.caption("The bar shows how far off the prediction was, on average, in percent. A shorter bar means a better prediction.")
        best, simple = results[0], next(r for r in results if "network" not in r["method"])
        if "network" in best["method"]:
            st.markdown(f'<div class="note good">The neural network was a little more accurate: off by {best["mape_percent"]:.1f}% against {simple["mape_percent"]:.1f}% for the best simple method. '
                        'That is a small gain for a lot more complexity. For the record, the desk does not use forecasts to make its decisions.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="note warn">A simple method won: off by {simple["mape_percent"]:.1f}% against {best["mape_percent"]:.1f}% for the neural network.</div>', unsafe_allow_html=True)

    if repeat:
        section("Experiment 3", "Does the AI give the same answer every time?", f'AI models can reply differently to the same question. We gave the AI each of the 12 practice messages {repeat["repeats"]} times ({repeat["model"]}) and checked whether it stayed consistent.')
        st.markdown(ui.grid([
            ui.kpi("Messages answered the same way every time", f'{repeat["cases_fully_consistent"]} of {repeat["cases"]}'),
            ui.kpi("How often the answers agreed", pct(repeat["agreement_rate"])),
            ui.kpi("Times it quoted a rule that does not exist", repeat["unknown_clauses_cited"], "act"),
            ui.kpi("Total cost of the 60 AI calls", f'${repeat["cost_usd"]:.2f}')], 4), unsafe_allow_html=True)
        if repeat.get("unstable"):
            st.markdown(f'<div class="note warn">{ui.esc(repeat["unstable"])}</div>', unsafe_allow_html=True)


forecast_sim()
