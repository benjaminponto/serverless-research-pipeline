"""Validation rules for geological sample records."""
from datetime import date, datetime
from typing import Dict, List, Tuple

REQUIRED_COLUMNS = [
    "sample_id", "site_name", "latitude", "longitude",
    "depth_m", "rock_type", "collection_date",
]
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y")


def parse_date(value: str) -> date:
    """Parse a date in a supported format or raise ValueError."""
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unsupported date format: {value!r}")


def validate_header(fieldnames: List[str]) -> List[str]:
    """Return a list of missing required columns."""
    present = {f.strip().lower() for f in fieldnames or []}
    return [c for c in REQUIRED_COLUMNS if c not in present]


def validate_record(record: Dict[str, str]) -> List[str]:
    """Return a list of error messages for one record (empty list = valid)."""
    errors: List[str] = []

    def get(name):
        value = record.get(name)
        return "" if value is None else str(value).strip()

    for col in ("sample_id", "site_name", "rock_type"):
        if not get(col):
            errors.append(f"{col} is missing")

    for col, low, high in (("latitude", -90, 90), ("longitude", -180, 180)):
        raw = get(col)
        if not raw:
            errors.append(f"{col} is missing")
            continue
        try:
            num = float(raw)
            if not low <= num <= high:
                errors.append(f"{col} {num} out of range [{low}, {high}]")
        except ValueError:
            errors.append(f"{col} is not numeric: {raw!r}")

    raw = get("depth_m")
    if not raw:
        errors.append("depth_m is missing")
    else:
        try:
            if float(raw) < 0:
                errors.append("depth_m must be >= 0")
        except ValueError:
            errors.append(f"depth_m is not numeric: {raw!r}")

    raw = get("collection_date")
    if not raw:
        errors.append("collection_date is missing")
    else:
        try:
            if parse_date(raw) > date.today():
                errors.append("collection_date is in the future")
        except ValueError as exc:
            errors.append(str(exc))

    return errors


def find_formatting_issues(record: Dict[str, str]) -> List[str]:
    """Flag formatting inconsistencies that cleaning will normalize."""
    issues: List[str] = []
    for key, value in record.items():
        if isinstance(value, str) and value != value.strip():
            issues.append(f"{key} has leading/trailing whitespace")
    rock = (record.get("rock_type") or "").strip()
    if rock and rock != rock.lower():
        issues.append("rock_type is not lowercase")
    raw_date = (record.get("collection_date") or "").strip()
    if raw_date:
        try:
            datetime.strptime(raw_date, "%Y-%m-%d")
        except ValueError:
            issues.append("collection_date is not ISO format (YYYY-MM-DD)")
    return issues


def validate_dataset(rows: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], List[Dict]]:
    """Split rows into (valid_rows, rejected) where rejected carries row number and errors.

    Row numbers are 1-based data rows (header excluded). Duplicate sample_ids
    after the first occurrence are rejected.
    """
    valid, rejected, seen = [], [], set()
    for i, row in enumerate(rows, start=1):
        errors = validate_record(row)
        sid = (row.get("sample_id") or "").strip()
        if sid and sid in seen:
            errors.append(f"duplicate sample_id: {sid}")
        if errors:
            rejected.append({"row": i, "record": row, "errors": errors})
        else:
            seen.add(sid)
            valid.append(row)
    return valid, rejected
