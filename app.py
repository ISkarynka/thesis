"""CredSupervise thesis dashboard and illustrative loan scenarios."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="CredSupervise | FinTech Research Dashboard",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).resolve().parent / "data"
FEATURE_SETS = {
    "full": "Full feature set",
    "without_fico": "Without Classic FICO",
    "without_fico_and_selected_proxies": "Without Classic FICO and selected proxies",
}
METHOD_COLORS = {
    "TreeSHAP": "#0284c7",
    "LIME": "#ea580c",
    "Random": "#64748b",
}
DEMO_CASES = {
    "DEMO-668": {
        "label": "Restructuring example",
        "state": "IL", "fico": 668, "dti": 46, "cltv": 95,
        "upb": 380000, "borrowers": 1, "base_pd": 20.89,
    },
    "DEMO-PRIME": {
        "label": "Low-risk example",
        "state": "FL", "fico": 794, "dti": 38, "cltv": 80,
        "upb": 104000, "borrowers": 1, "base_pd": 1.42,
    },
    "DEMO-BORDERLINE": {
        "label": "Near-threshold example",
        "state": "IL", "fico": 754, "dti": 47, "cltv": 97,
        "upb": 113000, "borrowers": 1, "base_pd": 5.79,
    },
    "DEMO-HIGH-RISK": {
        "label": "High-risk example",
        "state": "IL", "fico": 681, "dti": 49, "cltv": 94,
        "upb": 128000, "borrowers": 1, "base_pd": 18.40,
    },
}
DEMO_THRESHOLD = 5.85


def set_demo_inputs(dti, cltv, borrowers):
    st.session_state.update(
        demo_dti=dti, demo_cltv=cltv, demo_borrowers=borrowers,
    )


def reset_demo():
    case = DEMO_CASES[st.session_state["demo_case"]]
    set_demo_inputs(case["dti"], case["cltv"], case["borrowers"])


try:
    model_metrics = pd.read_csv(DATA_DIR / "freddie_model_metrics.csv")
    xai_summary = pd.read_csv(DATA_DIR / "freddie_xai_summary.csv")
    deletion_curves = pd.read_csv(DATA_DIR / "freddie_deletion_curves.csv")
    shap_importance = pd.read_csv(DATA_DIR / "freddie_shap_importance.csv")
except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError):
    st.error("The Freddie Mac result files are unavailable. Run thesis2.ipynb to regenerate the CSV files in data/.")
    st.stop()


with st.sidebar:
    st.header("Freddie Mac experiment")
    feature_set = st.selectbox(
        "Feature set", list(FEATURE_SETS), format_func=FEATURE_SETS.get, key="feature_set",
    )
    st.divider()

    st.header("Demo scenario")
    case_id = st.selectbox(
        "Example loan", list(DEMO_CASES), key="demo_case", on_change=reset_demo,
        format_func=lambda case_id: DEMO_CASES[case_id]["label"],
    )
    loan_data = DEMO_CASES[case_id]
    st.caption(f"Example bureau score {loan_data['fico']}")
    if "demo_dti" not in st.session_state:
        reset_demo()

    slider_dti = st.slider("Debt-to-income (DTI, %)", 15, 50, key="demo_dti")
    slider_cltv = st.slider("Combined loan-to-value (CLTV, %)", 40, 100, key="demo_cltv")
    select_borrowers = st.radio(
        "Borrowers", [1, 2], key="demo_borrowers", horizontal=True,
        format_func=lambda count: "Single applicant" if count == 1 else "Two borrowers",
    )
    reset_col, preset_col = st.columns(2)
    reset_col.button("Reset", key="demo_reset", on_click=reset_demo)
    preset_col.button(
        "Apply example changes", key="demo_preset", on_click=set_demo_inputs, args=(35, 80, 2),
    )


dti_delta = loan_data["dti"] - slider_dti
cltv_delta = loan_data["cltv"] - slider_cltv
pd_after_dti = max(0.8, loan_data["base_pd"] - dti_delta * 0.6945)
pd_after_cltv = max(0.6, pd_after_dti - cltv_delta * 0.234)
simulated_final_pd = pd_after_cltv * (0.4774 if select_borrowers == 2 else 1.0)
within_demo_threshold = simulated_final_pd <= DEMO_THRESHOLD
demo_outcome = "At or below the demo threshold" if within_demo_threshold else "Above the demo threshold"

st.title("CredSupervise")
st.caption("Freddie Mac model evaluation and illustrative what-if scenarios")

tab_triage, tab_recourse, tab_models, tab_xai, tab_report = st.tabs([
    "Demo queue", "Demo simulator", "Model results", "SHAP vs. LIME", "Demo report",
])

with tab_triage:
    st.subheader("Illustrative loan scenarios")
    st.caption("These example values demonstrate the interface and the simulator's threshold rule.")
    triage_data = [
        {
            "Case": demo_id, "Scenario": case["label"], "FICO": case["fico"],
            "DTI (%)": case["dti"], "CLTV (%)": case["cltv"], "Loan amount": f"${case['upb']:,}",
            "State": case["state"], "Illustrative base PD": f"{case['base_pd']:.2f}%",
            "Threshold check": "At or below" if case["base_pd"] <= DEMO_THRESHOLD else "Above",
        }
        for demo_id, case in DEMO_CASES.items()
    ]
    st.dataframe(pd.DataFrame(triage_data), hide_index=True)

with tab_recourse:
    st.subheader(loan_data["label"])
    st.info("This demo uses preset inputs and an illustrative formula to show how the scenario changes.")
    metric_threshold, metric_base, metric_sim = st.columns(3)
    metric_threshold.metric("Demo threshold", f"{DEMO_THRESHOLD:.2f}%")
    metric_base.metric("Illustrative base PD", f"{loan_data['base_pd']:.2f}%")
    metric_sim.metric(
        "Simulated PD", f"{simulated_final_pd:.2f}%",
        delta=f"{simulated_final_pd - loan_data['base_pd']:+.2f} pp", delta_color="off",
    )

    dti_impact = pd_after_dti - loan_data["base_pd"]
    cltv_impact = pd_after_cltv - pd_after_dti
    borrower_impact = simulated_final_pd - pd_after_cltv
    waterfall = go.Figure(go.Waterfall(
        orientation="v",
        measure=["absolute", "relative", "relative", "relative", "total"],
        x=["Demo baseline", "DTI adjustment", "CLTV adjustment", "Borrower count", "Simulated PD"],
        textposition="outside",
        text=[
            f"{loan_data['base_pd']:.2f}%", f"{dti_impact:+.2f} pp",
            f"{cltv_impact:+.2f} pp", f"{borrower_impact:+.2f} pp", f"{simulated_final_pd:.2f}%",
        ],
        y=[loan_data["base_pd"], dti_impact, cltv_impact, borrower_impact, simulated_final_pd],
        connector={"line": {"color": "#64748b"}},
        decreasing={"marker": {"color": "#16a34a"}},
        increasing={"marker": {"color": "#dc2626"}},
        totals={"marker": {"color": "#2563eb"}},
    ))
    waterfall.add_hline(
        y=DEMO_THRESHOLD, line_dash="dash", line_color="#dc2626",
        annotation_text=f"Demo threshold {DEMO_THRESHOLD:.2f}%", annotation_position="top right",
    )
    waterfall.update_layout(
        yaxis_title="Illustrative probability of default (%)", template="plotly_white",
        height=420, margin=dict(l=20, r=20, t=40, b=20),
    )
    st.plotly_chart(waterfall, key="demo_waterfall")
    st.markdown(f"**Demo outcome** · {demo_outcome}")

with tab_models:
    st.subheader(FEATURE_SETS[feature_set])
    scores = model_metrics.loc[model_metrics["feature_set"] == feature_set]
    st.dataframe(
        scores[["model", "roc_auc", "brier", "n_test"]],
        column_config={
            "model": "Model",
            "roc_auc": st.column_config.NumberColumn("ROC-AUC", format="%.4f"),
            "brier": st.column_config.NumberColumn("Brier score", format="%.4f"),
            "n_test": st.column_config.NumberColumn("Test loans", format="%d"),
        },
        hide_index=True,
    )

    importance = shap_importance.loc[shap_importance["feature_set"] == feature_set]
    top_features = importance.nlargest(10, "importance_pct").sort_values("importance_pct")
    bar = px.bar(
        top_features, x="importance_pct", y="feature", orientation="h",
        title="Top XGBoost features by TreeSHAP importance",
        labels={"importance_pct": "Share of total mean absolute attribution (%)", "feature": "Feature"},
        template="plotly_white",
    )
    bar.update_traces(marker_color="#0284c7")
    bar.update_layout(height=400, margin=dict(l=20, r=20, t=45, b=20))
    st.plotly_chart(bar, key="model_importance")

with tab_xai:
    panel = st.selectbox(
        "Evaluation panel", ["Random", "Near 90th percentile"], key="evaluation_panel",
        format_func={
            "Random": "Random test loans",
            "Near 90th percentile": "Near the full model's 90th percentile of predicted risk",
        }.get,
    )
    summary = xai_summary.loc[
        (xai_summary["feature_set"] == feature_set) & (xai_summary["panel"] == panel)
    ].iloc[0]
    curve = deletion_curves.loc[
        (deletion_curves["feature_set"] == feature_set) & (deletion_curves["panel"] == panel)
    ].sort_values("n_groups")
    st.caption(
        f"{summary['n_loans']:,} held-out loans. Groups are replaced with values from "
        "training loans in the same origination quarter."
    )
    deletion = px.line(
        curve, x="n_groups", y="mean_shift_pp", color="method", markers=True,
        category_orders={"method": list(METHOD_COLORS)}, color_discrete_map=METHOD_COLORS,
        labels={
            "n_groups": "Top feature groups replaced",
            "mean_shift_pp": "Mean absolute change in predicted PD (pp)",
            "method": "Ranking",
        },
        title="Deletion experiment", template="plotly_white",
    )
    deletion.update_xaxes(dtick=1)
    deletion.update_layout(height=400, margin=dict(l=20, r=20, t=45, b=20))
    st.plotly_chart(deletion, key="xai_deletion")

    xai_comparison = pd.DataFrame({
        "Metric": [
            "Mean shift after 5 groups (pp)",
            "Top-five repeatability on the same input (%)",
            "Top-five overlap for DTI ±1 pp (%)",
            "Top-five overlap after refitting (%)",
        ],
        "TreeSHAP": [
            summary["tree_shap_shift_pp"], summary["tree_shap_repeat_pct"],
            summary["tree_shap_dti_pct"], summary["tree_shap_refit_pct"],
        ],
        "LIME": [
            summary["lime_shift_pp"], summary["lime_repeat_pct"],
            summary["lime_dti_pct"], summary["lime_refit_pct"],
        ],
    })
    st.dataframe(
        xai_comparison,
        column_config={
            "TreeSHAP": st.column_config.NumberColumn(format="%.3f"),
            "LIME": st.column_config.NumberColumn(format="%.3f"),
        },
        hide_index=True,
    )
    st.caption(
        f"For five groups the random ranking shifted PD by {summary['random_shift_pp']:.3f} pp. "
        f"The TreeSHAP minus LIME difference was {summary['shap_minus_lime_pp']:+.3f} pp "
        f"(paired 95% CI {summary['ci_lower_pp']:+.3f} to {summary['ci_upper_pp']:+.3f} pp)."
    )
    st.caption(
        f"Top-five agreement between methods was {summary['between_method_overlap_pct']:.2f}%. "
        f"The LIME surrogate R² was {summary['lime_local_r2']:.3f}."
    )
    st.caption(
        f"The refit row uses {summary['refit_n_loans']:,} random test loans and "
        f"{summary['refit_n_runs']} bootstrap refits for each feature set."
    )

with tab_report:
    st.subheader("Illustrative scenario report")
    notice_text = f"""CRED SUPERVISE ILLUSTRATIVE SCENARIO REPORT

Example case {case_id}
Scenario {loan_data['label']}

Baseline illustrative PD {loan_data['base_pd']:.2f}%
Simulated PD {simulated_final_pd:.2f}%
Demonstration threshold {DEMO_THRESHOLD:.2f}%
Demonstration outcome {demo_outcome}

Inputs in this scenario
- Debt-to-income ratio {slider_dti}%
- Combined loan-to-value ratio {slider_cltv}%
- Borrower count {select_borrowers}
- Example bureau score {loan_data['fico']}

This report documents an illustrative calculation for the thesis demonstration.
"""
    st.code(notice_text, language=None)
    st.download_button(
        "Download demo report (.txt)", data=notice_text,
        file_name=f"Demo_Report_{case_id}.txt", mime="text/plain",
    )
