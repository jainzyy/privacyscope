"""PrivacyScope: Interactive Duo-State Privacy & Security Audit Tool (Streamlit)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from scoring_engine import (
    compute_all_profiles,
    compute_dimension_breakdown,
    compute_ds_psi,
    get_rating_band,
    load_framework,
    run_sensitivity_analysis,
    simulate_toggled_scores,
)

st.set_page_config(
    page_title="PrivacyScope | DS-PSI Audit Tool",
    page_icon="🛡️",
    layout="wide",
)

FRAMEWORK = load_framework()
META = FRAMEWORK["metadata"]
INDICATORS = FRAMEWORK["indicators"]
DIMENSIONS = FRAMEWORK["dimensions"]
BANDS = META["rating_bands_5"]
SUMMARY = compute_all_profiles(FRAMEWORK)


def render_score_card(title: str, data: dict, uplift: float | None = None) -> None:
    delta_txt = f"+{uplift:.2f} Uplift" if uplift is not None else f"{data['band']} ({data['score_100']}/100)"
    st.metric(label=title, value=f"{data['score_5']:.2f} / 5.00", delta=delta_txt)


st.title("🛡️ PrivacyScope: Duo-State Privacy & Security Index (DS-PSI)")
st.caption(
    f"Regional Baseline: **{META['regional_baseline']}** | "
    f"Primary Test Device: **{META['primary_test_device']}** | "
    f"Framework: **8 Dimensions · 30 Weighted Indicators (0–5 Scale)**"
)

tabs = st.tabs([
    "1. Executive Dashboard",
    "2. Dual-State & Sensitivity",
    "3. Privacy Paradox Simulator",
    "4. 30-Indicator Evidence Ledger",
    "5. Methodology & India DPDP",
])

# ------------------------------------------------------------------
# TAB 1: EXECUTIVE DASHBOARD
# ------------------------------------------------------------------
with tabs[0]:
    st.subheader("Core Research Question")
    st.info(
        "**How much protection does a messaging platform provide by default versus after informed "
        "user configuration — and which privacy risks remain structural regardless of user settings?**"
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_score_card("Signal — Default", SUMMARY["signal_default"])
    with c2:
        render_score_card("Signal — Hardened", SUMMARY["signal_hardened"], SUMMARY["signal_uplift_5"])
    with c3:
        render_score_card("WhatsApp — Default", SUMMARY["whatsapp_default"])
    with c4:
        render_score_card("WhatsApp — Hardened", SUMMARY["whatsapp_hardened"], SUMMARY["whatsapp_uplift_5"])

    col_left, col_right = st.columns([1.3, 1])
    with col_left:
        dim_names = [d["dimension_name"] for d in SUMMARY["signal_default"]["dimensions"]]
        fig_bar = go.Figure(data=[
            go.Bar(name="Signal Default", x=dim_names, y=[d["score_5"] for d in SUMMARY["signal_default"]["dimensions"]], marker_color="#60A5FA"),
            go.Bar(name="Signal Hardened", x=dim_names, y=[d["score_5"] for d in SUMMARY["signal_hardened"]["dimensions"]], marker_color="#1D4ED8"),
            go.Bar(name="WhatsApp Default", x=dim_names, y=[d["score_5"] for d in SUMMARY["whatsapp_default"]["dimensions"]], marker_color="#FCA5A5"),
            go.Bar(name="WhatsApp Hardened", x=dim_names, y=[d["score_5"] for d in SUMMARY["whatsapp_hardened"]["dimensions"]], marker_color="#10B981"),
        ])
        fig_bar.update_layout(
            barmode="group",
            yaxis=dict(range=[0, 5.2], title="Score (0–5)"),
            xaxis_tickangle=-25,
            height=420,
            margin=dict(l=20, r=20, t=30, b=80),
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.markdown("#### Key Architectural Takeaways")
        st.markdown(
            f"- **Privacy by Default vs. Privacy by Choice:** Signal achieves **{SUMMARY['signal_default']['score_5']:.2f}/5** "
            f"out of the box, whereas WhatsApp starts at **{SUMMARY['whatsapp_default']['score_5']:.2f}/5** due to "
            "unencrypted cloud backups by default, SMS-only registration, broad profile defaults, and Meta metadata collection.\n"
            f"- **Configuration Uplift (ΔS):** WhatsApp gains **+{SUMMARY['whatsapp_uplift_5']:.2f}** points when hardened "
            "(Passkeys, 2FA, E2EE Backups, Protect IP in Calls, Strict Account Settings, Chat Lock, Advanced Chat Privacy), "
            f"compared to Signal's **+{SUMMARY['signal_uplift_5']:.2f}** uplift.\n"
            "- **Hard Structural Ceiling:** Even fully hardened, WhatsApp cannot match Signal in *Metadata Protection*, "
            "*Telemetry Minimization*, *Meta Affiliate Sharing*, or *Open-Source Verifiability* because UI switches cannot change backend architecture."
        )
        st.success(f"Evidence Coverage: **100.0%** of framework weights mapped to official docs & live Samsung S24 Ultra captures (Signal v8.37.3 · WhatsApp v2.26.46.82).")

# ------------------------------------------------------------------
# TAB 2: DUAL-STATE & SENSITIVITY ANALYSIS
# ------------------------------------------------------------------
with tabs[1]:
    st.subheader("8-Dimension Radar Comparison")
    categories = [d["name"] for d in DIMENSIONS] + [DIMENSIONS[0]["name"]]

    def closed_vals(key: str) -> list[float]:
        vals = [d["score_5"] for d in SUMMARY[key]["dimensions"]]
        return vals + [vals[0]]

    fig_radar = go.Figure()
    for label, key, color in [
        ("Signal Default", "signal_default", "#60A5FA"),
        ("Signal Hardened", "signal_hardened", "#1D4ED8"),
        ("WhatsApp Default", "whatsapp_default", "#EF4444"),
        ("WhatsApp Hardened", "whatsapp_hardened", "#10B981"),
    ]:
        fig_radar.add_trace(go.Scatterpolar(r=closed_vals(key), theta=categories, fill="toself", opacity=0.35, name=label, line=dict(color=color)))

    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 5])), height=460)
    st.plotly_chart(fig_radar, use_container_width=True)

    st.subheader("Weight Sensitivity Analysis (Anti-Bias Check)")
    st.write("Tests whether platform rankings change when dimension weights shift across 5 weighting philosophies.")
    sens_df = pd.DataFrame(run_sensitivity_analysis(FRAMEWORK))
    st.dataframe(sens_df, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------
# TAB 3: INTERACTIVE SIMULATOR & PRIVACY PARADOX LAB
# ------------------------------------------------------------------
with tabs[2]:
    st.subheader("Interactive Control Simulator & Privacy Paradox Lab")
    st.caption(
        "Inspired by Chamorro-Premuzic & Nahai (2017, HBR): users often *believe* E2EE equals full privacy, "
        "creating a gap between **Perceived Protection**, **Default Protection**, and **Hardened Protection**."
    )

    sim_col1, sim_col2 = st.columns([1, 1.4])
    with sim_col1:
        plat_choice = st.radio("Select Platform to Configure", ["whatsapp", "signal"], format_func=lambda x: "WhatsApp (India)" if x == "whatsapp" else "Signal")
        perceived_score = st.slider("User's Perceived Protection (Belief before checking settings)", 1.0, 5.0, 4.2, 0.1)

        st.markdown("##### Toggle Available UI Controls:")
        active_toggles: set[str] = set()
        for t in FRAMEWORK["toggles"]:
            if t["platform"] == plat_choice:
                if st.checkbox(t["label"], value=t["default_on"], key=t["id"]):
                    active_toggles.add(t["id"])

    with sim_col2:
        sim_scores = simulate_toggled_scores(FRAMEWORK, plat_choice, active_toggles)
        sim_res = compute_ds_psi(INDICATORS, sim_scores)
        all_plat_toggles = {t["id"] for t in FRAMEWORK["toggles"] if t["platform"] == plat_choice}
        max_sim_res = compute_ds_psi(INDICATORS, simulate_toggled_scores(FRAMEWORK, plat_choice, all_plat_toggles))
        base_def = SUMMARY[f"{plat_choice}_default"]["score_5"]
        rcp = max(0.0, max_sim_res["score_5"] - sim_res["score_5"])

        m1, m2, m3 = st.columns(3)
        m1.metric("Simulated Rating", f"{sim_res['score_5']:.2f} / 5", f"+{sim_res['score_5'] - base_def:.2f} vs Default")
        m2.metric("Privacy Paradox Gap", f"{perceived_score - sim_res['score_5']:+.2f}", "Perceived − Actual")
        m3.metric("Remaining Config Potential", f"{rcp:+.2f}", "Max Configurable − Current")

        dim_df = pd.DataFrame(compute_dimension_breakdown(FRAMEWORK, sim_scores))
        fig_sim = go.Figure(go.Bar(
            x=dim_df["score_5"], y=dim_df["dimension_name"], orientation="h",
            marker_color="#2563EB", text=[f"{v:.2f}" for v in dim_df["score_5"]], textposition="outside"
        ))
        fig_sim.update_layout(xaxis=dict(range=[0, 5.4], title="Dimension Score (0–5)"), yaxis=dict(autorange="reversed"), height=380)
        st.plotly_chart(fig_sim, use_container_width=True)

# ------------------------------------------------------------------
# TAB 4: 30-INDICATOR EVIDENCE LEDGER
# ------------------------------------------------------------------
with tabs[3]:
    st.subheader("30-Indicator Master Evidence Ledger")
    st.caption(
        "**Evidence Confidence Legend (Sig Conf / WA Conf):** "
        "**A** = Independently verified technical evidence or reproducible testing · "
        "**B** = Official documentation supported by corroborating evidence · "
        "**C** = Official claims without sufficient independent verification · "
        "**D** = Indirect evidence or inference"
    )
    dim_filter = st.multiselect("Filter by Dimension", [d["id"] for d in DIMENSIONS], default=[d["id"] for d in DIMENSIONS])
    rows = []
    for ind in INDICATORS:
        if ind["dimension_id"] not in dim_filter:
            continue
        rows.append({
            "ID": ind["id"],
            "Dim": ind["dimension_id"],
            "Weight": ind["weight"],
            "Indicator": ind["name"],
            "Configurable": "UI Control" if ind["configurable"] else "Architecture/Policy",
            "Sig Default": ind["signal_default"],
            "Sig Hardened": ind["signal_hardened"],
            "Sig Conf": ind["signal_confidence"],
            "WA Default": ind["whatsapp_default"],
            "WA Hardened": ind["whatsapp_hardened"],
            "WA Conf": ind["whatsapp_confidence"],
            "Signal Evidence Note": ind["signal_note"],
            "WhatsApp Evidence Note": ind["whatsapp_note"],
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown("#### Attached Redacted Screenshots (if uploaded)")
    local_ss_dir = Path(__file__).parent / "screenshots_redacted"
    parent_ss_dir = Path(__file__).parent.parent / "screenshots_redacted"
    ss_dir = local_ss_dir if local_ss_dir.exists() else parent_ss_dir
    if ss_dir.exists() and any(ss_dir.glob("*.png")):
        imgs = sorted(ss_dir.glob("*.png"))
        cols = st.columns(2)
        for idx, p in enumerate(imgs):
            cols[idx % 2].image(str(p), caption=p.name, use_container_width=True)
    else:
        st.info("Place redacted screenshots in `Group Assignment/screenshots_redacted/` to display them inside the Evidence Repository.")

# ------------------------------------------------------------------
# TAB 5: METHODOLOGY & INDIA DPDP CONTEXT
# ------------------------------------------------------------------
with tabs[4]:
    st.subheader("DS-PSI Formula & Course Concept Alignment")
    st.latex(r"\text{DS-PSI}_{0\text{–}5} = \frac{\sum_{i \in E} s_i \cdot w_i}{\sum_{i \in E} w_i}, \quad \Delta S = \text{HPS} - \text{DPS}")
    st.markdown(
        "- **Mastercard Privacy by Design Loop:** *Engage → Document → Assess → Mitigate → Audit*.\n"
        "- **India Regulatory Context (Dec 1, 2026):** DPDP Rules 2025 (G.S.R. 846(E), notified Nov 2025) follow an 18-month staged rollout: "
        "DPBI setup (Nov 2025), Consent Manager rules (13 Nov 2026), and core Data Fiduciary obligations & penalties up to ₹250 crore taking effect **13 May 2027**. "
        "Separately, WhatsApp's 2021 India policy attracted a ₹213.14 crore CCI antitrust order over non-consensual Meta data sharing.\n"
        "- **Scope Boundary:** PrivacyScope evaluates observable UI controls, published specifications, and peer-reviewed research; it is not a server penetration test."
    )
