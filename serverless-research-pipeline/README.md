# Serverless Research Pipeline

An end-to-end serverless data pipeline built with a team of student researchers to process large volumes of daily geological research data using **AWS Lambda, Amazon S3, and Python**, with **GitHub Actions** CI/CD.

## How it works

```
raw/*.csv (S3 upload)
      │  S3 event
      ▼
 Lambda: lambda_handler.py
   1. ingest   (data_ingestion.py)  – read CSV from S3
   2. clean    (data_cleaning.py)   – trim, normalize case/dates/numbers
   3. validate (data_validation.py) – required fields, ranges, dates, duplicates
      │
      ├──► processed/<file>.csv            valid, cleaned records
      └──► rejected/<file>.csv.errors.json rejected rows with reasons
```

### Validation rules
| Field | Rule |
|---|---|
| `sample_id`, `site_name`, `rock_type` | required |
| `latitude` / `longitude` | numeric, within [-90, 90] / [-180, 180] |
| `depth_m` | numeric, >= 0 |
| `collection_date` | `YYYY-MM-DD` or `MM/DD/YYYY`, not in the future |
| `sample_id` | unique within a file |

Formatting inconsistencies (stray whitespace, mixed-case rock types, non-ISO dates) are detected and normalized during cleaning.

## Project structure

```
src/        pipeline modules and Lambda handler
tests/      pytest unit tests
data/       sample_data.csv (includes intentionally bad rows)
template.yaml   AWS SAM infrastructure (S3 bucket, Lambda, S3 trigger)
.github/workflows/ci-cd.yml   test, lint, and deploy automation
```

## Getting started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

Run the pipeline locally on the sample data:

```python
from src.data_ingestion import read_csv_file
from src.data_cleaning import clean_dataset
from src.data_validation import validate_dataset

valid, rejected = validate_dataset(clean_dataset(read_csv_file("data/sample_data.csv")))
print(len(valid), "valid;", len(rejected), "rejected")
```

## Deploy

```bash
sam build
sam deploy --guided
aws s3 cp data/sample_data.csv s3://<stack-name>-data-<account-id>/raw/sample_data.csv
```

## CI/CD

On every push/PR, GitHub Actions runs flake8, pytest, and `sam validate`. Pushes to `main` then deploy with SAM. Add these repository secrets: `AWS_ROLE_ARN` (IAM role trusted for GitHub OIDC) and `AWS_REGION`.

## Tech stack
Python 3.12 · AWS Lambda · Amazon S3 · AWS SAM · GitHub Actions · pytest
