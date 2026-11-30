"""Cleaning/normalization for geological sample records."""
from typing import Dict, List

from .data_validation import REQUIRED_COLUMNS, parse_date


def clean_record(record: Dict[str, str]) -> Dict[str, str]:
    """Normalize one record: trim whitespace, lowercase headers/rock type,
    uppercase sample IDs, ISO dates, and consistent numeric formatting."""
    cleaned = {
        (k or "").strip().lower(): (v.strip() if isinstance(v, str) else v)
        for k, v in record.items()
    }

    if cleaned.get("sample_id"):
        cleaned["sample_id"] = cleaned["sample_id"].upper()
    if cleaned.get("rock_type"):
        cleaned["rock_type"] = " ".join(cleaned["rock_type"].lower().split())

    for col in ("latitude", "longitude", "depth_m"):
        value = cleaned.get(col)
        if value:
            try:
                cleaned[col] = f"{float(value):.6g}" if col == "depth_m" else f"{float(value):.6f}"
            except ValueError:
                pass  # leave invalid values for the validator to reject

    if cleaned.get("collection_date"):
        try:
            cleaned["collection_date"] = parse_date(cleaned["collection_date"]).isoformat()
        except ValueError:
            pass

    return cleaned


def clean_dataset(rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Clean every row and drop rows that are completely empty."""
    cleaned = [clean_record(r) for r in rows]
    return [r for r in cleaned if any(v for v in r.values() if v)]


OUTPUT_COLUMNS = REQUIRED_COLUMNS
