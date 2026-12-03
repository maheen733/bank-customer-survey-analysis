"""Runs the full analysis and writes charts, a Markdown report and Tableau-ready CSV files."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import analysis as a  # noqa: E402
from .generate import ITEMS, generate  # noqa: E402

BLUE, GREY = "#1F4E79", "#9DB3C8"


def _fmt_p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"= {p:.3f}"


def _chart_items(summary: pd.DataFrame, path: Path) -> None:
    s = summary.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.barh(s.statement, s["mean"], color=BLUE,
            xerr=[s["mean"] - s.ci_low, s.ci_high - s["mean"]], capsize=3, ecolor=GREY)
    ax.set_xlim(1, 5)
    ax.set_xlabel("Mean agreement (1 = disagree, 5 = agree), with 95% CI")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _chart_drivers(drivers: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.scatter(drivers["mean"], drivers.spearman_rho, s=60, color=BLUE)
    for _, r in drivers.iterrows():
        ax.annotate(r.statement, (r["mean"], r.spearman_rho), textcoords="offset points", xytext=(6, 4), fontsize=8)
    ax.axvline(drivers["mean"].mean(), color=GREY, ls="--", lw=1)
    ax.axhline(drivers.spearman_rho.mean(), color=GREY, ls="--", lw=1)
    ax.margins(x=0.3)
    ax.set_xlabel("Performance (mean rating)")
    ax.set_ylabel("Importance (Spearman ρ with recommendation)")
    ax.set_title("Key driver matrix: low performance + high importance = fix first", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run(out_dir: str | Path = "output", tableau_dir: str | Path = "tableau", n: int = 800, seed: int = 7) -> dict:
    out, tab = Path(out_dir), Path(tableau_dir)
    (out / "charts").mkdir(parents=True, exist_ok=True)
    tab.mkdir(parents=True, exist_ok=True)

    raw = generate(n, seed)
    df, log = a.clean(raw)
    items = a.item_summary(df)
    drivers = a.key_drivers(df)
    by_segment = a.nps_by(df, "segment")
    chi = a.channel_by_age(df)
    mw = a.app_rating_digital_vs_branch(df)
    alpha = a.cronbach_alpha(df, list(ITEMS))
    themes = a.code_comments(df)
    overall = a.nps(df.nps)
    lo, hi = a.nps_ci(df.nps)

    _chart_items(items, out / "charts" / "item_means.png")
    _chart_drivers(drivers, out / "charts" / "key_drivers.png")

    # Tableau-ready files: one tidy (long) table plus respondent-level data.
    raw.to_csv(tab / "survey_raw.csv", index=False)
    df.to_csv(tab / "survey_clean.csv", index=False)
    long = df.melt(id_vars=["respondent_id", "segment", "age_group", "main_channel", "nps"],
                   value_vars=list(ITEMS), var_name="item", value_name="rating")
    long["statement"] = long["item"].map(ITEMS)
    long.to_csv(tab / "survey_long.csv", index=False)
    drivers.to_csv(tab / "key_drivers.csv", index=False)

    top_driver = drivers.iloc[0]
    weakest = items.iloc[-1]
    md = [
        "# Customer survey – results (fictional data)",
        "",
        "## Summary",
        "",
        f"- **Recommendation (NPS): {overall:.0f}** (95% CI {lo:.0f} to {hi:.0f}), based on {log['kept']} valid responses.",
        f"- **Weakest area:** \"{weakest.statement}\" (mean {weakest['mean']}, {weakest.top2_box_pct}% agree).",
        f"- **Strongest driver of recommendation:** \"{top_driver.statement}\" (Spearman ρ = {top_driver.spearman_rho}). "
        "Low performance on an important driver makes it the first lever to improve.",
        f"- **Digital-first customers rate the app higher** (median {mw['median_digital']:.0f} vs {mw['median_branch']:.0f}; "
        f"Mann-Whitney U, p {_fmt_p(mw['p'])}, rank-biserial r = {mw['rank_biserial']:.2f}).",
        f"- **Preferred channel depends on age** (χ²({chi['dof']}) = {chi['chi2']:.1f}, p {_fmt_p(chi['p'])}, Cramér's V = {chi['cramers_v']:.2f}).",
        "",
        "## Data quality",
        "",
        f"{log['received']} responses received; removed {log['speeders']} speeders (under {a.SPEEDER_SECONDS} s), "
        f"{log['straight_liners']} straight-liners and {log['incomplete']} incomplete responses (one response can fall in several groups). "
        f"{log['kept']} kept. Satisfaction scale reliability: Cronbach's α = {alpha:.2f}.",
        "",
        "## Satisfaction items",
        "",
        "![Item means](charts/item_means.png)",
        "",
        items.to_markdown(index=False),
        "",
        "## Key drivers of recommendation",
        "",
        "![Key driver matrix](charts/key_drivers.png)",
        "",
        drivers.assign(p=drivers.p.map(lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}")).to_markdown(index=False),
        "",
        "## NPS by segment",
        "",
        by_segment.to_markdown(index=False),
        "",
        "Overlapping confidence intervals mean differences between segments should not be over-interpreted.",
        "",
        "## Main channel by age group (counts)",
        "",
        chi["table"].to_markdown(),
        "",
        "## Open comments: themes",
        "",
        "First-pass keyword coding; in a real study a researcher would read and refine these codes.",
        "",
        themes.to_markdown(index=False),
        "",
        "## Limitations",
        "",
        "- The data is synthetic, so the findings illustrate the method, not real customer opinion.",
        "- Correlation-based driver analysis shows association, not causation.",
        "- Likert items are ordinal; means are reported for readability, and the group comparison uses a rank-based test.",
        "",
    ]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8")
    return {"log": log, "nps": overall, "alpha": alpha, "top_driver": top_driver["item"], "weakest": weakest["item"],
            "chi_p": chi["p"], "mw_p": mw["p"]}
