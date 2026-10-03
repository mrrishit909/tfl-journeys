"""Step 1: journeys on London's public transport by mode, from Transport for London via the London Datastore (Open Government Licence v2).

    ./venv/bin/python download.py   -> data/tfl-journeys-type.csv, results/pull.json

One row per TfL "reporting period" (13 four-week-ish periods a year, from April 2010), journeys in millions.
"""
import csv
import io
import json
import ssl
import urllib.request
from datetime import date
from pathlib import Path

import certifi

HERE = Path(__file__).parent
URL = "https://data.london.gov.uk/download/ep8ow/06a805f6-77c6-481a-8b08-ddef56afffdd/tfl-journeys-type.csv"
CTX = ssl.create_default_context(cafile=certifi.where())


def main():
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "results").mkdir(exist_ok=True)
    raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 research-portfolio"}), context=CTX, timeout=120).read()
    (HERE / "data" / "tfl-journeys-type.csv").write_bytes(raw)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    info = {"pulled": date.today().isoformat(), "url": URL, "periods": len(rows), "first_period_beginning": rows[0]["Period beginning"], "last_period_ending": rows[-1]["Period ending"]}
    (HERE / "results" / "pull.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info)


if __name__ == "__main__":
    main()
