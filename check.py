"""Step 5: the project's check. Rebuild every result table with plain Python (csv, datetime, statistics, dictionaries: no DuckDB, no SQL, no pandas)
from the raw CSV and require it to equal what the SQL wrote to results/.

    ./venv/bin/python check.py
"""
import csv
import statistics
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).parent
R = HERE / "results"
MODES = {"bus": "Bus journeys (m)", "underground": "Underground journeys (m)", "dlr": "DLR Journeys (m)", "tram": "Tram Journeys (m)",
         "overground": "Overground Journeys (m)", "cable_car": "London Cable Car Journeys (m)", "elizabeth_line": "TfL Rail Journeys (m)"}
n_ok = 0


def same(label, got, want, tol=0.0501):
    global n_ok
    n_ok += 1
    assert abs(float(got) - float(want)) <= tol, f"{label}: recount {got} != SQL {want}"


def table(name):
    return list(csv.DictReader(open(R / f"{name}.csv")))


def d(s):
    return datetime.strptime(s, "%d-%b-%y").date()


def load():
    """one record per period and mode: dates, financial year from the START date, days from the dates, journeys (millions)"""
    rows, per = [], []
    for r in csv.DictReader(open(HERE / "data" / "tfl-journeys-type.csv", encoding="utf-8-sig")):
        s, e = d(r["Period beginning"]), d(r["Period ending"])
        fy = s.year if s.month >= 4 else s.year - 1
        p = {"starts": s, "ends": e, "days": (e - s).days + 1, "days_listed": int(r["Days in period"]), "period_no": int(r["Reporting Period"]), "fy_start": fy}
        per.append(p)
        for m, col in MODES.items():
            if r[col] != "":
                rows.append({**p, "mode": m, "millions": float(r[col])})
    for x in rows:
        x["per_day"] = x["millions"] / x["days"]
        x["fy"] = f"FY {x['fy_start']}/{str(x['fy_start'] + 1)[2:]}"
    return per, rows


