import numpy as np
import pandas as pd
import pytest

from survey import analysis as a
from survey.generate import ITEMS, generate
from survey.report import run


@pytest.fixture(scope="module")
def data():
    raw = generate(800, 7)
    df, log = a.clean(raw)
    return raw, df, log


def test_generator_is_reproducible():
    pd.testing.assert_frame_equal(generate(100, 3), generate(100, 3))


def test_cleaning_removes_low_quality_responses(data):
    raw, df, log = data
    assert log["received"] == 800
    assert log["speeders"] > 0 and log["straight_liners"] > 0 and log["incomplete"] > 0
    assert len(df) == log["kept"] < 800
    assert (df.duration_sec >= a.SPEEDER_SECONDS).all()
    assert not df[list(ITEMS)].isna().any().any()
    assert not (df[list(ITEMS)].nunique(axis=1) == 1).any()


def test_nps_formula():
    # 2 promoters, 1 passive, 1 detractor -> 50% - 25% = 25
    assert a.nps(pd.Series([10, 9, 8, 3])) == pytest.approx(25)
    assert a.nps(pd.Series([10, 10])) == 100
    assert a.nps(pd.Series([0, 6])) == -100


def test_nps_ci_contains_estimate(data):
    _, df, _ = data
    lo, hi = a.nps_ci(df.nps, n_boot=500)
    assert lo <= a.nps(df.nps) <= hi


def test_mean_ci_known_values():
    m, lo, hi = a.mean_ci(pd.Series([2, 4, 4, 4, 6]))
    assert m == 4
    assert lo < 4 < hi and hi - 4 == pytest.approx(4 - lo)


def test_cronbach_alpha_perfectly_consistent_items():
    x = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [1, 2, 3, 4, 5], "c": [1, 2, 3, 4, 5]})
    assert a.cronbach_alpha(x, ["a", "b", "c"]) == pytest.approx(1.0)


def test_cronbach_alpha_on_survey_is_acceptable(data):
    _, df, _ = data
    assert 0.5 < a.cronbach_alpha(df, list(ITEMS)) < 1


def test_built_in_effects_are_found(data):
    _, df, _ = data
    drivers = a.key_drivers(df)
    assert drivers.iloc[0]["item"] == "sat_fees"           # strongest driver by construction
    assert a.item_summary(df).iloc[-1]["item"] == "sat_fees"  # lowest rated by construction
    assert a.channel_by_age(df)["p"] < 0.001                 # channel depends on age
    mw = a.app_rating_digital_vs_branch(df)
    assert mw["rank_biserial"] > 0


def test_cramers_v_range(data):
    _, df, _ = data
    assert 0 <= a.channel_by_age(df)["cramers_v"] <= 1


def test_comment_coding(data):
    _, df, _ = data
    themes = a.code_comments(df)
    assert set(themes.theme) == set(a.THEME_KEYWORDS)
    assert themes.comments.sum() > 0
    assert themes.iloc[0]["theme"] == "Fees & transparency"


def test_run_writes_outputs(tmp_path):
    r = run(tmp_path / "out", tmp_path / "tab")
    assert (tmp_path / "out" / "report.md").exists()
    assert (tmp_path / "out" / "charts" / "key_drivers.png").exists()
    long = pd.read_csv(tmp_path / "tab" / "survey_long.csv")
    assert len(long) == r["log"]["kept"] * len(ITEMS)
    assert set(long.columns) >= {"respondent_id", "segment", "item", "rating", "statement"}
