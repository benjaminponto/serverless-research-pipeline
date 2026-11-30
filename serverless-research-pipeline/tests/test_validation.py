from src.data_validation import (find_formatting_issues, validate_dataset,
                                 validate_header, validate_record)

GOOD = {"sample_id": "GS-1", "site_name": "A", "latitude": "47.5", "longitude": "-92.6",
        "depth_m": "10", "rock_type": "granite", "collection_date": "2026-03-14"}


def test_valid_record_has_no_errors():
    assert validate_record(GOOD) == []


def test_latitude_out_of_range():
    assert any("latitude" in e for e in validate_record({**GOOD, "latitude": "95"}))


def test_negative_depth_rejected():
    assert "depth_m must be >= 0" in validate_record({**GOOD, "depth_m": "-1"})


def test_non_numeric_depth_rejected():
    assert any("not numeric" in e for e in validate_record({**GOOD, "depth_m": "abc"}))


def test_bad_date_rejected():
    assert any("date" in e for e in validate_record({**GOOD, "collection_date": "nope"}))


def test_future_date_rejected():
    assert "collection_date is in the future" in validate_record(
        {**GOOD, "collection_date": "2999-01-01"})


def test_missing_header_columns():
    assert validate_header(["sample_id"]) != []
    assert validate_header(list(GOOD)) == []


def test_formatting_issues_detected():
    issues = find_formatting_issues({**GOOD, "rock_type": " Granite", "collection_date": "03/14/2026"})
    assert len(issues) == 3


def test_dataset_split_and_duplicates():
    rows = [GOOD, {**GOOD}, {**GOOD, "sample_id": "GS-2", "depth_m": "x"}]
    valid, rejected = validate_dataset(rows)
    assert len(valid) == 1 and len(rejected) == 2
    assert rejected[0]["row"] == 2
