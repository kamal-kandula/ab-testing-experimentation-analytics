import pytest

from ab_testing_experimentation_analytics import core


def test_calculates_user_level_conversion_rates_and_lift():
    rows = [
        {"user_id": "c1", "variant": "control", "converted": False},
        {"user_id": "c2", "variant": "control", "converted": True},
        {"user_id": "t1", "variant": "treatment", "converted": True},
        {"user_id": "t2", "variant": "treatment", "converted": True},
    ]
    result = core.analyze(rows)
    assert result["status"] == "calculated"
    assert result["control"]["conversion_rate"] == 0.5
    assert result["treatment"]["conversion_rate"] == 1.0
    assert result["absolute_lift"] == 0.5
    assert result["relative_lift"] == 1.0


def test_insufficient_data_returns_explicit_status():
    assert core.analyze([])["status"] == "insufficient_data"


def test_zero_control_rate_has_no_relative_lift():
    rows = [
        {"user_id": "c1", "variant": "control", "converted": False},
        {"user_id": "t1", "variant": "treatment", "converted": True},
    ]
    assert core.analyze(rows)["relative_lift"] is None


def test_duplicate_users_within_variant_are_rejected():
    row = {"user_id": "u1", "variant": "control", "converted": False}
    assert any("duplicates" in error for error in core.validate_records([row, row]))


@pytest.mark.parametrize("converted", [0, 1, "yes", None])
def test_conversion_flag_must_be_boolean(converted):
    row = {"user_id": "u1", "variant": "control", "converted": converted}
    assert any("boolean" in error for error in core.validate_records([row]))


def test_invalid_variant_is_rejected():
    row = {"user_id": "u1", "variant": "holdout", "converted": False}
    with pytest.raises(ValueError):
        core.analyze([row])


def test_unhashable_variant_is_reported_not_raised():
    errors = core.validate_records([{"user_id": "u1", "variant": [], "converted": False}])
    assert any("variant" in error for error in errors)


def test_calculates_two_proportion_test_and_confidence_interval():
    rows = []
    for index in range(100):
        rows.append({"user_id": f"c{index}", "variant": "control", "converted": index < 10})
        rows.append({"user_id": f"t{index}", "variant": "treatment", "converted": index < 20})
    inference = core.analyze(rows)["inference"]
    assert inference["method"].startswith("two-sided pooled two-proportion")
    assert 0 <= inference["p_value"] <= 1
    assert len(inference["absolute_lift_95ci"]) == 2
    assert inference["absolute_lift_95ci"][0] < inference["absolute_lift_95ci"][1]
    assert inference["statistically_significant_at_0_05"] is True


def test_user_cannot_be_assigned_to_both_experiment_arms():
    rows = [
        {"user_id": "u1", "variant": "control", "converted": False},
        {"user_id": "u1", "variant": "treatment", "converted": True},
    ]
    assert any("across experiment arms" in error for error in core.validate_records(rows))
