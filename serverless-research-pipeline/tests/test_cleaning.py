from src.data_cleaning import clean_dataset, clean_record
from src.data_ingestion import read_csv_file
from src.data_validation import validate_dataset


def test_clean_record_normalizes_fields():
    out = clean_record({" Sample_ID ": " gs-1 ", "rock_type": "  Red   GRANITE ",
                        "collection_date": "03/15/2026", "latitude": "47.5",
                        "longitude": "-92.6", "depth_m": "30.0"})
    assert out["sample_id"] == "GS-1"
    assert out["rock_type"] == "red granite"
    assert out["collection_date"] == "2026-03-15"
    assert out["latitude"] == "47.500000"
    assert out["depth_m"] == "30"


def test_invalid_values_left_for_validator():
    assert clean_record({"depth_m": "abc"})["depth_m"] == "abc"


def test_empty_rows_dropped():
    assert clean_dataset([{"a": ""}, {"a": "x"}]) == [{"a": "x"}]


def test_sample_data_end_to_end():
    rows = clean_dataset(read_csv_file("data/sample_data.csv"))
    valid, rejected = validate_dataset(rows)
    assert [r["sample_id"] for r in valid] == ["GS-001", "GS-002", "GS-003"]
    assert len(rejected) == 5
