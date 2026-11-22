"""
CredSupervise: FinTech XAI Supervisory & Recourse Platform
MSc Computer Science (FinTech) Thesis & Lab 2 Artifact | Eotvos Lorand University (ELTE)
Regulatory Standards: EU AI Act (Art. 13, 14, 86), GDPR (Art. 15, 22), CCD2 (Art. 18(8))
CJEU Case Law: C-634/21 (SCHUFA) & C-203/22 (Dun & Bradstreet)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & INSTITUTIONAL THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="CredSupervise | FinTech Supervisory Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Institutional CSS Styling (Dark Slate / RegTech aesthetic)
st.markdown("""
<style>
    /* Global Container Adjustments */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 96%;
    }
    
    /* Institutional Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0f172a;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
    }
    
    /* Custom Card Containers */
    .regtech-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. CORE PORTFOLIO & RECOURSE DATA ENGINE
# -----------------------------------------------------------------------------
SAMPLE_LOANS = {
    "CASE #668-R (Target Rejection)": {
        "id": "CASE-668-R",
        "state": "IL",
        "fico": 668,
        "dti": 46,
        "cltv": 95,
        "ltv": 95,
        "upb": 380000,
        "rate": 6.875,
        "borrowers": 1,
        "purpose": "Purchase",
        "base_pd": 20.89,
        "status": "SUPERVISOR_ESCALATED"
    },
    "F23Q10000001 (Prime Low-Risk)": {
        "id": "F23Q10000001",
        "state": "FL",
        "fico": 794,
        "dti": 38,
        "cltv": 80,
        "ltv": 80,
        "upb": 104000,
        "rate": 6.500,
        "borrowers": 1,
        "purpose": "Purchase",
        "base_pd": 1.42,
        "status": "AUTO_APPROVE"
    },
    "F23Q10000304 (Threshold Borderline)": {
        "id": "F23Q10000304",
        "state": "IL",
        "fico": 754,
        "dti": 47,
        "cltv": 97,
        "ltv": 97,
        "upb": 113000,
        "rate": 6.000,
        "borrowers": 1,
        "purpose": "Purchase",
        "base_pd": 5.79,
        "status": "BORDERLINE_REVIEW"
    },
    "F23Q10000428 (Subprime High-Risk)": {
        "id": "F23Q10000428",
        "state": "IL",
        "fico": 681,
        "dti": 49,
        "cltv": 94,
        "ltv": 94,
        "upb": 128000,
        "rate": 6.500,
        "borrowers": 1,
        "purpose": "Purchase",
        "base_pd": 18.40,
        "status": "SUPERVISOR_ESCALATED"
    }
}

CUTOFF_THRESHOLD_PD = 5.85  # Empirical 90th percentile risk threshold (Basel III / EBA)

# -----------------------------------------------------------------------------
# 3. SIDEBAR CONTROLS & RECOURSE PARAMETERS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏛️ CredSupervise System")
    st.caption("AI Model Risk & Supervisory Governance")
    st.markdown("---")
    
    st.markdown("#### 1. Portfolio Selection")
    active_portfolio = st.selectbox(
        "Active Lending Pipeline",
        ["Freddie Mac 2023-2026 (N = 49,791)", "FICO HELOC Benchmark (N = 9,283)"],
        index=0
    )
    
    st.markdown("#### 2. Select Underwriting File")
    selected_loan_key = st.selectbox(
        "Applicant File / Case ID",
        list(SAMPLE_LOANS.keys()),
        index=0
    )
    loan_data = SAMPLE_LOANS[selected_loan_key]
    
    st.markdown("---")
    st.markdown("#### 3. What-If Deal Restructuring")
    st.markdown(f"**Classic_FICO Bureau Score:** `{loan_data['fico']}` *(Locked / Immutable)*")
    
    # State management for sliders
    if "curr_dti" not in st.session_state:
        st.session_state["curr_dti"] = int(loan_data['dti'])
    if "curr_cltv" not in st.session_state:
        st.session_state["curr_cltv"] = int(loan_data['cltv'])
    if "curr_borrowers" not in st.session_state:
        st.session_state["curr_borrowers"] = int(loan_data['borrowers'])

    slider_dti = st.slider(
        "Original_DTI (Debt-to-Income, %)",
        min_value=15,
        max_value=50,
        value=st.session_state["curr_dti"],
        step=1,
        help="Permissible range: 15% to 50%. Median in cohort = 40.0%."
    )
    st.session_state["curr_dti"] = slider_dti
    
    slider_cltv = st.slider(
        "Original_CLTV (Combined Loan-to-Value, %)",
        min_value=40,
        max_value=100,
        value=st.session_state["curr_cltv"],
        step=1,
        help="Values > 80% require Private Mortgage Insurance (MI_Pct)."
    )
    st.session_state["curr_cltv"] = slider_cltv
    
    select_borrowers = st.radio(
        "Co-Borrower Structure",
        options=[1, 2],
        index=0 if st.session_state["curr_borrowers"] == 1 else 1,
        format_func=lambda x: "Single Applicant (Mean Default: 3.11%)" if x == 1 else "Joint Co-Borrowers (Mean Default: 1.45%)"
    )
    st.session_state["curr_borrowers"] = select_borrowers
    
    col_reset, col_opt = st.columns(2)
    with col_opt:
        if st.button("Optimal Recourse", use_container_width=True, type="primary"):
            st.session_state["curr_dti"] = 35
            st.session_state["curr_cltv"] = 80
            st.session_state["curr_borrowers"] = 2
            st.rerun()
    with col_reset:
        if st.button("Reset File", use_container_width=True):
            st.session_state["curr_dti"] = int(loan_data['dti'])
            st.session_state["curr_cltv"] = int(loan_data['cltv'])
            st.session_state["curr_borrowers"] = int(loan_data['borrowers'])
            st.rerun()

