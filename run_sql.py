"""Steps 2-4: load the TfL table into DuckDB, run sql/00_setup.sql, then every other sql/*.sql file, writing each result to results/<file name>.csv.

    ./venv/bin/python run_sql.py
"""
from pathlib import Path

import duckdb

HERE = Path(__file__).parent


def main():
    con = duckdb.connect()                                    # in memory: the table is tiny
    con.execute(f"CREATE TABLE tfl AS SELECT * FROM read_csv_auto('{HERE / 'data' / 'tfl-journeys-type.csv'}', header = true)")
    for f in sorted((HERE / "sql").glob("*.sql")):
        if f.name.startswith("00_"):
            con.execute(f.read_text())                         # setup: views, nothing to export
            continue
        out = HERE / "results" / f"{f.stem}.csv"
        con.execute(f.read_text()).fetchdf().to_csv(out, index=False)
        print(f"{f.name:28s} -> {out.name}")


if __name__ == "__main__":
    main()
