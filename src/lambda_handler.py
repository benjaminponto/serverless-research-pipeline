"""AWS Lambda entry point: triggered when a CSV lands in s3://<bucket>/raw/.

Flow: ingest -> clean -> validate -> write processed/ (valid rows) and
rejected/ (JSON error report) back to the same bucket.
"""
import json
import logging
import os
import urllib.parse

from .data_cleaning import OUTPUT_COLUMNS, clean_dataset
from .data_ingestion import read_csv_from_s3, rows_to_csv_text, write_text_to_s3
from .data_validation import find_formatting_issues, validate_dataset, validate_header

logger = logging.getLogger()
logger.setLevel(logging.INFO)

RAW_PREFIX = os.environ.get("RAW_PREFIX", "raw/")
PROCESSED_PREFIX = os.environ.get("PROCESSED_PREFIX", "processed/")
REJECTED_PREFIX = os.environ.get("REJECTED_PREFIX", "rejected/")


def process_object(bucket: str, key: str, s3_client=None) -> dict:
    """Run the full pipeline for one S3 object and return a summary."""
    rows = read_csv_from_s3(bucket, key, s3_client)
    name = key[len(RAW_PREFIX):] if key.startswith(RAW_PREFIX) else os.path.basename(key)

    issues = sum(len(find_formatting_issues(r)) for r in rows)
    cleaned = clean_dataset(rows)

    missing = validate_header(list(cleaned[0].keys())) if cleaned else list(OUTPUT_COLUMNS)
    if missing:
        report = {"source": key, "error": f"missing required columns: {missing}"}
        write_text_to_s3(json.dumps(report, indent=2), bucket,
                         f"{REJECTED_PREFIX}{name}.errors.json", "application/json", s3_client)
        return {"key": key, "status": "rejected", "reason": report["error"]}

    valid, rejected = validate_dataset(cleaned)

    if valid:
        write_text_to_s3(rows_to_csv_text(valid, OUTPUT_COLUMNS), bucket,
                         f"{PROCESSED_PREFIX}{name}", s3_client=s3_client)
    if rejected:
        write_text_to_s3(json.dumps({"source": key, "rejected": rejected}, indent=2), bucket,
                         f"{REJECTED_PREFIX}{name}.errors.json", "application/json", s3_client)

    summary = {"key": key, "status": "processed", "total": len(rows),
               "valid": len(valid), "rejected": len(rejected),
               "formatting_issues_fixed": issues}
    logger.info(json.dumps(summary))
    return summary


def lambda_handler(event, context=None):
    """S3 event handler."""
    results = []
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        if not key.lower().endswith(".csv"):
            logger.info("Skipping non-CSV object %s", key)
            continue
        try:
            results.append(process_object(bucket, key))
        except Exception:  # keep the batch alive; log and surface the failure
            logger.exception("Failed processing s3://%s/%s", bucket, key)
            results.append({"key": key, "status": "error"})
    return {"statusCode": 200, "body": json.dumps(results)}