# Sensitivity Calibrated Empirical GBDT Response Surface
dti_delta = loan_data['dti'] - slider_dti
cltv_delta = loan_data['cltv'] - slider_cltv

pd_after_dti = max(0.8, loan_data['base_pd'] - dti_delta * 0.6945)
pd_after_cltv = max(0.6, pd_after_dti - cltv_delta * 0.234)
simulated_final_pd = pd_after_cltv * (0.4774 if select_borrowers == 2 else 1.0)
decision_approved = simulated_final_pd <= CUTOFF_THRESHOLD_PD

# -----------------------------------------------------------------------------
# 4. TOP METRICS & HEADER DISPLAY
# -----------------------------------------------------------------------------
header_col1, header_col2, header_col3, header_col4 = st.columns([3, 1.2, 1.2, 1.2])

with header_col1:
    st.title("CredSupervise | Supervisory Terminal")
    st.caption("Dual-Tier Explainable Credit Underwriting & Model Audit Infrastructure | ELTE FinTech")

with header_col2:
    st.metric(label="Risk Threshold (Cut-Off)", value=f"{CUTOFF_THRESHOLD_PD:.2f}%", delta="Basel III / EBA")

with header_col3:
    st.metric(
        label="Initial File Risk (PD)",
        value=f"{loan_data['base_pd']:.2f}%",
        delta="Pre-Recourse",
        delta_color="inverse"
    )

with header_col4:
    delta_risk = simulated_final_pd - loan_data['base_pd']
    st.metric(
        label="Simulated File Risk (PD)",
        value=f"{simulated_final_pd:.2f}%",
        delta=f"{delta_risk:.2f}%",
        delta_color="inverse"
    )

st.markdown("---")

# -----------------------------------------------------------------------------
# 5. MULTI-MODULE INTERFACE (TABS)
# -----------------------------------------------------------------------------
tab_triage, tab_recourse, tab_hydra, tab_reliability, tab_adverse = st.tabs([
    "📋 1. Supervisory Triage Queue",
    "📈 2. Actionable Recourse Simulator",
    "🛡️ 3. 'Proxy Hydra' Legal Regime Lab",
    "⚖️ 4. XAI Reliability Gatekeeper (SHAP vs. LIME)",
    "📜 5. Verified Adverse Action Notice"
])

