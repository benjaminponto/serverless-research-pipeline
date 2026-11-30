"""Ingestion helpers: read CSV data from local files or Amazon S3."""
import csv
import io
from typing import Dict, List, Optional

Row = Dict[str, str]


def parse_csv_text(text: str) -> List[Row]:
    """Parse CSV text into a list of dict rows (all values kept as strings)."""
    reader = csv.DictReader(io.StringIO(text))
    return [dict(row) for row in reader]


def read_csv_file(path: str) -> List[Row]:
    """Read a local CSV file (handles a UTF-8 BOM)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return parse_csv_text(f.read())


def read_csv_from_s3(bucket: str, key: str, s3_client=None) -> List[Row]:
    """Read a CSV object from S3."""
    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")
    obj = s3_client.get_object(Bucket=bucket, Key=key)
    return parse_csv_text(obj["Body"].read().decode("utf-8-sig"))


def rows_to_csv_text(rows: List[Row], fieldnames: List[str]) -> str:
    """Serialize rows back to CSV text."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def write_text_to_s3(text: str, bucket: str, key: str,
                     content_type: str = "text/csv", s3_client: Optional[object] = None) -> None:
    """Write text content to S3."""
    if s3_client is None:
        import boto3

        s3_client = boto3.client("s3")
    s3_client.put_object(Bucket=bucket, Key=key, Body=text.encode("utf-8"),
                         ContentType=content_type)
