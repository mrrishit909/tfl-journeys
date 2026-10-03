"""Step 6: charts.   ./venv/bin/python charts.py -> charts/00_cover.png, 01_modes.png, 02_recovery.png, 03_seasons.png, 04_anomalies.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
R = HERE / "results"
INK, DIM, GRID, BG, BLUE, ORANGE, GRAY, GREEN, PURPLE = "#f2f2f0", "#8a8a87", "#1d1d1d", "#0b0b0b", "#3987e5", "#d95926", "#9a9a96", "#3aa876", "#9b7fe8"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": INK,
                     "axes.edgecolor": "#3a3a3a", "axes.labelcolor": DIM, "xtick.color": DIM, "ytick.color": DIM,
                     "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 1,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11, "axes.titlesize": 13,
                     "axes.titlelocation": "left", "axes.titlepad": 12})
COLOR = {"bus": BLUE, "underground": ORANGE, "overground": GREEN, "elizabeth_line": PURPLE, "dlr": GRAY, "tram": DIM}
NAME = {"bus": "Bus", "underground": "Underground", "overground": "Overground", "elizabeth_line": "TfL Rail / Elizabeth line", "dlr": "DLR", "tram": "Tram", "cable_car": "Cable car"}


def save(fig, name):
    fig.tight_layout(); fig.savefig(HERE / "charts" / name, dpi=150); plt.close(fig)


def modes(ax):
    d = pd.read_csv(R / "01_mode_share_by_year.csv"); d["fy_start"] = d["fy"].str[3:7].astype(int)
    w = d.pivot(index="fy_start", columns="mode", values="millions").fillna(0) / 1000; bottom = np.zeros(len(w))
    for m in ["bus", "underground", "overground", "elizabeth_line", "dlr", "tram"]:
        ax.bar(w.index, w[m], bottom=bottom, color=COLOR[m], width=0.75, label=NAME[m]); bottom += w[m].to_numpy()
    sh = d[d["mode"] == "bus"].set_index("fy_start")["share_pct"]
    ax.text(2010, bottom[0] + 0.07, f"bus {sh[2010]:.0f}%", ha="center", color=INK, fontsize=9)
    ax.text(2025, bottom[-1] + 0.07, f"bus {sh[2025]:.0f}%", ha="center", color=INK, fontsize=9)
    ax.set_xticks(range(2010, 2026, 3)); ax.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in range(2010, 2026, 3)]); ax.set_ylim(0, 4.9); ax.set_ylabel("journeys a year, billions"); ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, labelcolor=INK, fontsize=8, ncol=3, loc="upper right"); ax.set_title("Journeys by mode, financial years")


def recovery(ax):
    d = pd.read_csv(R / "02a_covid_index.csv", parse_dates=["starts"])
    for m in ["bus", "underground", "overground", "dlr", "tram"]:
        x = d[d["mode"] == m]; ax.plot(x["starts"], x["index_vs_2018_19"], color=COLOR[m], linewidth=2.2 if m in ("bus", "underground", "overground") else 1.2, label=NAME[m])
    ax.axhline(100, color=DIM, linestyle="--", linewidth=1)
    s = pd.read_csv(R / "02b_covid_summary.csv").set_index("mode")
    for m, dy in [("overground", 3), ("underground", -3), ("bus", -3)]:
        x = d[d["mode"] == m].iloc[-1]; ax.text(x["starts"] + pd.Timedelta(days=25), x["index_vs_2018_19"] + dy, f"{x['index_vs_2018_19']:.0f}", color=COLOR[m], fontsize=9, va="center")
    ax.set_ylim(0, 115); ax.set_ylabel("journeys per day, same period of 2018/19 = 100"); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y")); ax.grid(axis="x", visible=False)
    ax.set_xlim(pd.Timestamp("2019-04-01"), pd.Timestamp("2027-06-01")); ax.legend(frameon=False, labelcolor=INK, fontsize=9, loc="lower right", ncol=2)
    ax.set_title("The pandemic crash, and the recovery so far")


def main():
    (HERE / "charts").mkdir(exist_ok=True)
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 8), gridspec_kw={"width_ratios": [1, 1.1]})
    modes(a); recovery(b)
    for ax in (a, b):
        ax.title.set_fontsize(15)
    fig.suptitle("How London moves: 16 years of journeys on TfL, April 2010 to August 2026", x=0.01, ha="left", fontsize=20, color=INK, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(HERE / "charts" / "00_cover.png", dpi=100); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 3.8)); modes(ax); save(fig, "01_modes.png")
    fig, ax = plt.subplots(figsize=(10, 4.2)); recovery(ax); save(fig, "02_recovery.png")

    s = pd.read_csv(R / "03_seasonality.csv"); fig, ax = plt.subplots(figsize=(10, 3.6))
    for m, off in [("bus", -0.2), ("underground", 0.2)]:
        x = s[s["mode"] == m]; ax.bar(x["period_no"] + off, x["avg_index"] - 100, width=0.38, color=COLOR[m], label=NAME[m])
    ax.axhline(0, color=DIM, linewidth=1); ax.set_xticks(range(1, 14)); ax.set_xlabel("reporting period of the financial year (period 1 starts on 1 April; period 10 holds 25 December)"); ax.set_ylabel("journeys per day against the year's average, %")
    ax.grid(axis="x", visible=False); ax.legend(frameon=False, labelcolor=INK, fontsize=9, loc="upper left"); ax.set_title("A normal year: Christmas is the low point, early autumn the high for the Tube")
    save(fig, "03_seasons.png")

    t = pd.read_csv(HERE / "data" / "tfl-journeys-type.csv", encoding="utf-8-sig")
    t["starts"] = pd.to_datetime(t["Period beginning"], format="%d-%b-%y"); t["ends"] = pd.to_datetime(t["Period ending"], format="%d-%b-%y")
    t["days"] = (t["ends"] - t["starts"]).dt.days + 1; t["ug"] = t["Underground journeys (m)"] / t["days"]; t["yoy"] = 100 * (t["ug"] / t["ug"].shift(13) - 1)
    a = pd.read_csv(R / "04_anomalies.csv", parse_dates=["starts", "ends"]); a = a[(a["mode"] == "underground") & (a["modified_z"].abs() > 3.5)]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2024-03-31"), color="#1a1a1a"); ax.text(pd.Timestamp("2022-03-01"), 26, "pandemic and recovery\n(left out)", ha="center", color=DIM, fontsize=9)
    ax.plot(t["starts"], t["yoy"], color=BLUE, linewidth=1.6); ax.axhline(0, color=DIM, linewidth=1); ax.set_ylim(-30, 40)
    for _, r in a.iterrows():
        ax.scatter([r["starts"]], [r["yoy_pct"]], color=ORANGE, s=60, zorder=3)
        ax.annotate(f"{r['starts'].day} {r['starts']:%b}-{r['ends'].day} {r['ends']:%b %Y}: {r['yoy_pct']:+.1f}%", (r["starts"], r["yoy_pct"]), (r["starts"] + pd.Timedelta(days=(120 if r["yoy_pct"] > 0 else -700)), r["yoy_pct"] + (4 if r["yoy_pct"] > 0 else -5)), color=INK, fontsize=9)
    ax.set_ylabel("change on a year earlier, %"); ax.grid(axis="x", visible=False); ax.set_title("Underground, period by period: only two non-pandemic periods are outliers")
    save(fig, "04_anomalies.png")


if __name__ == "__main__":
    main()