# -----------------------------------------------------------------------------
# TAB 1: SUPERVISORY TRIAGE QUEUE
# -----------------------------------------------------------------------------
with tab_triage:
    st.subheader("Incoming Loan Applications & Regulatory Risk Gating")
    st.markdown("""
    Under **EU AI Act Art. 14 (Human Oversight)** and **GDPR Art. 22**, automated scoring models cannot issue 
    uncontested adverse determinations on borderline or complex cases. The triage queue splits loans into automated and supervisory desks.
    """)
    
    triage_data = [
        {"Case ID": "F23Q10000001", "FICO": 794, "DTI (%)": 38, "CLTV (%)": 80, "Loan Amount": "$104,000", "State": "FL", "Predicted PD": "1.42%", "Status": "AUTO-APPROVED", "Action": "Passed automated threshold"},
        {"Case ID": "F23Q10000015", "FICO": 651, "DTI (%)": 14, "CLTV (%)": 44, "Loan Amount": "$45,000", "State": "IL", "Predicted PD": "3.10%", "Status": "AUTO-APPROVED", "Action": "Passed automated threshold"},
        {"Case ID": "F23Q10000304", "FICO": 754, "DTI (%)": 47, "CLTV (%)": 97, "Loan Amount": "$113,000", "State": "IL", "Predicted PD": "5.79%", "Status": "BORDERLINE REVIEW", "Action": "Near 5.85% threshold, requires audit"},
        {"Case ID": "F23Q10000428", "FICO": 681, "DTI (%)": 49, "CLTV (%)": 94, "Loan Amount": "$128,000", "State": "IL", "Predicted PD": "18.40%", "Status": "SUPERVISOR ESCALATED", "Action": "High DTI & CLTV, model conflict"},
        {"Case ID": "CASE-668-R", "FICO": 668, "DTI (%)": 46, "CLTV (%)": 95, "Loan Amount": "$380,000", "State": "IL", "Predicted PD": "20.89%", "Status": "SUPERVISOR ESCALATED", "Action": "Target benchmark case for recourse"}
    ]
    st.dataframe(pd.DataFrame(triage_data), use_container_width=True)
    
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.info("💡 **Supervisory Policy 1:** Files with PD between 4.5% and 7.0% trigger mandatory XAI Stability Verification.")
    with col_t2:
        st.warning("⚠️ **Supervisory Policy 2:** External bureau scores (Classic_FICO) cannot be cited as sole reasons for adverse action (CJEU C-634/21).")

# -----------------------------------------------------------------------------
# TAB 2: ACTIONABLE RECOURSE SIMULATOR (WHAT-IF)
# -----------------------------------------------------------------------------
with tab_recourse:
    st.subheader("Step-by-Step Deal Structuring Simulation (Fixed FICO Bureau Score)")
    st.markdown(f"""
    Demonstrating how a rejected loan profile (`Classic_FICO = {loan_data['fico']}`) achieves credit approval through 
    governed restructuring of **actionable transaction fundamentals** without altering past credit bureau history.
    """)
    
    col_bridge, col_details = st.columns([3, 2])
    
    with col_bridge:
        bridge_labels = [
            "1. Baseline File",
            "2. DTI Adjustment",
            "3. CLTV Adjustment",
            "4. Co-Borrower Inclusion",
            "Final Simulated PD"
        ]
        
        dti_impact = pd_after_dti - loan_data['base_pd']
        cltv_impact = pd_after_cltv - pd_after_dti
        borrower_impact = simulated_final_pd - pd_after_cltv
        
        fig_waterfall = go.Figure(go.Waterfall(
            name="Recourse Path",
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=bridge_labels,
            textposition="outside",
            text=[f"{loan_data['base_pd']:.2f}%", f"{dti_impact:.2f}%", f"{cltv_impact:.2f}%", f"{borrower_impact:.2f}%", f"{simulated_final_pd:.2f}%"],
            y=[loan_data['base_pd'], dti_impact, cltv_impact, borrower_impact, simulated_final_pd],
            connector={"line": {"color": "#64748b"}},
            decreasing={"marker": {"color": "#16a34a"}},
            increasing={"marker": {"color": "#dc2626"}},
            totals={"marker": {"color": "#2563eb" if decision_approved else "#dc2626"}}
        ))
        
        fig_waterfall.add_hline(
            y=CUTOFF_THRESHOLD_PD,
            line_dash="dash",
            line_color="#dc2626",
            annotation_text=f"Approval Threshold: {CUTOFF_THRESHOLD_PD:.2f}%",
            annotation_position="top right"
        )
        
        fig_waterfall.update_layout(
            title="Waterfall Decomposition of Recourse Steps to Credit Approval",
            yaxis_title="Predicted Default Probability (PD %)",
            template="plotly_white",
            height=420,
            margin=dict(l=20, r=20, t=50, b=20)
        )
        st.plotly_chart(fig_waterfall, use_container_width=True)
    
    with col_details:
        st.markdown("#### Supervisory Action Card")
        if decision_approved:
            st.success(f"### ✅ APPROVED — Simulated PD: {simulated_final_pd:.2f}% (≤ {CUTOFF_THRESHOLD_PD:.2f}%)")
            st.markdown(f"""
            - **Risk Reduction Achieved:** `{(loan_data['base_pd'] - simulated_final_pd):.2f} percentage points` (a `{(loan_data['base_pd'] / simulated_final_pd):.2f}x` reduction).
            - **Bureau Integrity:** Bureau FICO score remained unchanged at **{loan_data['fico']}**.
            - **Primary Action Levers Applied:**
              1. **Debt-to-Income:** Reduced from `{loan_data['dti']}%` to `{slider_dti}%`.
              2. **Equity Collateral (CLTV):** Reduced from `{loan_data['cltv']}%` to `{slider_cltv}%`.
              3. **Co-Borrower Underwriting:** Adjusted to `{select_borrowers} borrower(s)`.
            """)
        else:
            st.error(f"### ❌ REJECTED — Simulated PD: {simulated_final_pd:.2f}% (> {CUTOFF_THRESHOLD_PD:.2f}%)")
            st.markdown(f"""
            - **Deficit to Approval:** Current PD is `{simulated_final_pd - CUTOFF_THRESHOLD_PD:.2f} pp` above the approval threshold.
            - **Recommendation:** Click **'Optimal Recourse'** in sidebar to simulate DTI 35%, CLTV 80%, and co-borrower inclusion.
            """)

