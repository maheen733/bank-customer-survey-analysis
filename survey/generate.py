"""Synthetic customer survey of a fictional retail bank.

The data is invented. Effects are built in on purpose (for example, younger
customers rate the app higher, and fee transparency drives recommendation)
so the analysis has something realistic to find. A few low-quality responses
(speeders, straight-liners, missing answers) are added so data cleaning
matters, as it does with real panel data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ITEMS = {
    "sat_app": "Mobile app is easy to use",
    "sat_branch": "Branch staff are helpful",
    "sat_fees": "Fees are transparent",
    "sat_advice": "Advice fits my needs",
    "sat_security": "I feel my money and data are safe",
}
SEGMENTS = ["Student", "Young professional", "Family", "Retiree"]
AGE_BY_SEGMENT = {"Student": "18-24", "Young professional": "25-34", "Family": "35-54", "Retiree": "55+"}
CHANNELS = ["App", "Online banking", "Branch", "Phone"]

COMMENTS = {
    "fees": ["Fees are hard to understand", "Unexpected account fee last month", "Please explain the fees more clearly"],
    "app": ["The app crashes sometimes", "Love the new app design", "App login takes too long"],
    "branch": ["Branch closed near me", "Friendly staff in my branch", "Long waiting time in the branch"],
    "advice": ["Advisor understood my situation", "Got products I did not need", "Advice was too general"],
    "security": ["Worried about phishing messages", "Good fraud protection", "Two-factor login gives me confidence"],
}


def _likert(rng, mean, n):
    return np.clip(np.rint(rng.normal(mean, 0.9, n)), 1, 5).astype(int)


def generate(n: int = 800, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    segment = rng.choice(SEGMENTS, size=n, p=[0.18, 0.30, 0.32, 0.20])
    young = np.isin(segment, ["Student", "Young professional"])
    # General satisfaction shared by all items, so the scale is internally consistent.
    general = rng.normal(0, 0.6, n)

    channel = np.where(
        young,
        rng.choice(CHANNELS, size=n, p=[0.60, 0.25, 0.10, 0.05]),
        np.where(segment == "Retiree",
                 rng.choice(CHANNELS, size=n, p=[0.15, 0.25, 0.45, 0.15]),
                 rng.choice(CHANNELS, size=n, p=[0.35, 0.35, 0.20, 0.10])),
    )

    df = pd.DataFrame({
        "respondent_id": [f"R{i:04d}" for i in range(1, n + 1)],
        "segment": segment,
        "age_group": [AGE_BY_SEGMENT[s] for s in segment],
        "main_channel": channel,
        "sat_app": _likert(rng, np.where(young, 4.0, 3.3) + general, n),
        "sat_branch": _likert(rng, np.where(segment == "Retiree", 3.9, 3.4) + general, n),
        "sat_fees": _likert(rng, 2.9 + general, n),
        "sat_advice": _likert(rng, 3.3 + general, n),
        "sat_security": _likert(rng, 3.8 + general, n),
        "duration_sec": np.rint(rng.normal(420, 120, n)).clip(90).astype(int),
    })

    # Recommendation (NPS 0-10) is driven mostly by fees and advice.
    latent = (7.0 + 1.3 * (df.sat_fees - 3) + 0.9 * (df.sat_advice - 3) + 0.4 * (df.sat_app - 3)
              + 0.3 * (df.sat_security - 3) + 0.1 * (df.sat_branch - 3) + rng.normal(0, 1.3, n))
    df["nps"] = np.clip(np.rint(latent), 0, 10).astype(int)

    # Open comment for ~40 % of respondents, theme linked to their lowest-rated item.
    theme_of = {"sat_app": "app", "sat_branch": "branch", "sat_fees": "fees", "sat_advice": "advice", "sat_security": "security"}
    comments = []
    for _, row in df.iterrows():
        if rng.random() < 0.4:
            lowest = min(ITEMS, key=lambda c: row[c])
            comments.append(rng.choice(COMMENTS[theme_of[lowest]]))
        else:
            comments.append("")
    df["comment"] = comments

    # Low-quality responses: speeders, straight-liners and missing answers.
    bad = rng.choice(n, size=40, replace=False)
    df.loc[bad[:15], "duration_sec"] = rng.integers(40, 80, 15)
    for i in bad[15:30]:
        df.loc[i, list(ITEMS)] = 3
    for i in bad[30:]:
        df.loc[i, rng.choice(list(ITEMS))] = np.nan
    return df