def main():
    per, rows = load()
    by_mode = lambda m: sorted((x for x in rows if x["mode"] == m), key=lambda x: x["starts"])
    # 01: mode share by year (complete financial years only)
    years = {}
    for x in rows:
        years.setdefault((x["fy_start"], x["mode"]), []).append(x)
    full = {k: sum(x["millions"] for x in v) for k, v in years.items() if len({x["period_no"] for x in v}) == 13}
    seen = {}
    for r in table("01_mode_share_by_year"):
        fy_start = int(r["fy"][3:7]); mode = r["mode"]
        tot = sum(v for (fy, m), v in full.items() if fy == fy_start)
        same(f"{r['fy']} {mode} millions", full[fy_start, mode], r["millions"]); same(f"{r['fy']} {mode} share", 100 * full[fy_start, mode] / tot, r["share_pct"])
        rank = 1 + sum(1 for (fy, m), v in full.items() if fy == fy_start and v > full[fy_start, mode])
        same(f"{r['fy']} {mode} rank", rank, r["rank_in_year"], 0)
        prev = [v for (fy, m), v in sorted(full.items()) if m == mode and fy < fy_start]
        if prev:
            same(f"{r['fy']} {mode} growth", 100 * (full[fy_start, mode] / prev[-1] - 1), r["growth_pct"])
        else:
            assert r["growth_pct"] == "", f"{r['fy']} {mode}: growth should be empty"
    # 02: pandemic recovery against the same reporting period of 2018/19
    base = {(x["mode"], x["period_no"]): x["per_day"] for x in rows if x["fy_start"] == 2018}
    idx = {}
    for x in rows:
        if x["starts"] >= date(2019, 4, 1) and x["mode"] in ("bus", "underground", "overground", "dlr", "tram"):
            idx[x["mode"], x["starts"]] = (100 * x["per_day"] / base[x["mode"], x["period_no"]], x)
    for r in table("02a_covid_index"):
        ix, x = idx[r["mode"], date.fromisoformat(r["starts"])]
        same(f"{r['mode']} {r['starts']} per day", x["per_day"], r["per_day_m"], 0.00051); same(f"{r['mode']} {r['starts']} index", ix, r["index_vs_2018_19"])
    assert len(table("02a_covid_index")) == len(idx), "row count of the index table"
    for r in table("02b_covid_summary"):
        s = sorted((st, ix) for (m, st), (ix, _) in idx.items() if m == r["mode"])
        trough = min(s, key=lambda t: t[1])
        assert trough[0].isoformat() == r["trough_start"], f"{r['mode']} trough date"
        same(f"{r['mode']} trough", trough[1], r["trough_index"])
        for k, thr in (("first_back_to_90", 90), ("first_back_to_100", 100)):
            hit = [st for st, ix in s if st > trough[0] and ix >= thr]
            assert (hit[0].isoformat() if hit else "") == (r[k] or ""), f"{r['mode']} {k}"
        same(f"{r['mode']} latest", s[-1][1], r["latest_index"]); assert s[-1][0].isoformat() == r["latest_start"], f"{r['mode']} latest date"
    # 03: a normal year's shape
    yd = {}
    for x in rows:
        if x["mode"] in ("bus", "underground") and len({y["period_no"] for y in years[x["fy_start"], x["mode"]]}) == 13:
            yd[x["fy_start"], x["mode"]] = sum(y["millions"] for y in years[x["fy_start"], x["mode"]]) / sum(y["days"] for y in years[x["fy_start"], x["mode"]])
    for r in table("03_seasonality"):
        v = [100 * x["per_day"] / yd[x["fy_start"], x["mode"]] for x in rows if x["mode"] == r["mode"] and x["period_no"] == int(r["period_no"]) and (x["fy_start"], x["mode"]) in yd
             and (2010 <= x["fy_start"] <= 2019 or 2022 <= x["fy_start"] <= 2025)]
        same(f"{r['mode']} p{r['period_no']} years", len(v), r["years"], 0); same(f"{r['mode']} p{r['period_no']} average", statistics.mean(v), r["avg_index"])
        same(f"{r['mode']} p{r['period_no']} lowest", min(v), r["lowest"]); same(f"{r['mode']} p{r['period_no']} highest", max(v), r["highest"])
    # 03b: the period holding 25 December
    for r in table("03b_christmas_period"):
        fy_start = int(r["fy"][3:7])
        hit = [p["period_no"] for p in per if p["fy_start"] == fy_start and p["starts"] <= date(fy_start, 12, 25) <= p["ends"]]
        same(f"{r['fy']} christmas period", hit[0], r["period_with_25_december"], 0)
    # 04: anomalies, with the median and MAD of the clean set
    for mode in ("bus", "underground"):
        s = by_mode(mode)
        yoy = [(x, 100 * (x["per_day"] / s[i - 13]["per_day"] - 1)) for i, x in enumerate(s) if i >= 13]
        clean = [(x, v) for x, v in yoy if not (date(2020, 3, 1) <= x["starts"] <= date(2024, 3, 31))]
        med = statistics.median(v for _, v in clean)
        mad = statistics.median(abs(v - med) for _, v in clean)
        top = sorted(clean, key=lambda t: -abs(t[1] - med))[:10]
        got = [r for r in table("04_anomalies") if r["mode"] == mode]
        assert len(got) == 10
        for i, r in enumerate(got):
            x, v = top[i]
            assert x["starts"].isoformat() == r["starts"], f"{mode} anomaly {i}: {x['starts']} vs {r['starts']}"
            same(f"{mode} anomaly {i} yoy", v, r["yoy_pct"]); same(f"{mode} anomaly {i} z", 0.6745 * (v - med) / mad, r["modified_z"])
            same(f"{mode} median", med, r["median_yoy_pct"], 0.0051); same(f"{mode} mad", mad, r["mad_pct"], 0.0051)
    # 05: data quality
    bus = by_mode("bus")
    bad = [(i, x) for i, x in enumerate(bus) if x["days"] != x["days_listed"]]
    got = table("05_data_quality")
    same("mismatched periods", len(got), len(bad), 0)
    for r, (i, x) in zip(got, bad):
        assert x["starts"].isoformat() == r["starts"], f"data-quality row {r['starts']}"
        same(f"{r['starts']} listed days", x["days_listed"], r["days_listed"], 0); same(f"{r['starts']} days from dates", x["days"], r["days_from_dates"], 0)
        same(f"{r['starts']} yoy listed", 100 * ((x["millions"] / x["days_listed"]) / (bus[i - 13]["millions"] / bus[i - 13]["days_listed"]) - 1), r["bus_yoy_pct_listed_days"])
        same(f"{r['starts']} yoy dates", 100 * ((x["millions"] / x["days"]) / (bus[i - 13]["millions"] / bus[i - 13]["days"]) - 1), r["bus_yoy_pct_date_days"])
    print(f"check.py: {n_ok} recomputed numbers agree with the SQL results")


if __name__ == "__main__":
    main()