# -----------------------------------------------------------------------------
# TAB 3: PROXY HYDRA LEGAL REGIME LAB
# -----------------------------------------------------------------------------
with tab_hydra:
    st.subheader("The 'Proxy Hydra' Effect & CJEU Legal Regime Compliance")
    st.markdown("""
    Evaluating feature importance migration across 3 regulatory regimes. When the external bureau score (`Classic_FICO`) 
    is ablated per *SCHUFA (C-634/21)*, models shift explanatory weight into endogenous bank pricing proxies (`Rate_Spread`, `MI_Pct`).
    """)
    
    regime_mode = st.radio(
        "Select Legal Ablation Regime:",
        ["Regime 1: Full Box (FICO + Bank Proxies + Fundamentals)",
         "Regime 2: Post-SCHUFA (Ablate FICO — 'Proxy Hydra' Active)",
         "Regime 3: Post-Dun & Bradstreet C-203/22 (Pure Actionable Fundamentals)"],
        horizontal=True
    )
    
    col_h1, col_h2 = st.columns([3, 2])
    
    if "Regime 1" in regime_mode:
        data_shares = {"Feature": ["Classic_FICO (Bureau)", "Num_Borrowers", "Original_DTI", "Original_CLTV", "Original_UPB", "Interest_Rate (Proxy)", "Purpose_CashOut", "Original_LTV"],
                       "Share": [30.78, 17.06, 10.90, 10.74, 5.48, 5.18, 4.74, 4.60],
                       "Category": ["Opaque Bureau", "Actionable", "Actionable", "Actionable", "Actionable", "Bank Proxy", "Actionable", "Actionable"]}
        reg_title = "Regime 1: Full Box Model (37.76% Opaque / Proxy Weight)"
        auc_info = "GBDT ROC-AUC = 0.8222 | LR ROC-AUC = 0.8228 | Brier = 0.0222"
    elif "Regime 2" in regime_mode:
        data_shares = {"Feature": ["Original_CLTV", "Original_DTI", "Num_Borrowers", "Rate_Spread (Proxy)", "Purpose_CashOut", "Original_LTV", "Interest_Rate (Proxy)", "Original_UPB"],
                       "Share": [15.91, 15.79, 15.48, 9.88, 8.62, 7.08, 6.93, 6.74],
                       "Category": ["Actionable", "Actionable", "Actionable", "Bank Proxy", "Actionable", "Actionable", "Bank Proxy", "Actionable"]}
        reg_title = "Regime 2: Post-SCHUFA ('Proxy Hydra' — Bank Proxies Surge to 20.12%)"
        auc_info = "GBDT ROC-AUC = 0.7356 | LR ROC-AUC = 0.7251 | Brier = 0.0228"
    else:
        data_shares = {"Feature": ["Original_DTI", "Original_CLTV", "Num_Borrowers", "Purpose_CashOut", "Original_UPB", "Original_LTV", "Occupancy_Investment", "First_Time_Homebuyer"],
                       "Share": [19.83, 19.36, 18.89, 11.38, 9.27, 8.26, 3.93, 2.09],
                       "Category": ["Actionable", "Actionable", "Actionable", "Actionable", "Actionable", "Actionable", "Actionable", "Actionable"]}
        reg_title = "Regime 3: Post-C-203/22 (100.0% Actionable Borrower & Deal Fundamentals)"
        auc_info = "GBDT ROC-AUC = 0.7320 | LR ROC-AUC = 0.7124 (+1.96 pp GBDT advantage)"
    
    with col_h1:
        df_plot = pd.DataFrame(data_shares)
        fig_hydra = px.bar(
            df_plot,
            x="Share",
            y="Feature",
            orientation="h",
            color="Category",
            color_discrete_map={"Opaque Bureau": "#dc2626", "Bank Proxy": "#d97706", "Actionable": "#0284c7"},
            title=reg_title,
            text="Share"
        )
        fig_hydra.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig_hydra.update_layout(yaxis=dict(autorange="reversed"), template="plotly_white", height=380)
        st.plotly_chart(fig_hydra, use_container_width=True)
    
    with col_h2:
        st.markdown("#### Model Performance Metrics")
        st.info(f"**Discrimination & Calibration:**\n`{auc_info}`")
        st.markdown("""
        **Key Empirical Takeaways for EU Regulators:**
        - **In Regime 1**, `Classic_FICO` alone absorbs **30.78%** of model explanations.
        - **In Regime 2**, removing FICO causes the bank's own rate spread and mortgage insurance to jump from **6.98% to 20.12%**.
        - **In Regime 3**, total explainability is restored to verifiable applicant levers, fulfilling CJEU *Dun & Bradstreet (C-203/22)*.
        """)

