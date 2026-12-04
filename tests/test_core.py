from ab_testing_experimentation_analytics import core

def test_validation_rejects_non_object_rows():
    assert core.validate_records(["bad"]) == ["record[0] must be an object"]

def test_analysis_handles_empty_input():
    result = core.analyze([])
    assert result is not None

def test_analysis_is_repeatable():
    sample = [{"record_id": "r1", "event_date": "2026-01-01"}]
    first = core.analyze(sample)
    second = core.analyze(sample)
    assert first == second
