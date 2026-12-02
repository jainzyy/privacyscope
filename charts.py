"""Publication-quality chart generator for PrivacyScope report & tool."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

from scoring_engine import compute_all_profiles, load_framework, run_sensitivity_analysis


def generate_report_charts(out_dir: Path) -> dict[str, Path]:
    """Generate high-DPI PNG charts from live DS-PSI scoring outputs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    fw = load_framework()
    summary = compute_all_profiles(fw)
    sens = run_sensitivity_analysis(fw)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
    })

    # 1. Duo-State Overall & Uplift Comparison Bar Chart
    fig, ax = plt.subplots(figsize=(6.8, 3.2), dpi=300)
    labels = ["Signal", "WhatsApp"]
    defaults = [summary["signal_default"]["score_5"], summary["whatsapp_default"]["score_5"]]
    hardened = [summary["signal_hardened"]["score_5"], summary["whatsapp_hardened"]["score_5"]]
    x = np.arange(len(labels))
    width = 0.30

    b1 = ax.bar(x - width / 2, defaults, width, label="Default Profile (New User)", color="#64748B", edgecolor="#334155")
    b2 = ax.bar(x + width / 2, hardened, width, label="Hardened Profile (Configured)", color="#1D4ED8", edgecolor="#1E3A8A")

    ax.set_ylim(0, 5.8)
    ax.set_ylabel("DS-PSI Rating (out of 5.0)", fontsize=9.5, fontweight="bold")
    ax.set_title("Duo-State Privacy & Security Index (DS-PSI): Default vs. Hardened", fontsize=10.5, fontweight="bold", pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.2f}/5", xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    ax.text(0.0, 5.25, f"Uplift: +{summary['signal_uplift_5']:.2f}", ha="center", fontsize=8.5, color="#1E3A8A", fontweight="bold")
    ax.text(1.0, 3.95, f"Uplift: +{summary['whatsapp_uplift_5']:.2f} (Privacy Paradox Gap)", ha="center", fontsize=8.5, color="#B91C1C", fontweight="bold")

    fig.tight_layout()
    overview_path = out_dir / "ds_psi_overview.png"
    fig.savefig(overview_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 2. Dimension-by-Dimension Grouped Comparison (8 Dimensions)
    dims_sd = {d["dimension_id"]: d["score_5"] for d in summary["signal_default"]["dimensions"]}
    dims_sh = {d["dimension_id"]: d["score_5"] for d in summary["signal_hardened"]["dimensions"]}
    dims_wd = {d["dimension_id"]: d["score_5"] for d in summary["whatsapp_default"]["dimensions"]}
    dims_wh = {d["dimension_id"]: d["score_5"] for d in summary["whatsapp_hardened"]["dimensions"]}

    dim_labels = [
        f"{d['dimension_name']} ({d['weight']}%)"
        for d in summary["signal_default"]["dimensions"]
    ]
    dim_ids = [d["dimension_id"] for d in summary["signal_default"]["dimensions"]]

    y = np.arange(len(dim_ids))
    h_bar = 0.2

    fig, ax = plt.subplots(figsize=(7.6, 4.5), dpi=300)
    ax.barh(y + 1.5 * h_bar, [dims_sd[k] for k in dim_ids], h_bar, label="Signal Default", color="#60A5FA")
    ax.barh(y + 0.5 * h_bar, [dims_sh[k] for k in dim_ids], h_bar, label="Signal Hardened", color="#1D4ED8")
    ax.barh(y - 0.5 * h_bar, [dims_wd[k] for k in dim_ids], h_bar, label="WhatsApp Default", color="#FCA5A5")
    ax.barh(y - 1.5 * h_bar, [dims_wh[k] for k in dim_ids], h_bar, label="WhatsApp Hardened", color="#10B981")

    ax.set_yticks(y)
    ax.set_yticklabels(dim_labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 5.3)
    ax.set_xlabel("Dimension Score (0–5 Scale)", fontsize=9, fontweight="bold")
    ax.set_title("8-Dimension DS-PSI Breakdown (Signal vs. WhatsApp)", fontsize=10.5, fontweight="bold", pad=26)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.legend(ncol=4, frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.09))

    fig.tight_layout()
    dims_path = out_dir / "ds_psi_dimensions.png"
    fig.savefig(dims_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. Weight Sensitivity Analysis Chart
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=300)
    short_names = [
        "Baseline\n(DS-PSI)",
        "Equal\nWeights",
        "Crypto &\nSecurity",
        "Metadata &\nGovernance",
        "User Control\n& Backups",
    ]
    x = np.arange(len(short_names))
    ax.plot(x, [r["signal_hardened"] for r in sens], marker="o", lw=2, label="Signal Hardened", color="#1D4ED8")
    ax.plot(x, [r["signal_default"] for r in sens], marker="s", lw=2, linestyle="--", label="Signal Default", color="#60A5FA")
    ax.plot(x, [r["whatsapp_hardened"] for r in sens], marker="^", lw=2, label="WhatsApp Hardened", color="#10B981")
    ax.plot(x, [r["whatsapp_default"] for r in sens], marker="d", lw=2, linestyle="--", label="WhatsApp Default", color="#EF4444")

    ax.set_ylim(1.2, 5.2)
    ax.set_xticks(x)
    ax.set_xticklabels(short_names, fontsize=8)
    ax.set_ylabel("DS-PSI (out of 5)", fontsize=8.5, fontweight="bold")
    ax.set_title("Sensitivity Analysis: Ranking Stability Across 5 Weighting Schemes", fontsize=10, fontweight="bold", pad=24)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(ncol=4, frameon=False, fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, 1.13))

    fig.tight_layout()
    sens_path = out_dir / "ds_psi_sensitivity.png"
    fig.savefig(sens_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {"overview": overview_path, "dimensions": dims_path, "sensitivity": sens_path}


if __name__ == "__main__":
    paths = generate_report_charts(Path(__file__).parent / "assets")
    for k, p in paths.items():
        print(k, p)