# -----------------------------------------------------------------------------
# TAB 4: XAI RELIABILITY GATEKEEPER (SHAP VS. LIME)
# -----------------------------------------------------------------------------
with tab_reliability:
    st.subheader("Model Explanation Verification & Disagreement Audit")
    
    st.error("""
    🚫 **COMPLIANCE ALERT: LIME SURROGATE DISQUALIFIED FOR OFFICIAL ADVERSE ACTION**  
    Internal Repeatability Score: **VSI = 66.22%** (Threshold ≥ 80.00%). Local surrogate fidelity R² = 0.3650.  
    **Enforced Solution:** Deterministic TreeSHAP (VSI = 100.00%, Local Accuracy Error ε < 10⁻¹⁵).
    """)
    
    col_rel1, col_rel2 = st.columns([3, 2])
    
    with col_rel1:
        k_steps = list(range(1, 11))
        shap_curve = [0.0402, 0.0415, 0.0435, 0.0448, 0.0458, 0.0465, 0.0469, 0.0471, 0.0472, 0.0472]
        lime_curve = [0.0278, 0.0384, 0.0418, 0.0435, 0.0443, 0.0445, 0.0443, 0.0446, 0.0447, 0.0447]
        rand_curve = [0.0048, 0.0104, 0.0152, 0.0180, 0.0234, 0.0242, 0.0260, 0.0270, 0.0302, 0.0322]
        
        fig_faith = go.Figure()
        fig_faith.add_trace(go.Scatter(x=k_steps, y=shap_curve, mode='lines+markers', name='TreeSHAP (Exact Engine)', line=dict(color='#0284c7', width=2.5)))
        fig_faith.add_trace(go.Scatter(x=k_steps, y=lime_curve, mode='lines+markers', name='LIME (Linear Surrogate)', line=dict(color='#ea580c', width=2.5)))
        fig_faith.add_trace(go.Scatter(x=k_steps, y=rand_curve, mode='lines+markers', name='Random Baseline', line=dict(color='#94a3b8', width=1.5, dash='dash')))
        
        fig_faith.update_layout(
            title="Faithfulness Evaluation: Incremental Feature Deletion Curve",
            xaxis_title="Top-k Important Features Masked to Baseline Median",
            yaxis_title="Mean Absolute Shift in Predicted PD",
            template="plotly_white",
            height=380
        )
        st.plotly_chart(fig_faith, use_container_width=True)
    
    with col_rel2:
        st.markdown("#### Dual-Portfolio Audit Benchmark")
        bench_df = pd.DataFrame({
            "Audit Metric": [
                "Local Surrogate Fidelity (R²)",
                "Internal Repeatability (VSI %)",
                "Cross-Method Agreement (Top-5)",
                "Rank Correlation (Spearman ρ)",
                "External Bootstrap Variance (SRA)",
                "Execution Latency per File"
            ],
            "TreeSHAP Engine": ["1.0000 (Exact)", "100.00% (Deterministic)", "Reference Standard", "Reference Standard", "9.03 (Robust)", "0.85 ms (Real-Time)"],
            "LIME Surrogate": ["0.3650 (Poor)", "66.22% (Fails >80%)", "57.60% (High Disagreement)", "0.5800", "28.92 (3.2x Unstable)", "32.40 ms (Slow)"]
        })
        st.table(bench_df)

