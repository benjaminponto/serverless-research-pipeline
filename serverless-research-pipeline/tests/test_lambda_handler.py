import io
import json

from src import lambda_handler as lh

CSV = (b"sample_id,site_name,latitude,longitude,depth_m,rock_type,collection_date\n"
       b"gs-1,A,47.5,-92.6,10,Granite,03/14/2026\n"
       b"gs-2,A,99,-92.6,10,Granite,2026-03-14\n")


class FakeS3:
    def __init__(self):
        self.store = {}

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(CSV)}

    def put_object(self, Bucket, Key, Body, ContentType):
        self.store[Key] = Body.decode()


def test_process_object_writes_processed_and_rejected():
    s3 = FakeS3()
    summary = lh.process_object("b", "raw/day1.csv", s3)
    assert summary["valid"] == 1 and summary["rejected"] == 1
    assert "GS-1" in s3.store["processed/day1.csv"]
    assert "latitude" in json.loads(s3.store["rejected/day1.csv.errors.json"])["rejected"][0]["errors"][0]


def test_non_csv_skipped():
    event = {"Records": [{"s3": {"bucket": {"name": "b"}, "object": {"key": "raw/x.txt"}}}]}
    assert json.loads(lh.lambda_handler(event)["body"]) == []
