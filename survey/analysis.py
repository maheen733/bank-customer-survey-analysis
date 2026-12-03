"""Cleaning and statistical analysis of the customer survey."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from .generate import ITEMS

SPEEDER_SECONDS = 120  # under 2 minutes for the whole questionnaire


# --- cleaning ----------------------------------------------------------------

def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Removes speeders, straight-liners and incomplete answers; returns data and a log."""
    items = list(ITEMS)
    speeders = df.duration_sec < SPEEDER_SECONDS
    straight = df[items].nunique(axis=1, dropna=True).eq(1) & df[items].notna().all(axis=1)
    missing = df[items + ["nps"]].isna().any(axis=1)
    keep = ~(speeders | straight | missing)
    log = {
        "received": len(df),
        "speeders": int(speeders.sum()),
        "straight_liners": int(straight.sum()),
        "incomplete": int(missing.sum()),
        "kept": int(keep.sum()),
    }
    out = df[keep].copy()
    out[items] = out[items].astype(int)
    return out, log


# --- descriptive statistics ----------------------------------------------------

def mean_ci(x: pd.Series, conf: float = 0.95) -> tuple[float, float, float]:
    x = x.dropna()
    m = x.mean()
    h = stats.sem(x) * stats.t.ppf((1 + conf) / 2, len(x) - 1)
    return m, m - h, m + h


def item_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, label in ITEMS.items():
        m, lo, hi = mean_ci(df[col])
        rows.append({"item": col, "statement": label, "mean": round(m, 2), "ci_low": round(lo, 2),
                     "ci_high": round(hi, 2), "top2_box_pct": round(100 * (df[col] >= 4).mean(), 1)})
    return pd.DataFrame(rows).sort_values("mean", ascending=False, ignore_index=True)


def nps(scores: pd.Series) -> float:
    """Net Promoter Score: % promoters (9-10) minus % detractors (0-6)."""
    s = scores.dropna()
    return 100 * ((s >= 9).mean() - (s <= 6).mean())


def nps_ci(scores: pd.Series, n_boot: int = 2000, seed: int = 1) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    s = scores.dropna().to_numpy()
    boots = [nps(pd.Series(rng.choice(s, len(s)))) for _ in range(n_boot)]
    return float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def nps_by(df: pd.DataFrame, group: str) -> pd.DataFrame:
    rows = []
    for g, sub in df.groupby(group):
        lo, hi = nps_ci(sub.nps)
        rows.append({group: g, "n": len(sub), "nps": round(nps(sub.nps), 1), "ci_low": round(lo, 1), "ci_high": round(hi, 1)})
    return pd.DataFrame(rows).sort_values("nps", ascending=False, ignore_index=True)


# --- inferential statistics ----------------------------------------------------

def cronbach_alpha(df: pd.DataFrame, cols: list[str]) -> float:
    """Internal consistency of a multi-item scale."""
    x = df[cols]
    k = len(cols)
    return k / (k - 1) * (1 - x.var(ddof=1).sum() / x.sum(axis=1).var(ddof=1))


def channel_by_age(df: pd.DataFrame) -> dict:
    """Chi-square test of independence with Cramér's V as effect size."""
    table = pd.crosstab(df.age_group, df.main_channel)
    chi2, p, dof, _ = stats.chi2_contingency(table)
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    return {"table": table, "chi2": chi2, "dof": dof, "p": p, "cramers_v": v}


def app_rating_digital_vs_branch(df: pd.DataFrame) -> dict:
    """Mann-Whitney U test (ordinal data) with rank-biserial correlation as effect size."""
    digital = df.loc[df.main_channel.isin(["App", "Online banking"]), "sat_app"]
    branch = df.loc[df.main_channel.isin(["Branch", "Phone"]), "sat_app"]
    u, p = stats.mannwhitneyu(digital, branch, alternative="two-sided")
    # positive = digital-first customers rate the app higher
    r = 2 * u / (len(digital) * len(branch)) - 1
    return {"n_digital": len(digital), "n_branch": len(branch), "median_digital": float(digital.median()),
            "median_branch": float(branch.median()), "u": u, "p": p, "rank_biserial": r}


def key_drivers(df: pd.DataFrame) -> pd.DataFrame:
    """Spearman correlation of each satisfaction item with the recommendation score."""
    rows = []
    for col, label in ITEMS.items():
        rho, p = stats.spearmanr(df[col], df.nps)
        rows.append({"item": col, "statement": label, "spearman_rho": round(rho, 2), "p": p,
                     "mean": round(df[col].mean(), 2)})
    return pd.DataFrame(rows).sort_values("spearman_rho", ascending=False, ignore_index=True)


# --- open comments (qualitative) -----------------------------------------------

THEME_KEYWORDS = {
    "Fees & transparency": ["fee", "fees"],
    "Mobile app": ["app"],
    "Branch service": ["branch", "staff", "waiting"],
    "Advice quality": ["advice", "advisor", "products i did not need"],
    "Security & fraud": ["phishing", "fraud", "two-factor", "safe"],
}


def code_comments(df: pd.DataFrame) -> pd.DataFrame:
    """Keyword-based first-pass coding of open comments; a researcher reviews the result."""
    texts = df.comment.fillna("").str.lower()
    answered = texts != ""
    rows = []
    for theme, words in THEME_KEYWORDS.items():
        hit = texts.apply(lambda t: any(w in t for w in words)) & answered
        rows.append({"theme": theme, "comments": int(hit.sum()), "share_of_comments_pct": round(100 * hit.sum() / answered.sum(), 1)})
    return pd.DataFrame(rows).sort_values("comments", ascending=False, ignore_index=True)