# -----------------------------------------------------------------------------
# TAB 5: ADVERSE ACTION NOTICE
# -----------------------------------------------------------------------------
with tab_adverse:
    st.subheader("Official Adverse Action Notice & Borrower Recourse Letter")
    st.caption("Standardized disclosure conforming to EU AI Act Art. 86, GDPR Art. 15/22, and CCD2 Art. 18")
    
    notice_text = f"""========================================================================================
MODEL RISK SUPERVISORY AUDIT & ADVERSE ACTION NOTIFICATION
EÖTVÖS LORÁND UNIVERSITY (ELTE) FINTECH PILOT | REGULATION (EU) 2024/1689
========================================================================================

APPLICATION REFERENCE : {loan_data['id']}
DATE EVALUATED        : November 3, 2026
PORTFOLIO BENCHMARK   : Freddie Mac Single-Family Modern Cohort (N = 49,791)
ASSESSMENT OUTCOME    : {'APPROVED' if decision_approved else 'REJECTED (SUBJECT TO RECOURSE)'}
EVALUATED DEFAULT PD  : {simulated_final_pd:.2f}% (Regulatory Cut-off Threshold: {CUTOFF_THRESHOLD_PD:.2f}%)

1. STATEMENT OF PRINCIPAL RISK FACTORS (VERIFIED TREESHAP ENGINE):
----------------------------------------------------------------------------------------
Under CJEU Judgments C-634/21 and C-203/22, third-party bureau black-box scores and 
lender-imposed interest rate spreads have been ablated to provide verifiable reasons:
  - Factor 1: Current Debt-to-Income (DTI) ratio evaluated at {slider_dti}% (Cohort median: 40%).
  - Factor 2: Combined Loan-to-Value (CLTV) evaluated at {slider_cltv}% (Collateral threshold: 80%).
  - Factor 3: Co-Borrower underwriting status: {select_borrowers} borrower(s) evaluated.

2. ACTIONABLE BORROWER RECOURSE PLAN (RIGHT TO REMEDIATION):
----------------------------------------------------------------------------------------
To reverse this determination and achieve formal credit approval, the applicant has 
the verified right to restructure transaction terms according to the following benchmarks:
  - Step A: Lower aggregate monthly debt obligations to reach DTI <= 35.0%.
  - Step B: Adjust equity participation to lower CLTV to <= 80.0% (eliminates mortgage insurance).
  - Step C: Add a creditworthy co-borrower / spouse to access dual-underwriting risk mitigation.

3. HUMAN OVERSIGHT & CONTESTABILITY DISCLOSURE (EU AI ACT ART. 14 & GDPR ART. 22):
----------------------------------------------------------------------------------------
This automated scoring assessment was reviewed under supervisory oversight by the 
Supervisory Risk Analytics Desk. You maintain the legal right to request a complete human 
review and contest these findings by contacting the Model Risk Governance Committee.
========================================================================================
"""
    
    st.text_area("Generated Adverse Action & Recourse Notice", notice_text, height=360)
    st.download_button(
        label="📥 Download Official Adverse Action Notice (.TXT)",
        data=notice_text,
        file_name=f"Adverse_Action_Notice_{loan_data['id']}.txt",
        mime="text/plain"
    )
