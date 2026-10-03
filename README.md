# How London moves: 16 years of TfL journeys

Journeys on London's public transport, in every four-week reporting period from April 2010 to August 2026, analysed in SQL (DuckDB):
- which mode carries the most journeys, and how the mix has changed;
- how far the pandemic cut journeys, and how much has come back;
- the shape of a normal year;
- which periods are genuinely odd, found with window functions and a robust score;
- what the data gets wrong about itself.

The questions follow DataCamp's "Exploring London's Travel Network" project (SQL on a warehouse of TfL data, 2010 to 2022). This one runs on TfL's own table, to August 2026.

Build log: https://mrrishit909.github.io/projects/tfl-journeys/

## Data

"Public transport journeys by type of transport" from Transport for London, published on the London Datastore (maintained by the Greater London
Authority), under the Open Government Licence v2.0: *Contains public sector information licensed under the Open Government Licence v2.0*, Transport for
London. 213 reporting periods (13 a year), journeys in millions for bus, Underground, DLR, tram, Overground, cable car and "TfL Rail". Pulled 2026-10-03.
The file is 14 KB, so it is committed in `data/`; `download.py` refreshes it. The last column keeps its old name, "TfL Rail": from 2022 it
appears to carry the Elizabeth line (its journeys jump from 4.4 million to 14.2 million in the first period between 2022/23 and 2023/24), which is an
inference, not something the file says.

```
./venv/bin/pip install duckdb pandas matplotlib certifi      # in a venv
./venv/bin/python download.py    # data/tfl-journeys-type.csv
./venv/bin/python run_sql.py     # results/*.csv from sql/*.sql
./venv/bin/python check.py
./venv/bin/python charts.py
```

## Steps

1. **Download** the table.
2. **Set up** (`sql/00_setup.sql`): parse the dates, derive the financial year from them (13 periods of 2020/21 carry the label "19/20" in the file), take the
   length of a period from its dates (the file's "Days in period" disagrees in six periods), and unpivot the seven mode columns into one row per period and mode.
3. **Queries** (`sql/`, one file per question, using CTEs, `UNPIVOT`, `LAG`, `RANK`, `MEDIAN` and `QUALIFY`):
   - `01_mode_share_by_year`: journeys, share, rank and growth by mode, complete financial years;
   - `02a`, `02b`: journeys per day against the same reporting period of 2018/19, and each mode's trough, first return to 90% and 100%, and latest value;
   - `03`, `03b`: a normal year's shape, and which period holds 25 December;
   - `04_anomalies`: each period against the same period a year earlier, scored with the median and median absolute deviation (|score| above 3.5 flags),
     leaving out March 2020 to March 2024;
   - `05_data_quality`: the six periods whose listed length is wrong, and how much it distorts a year-on-year change.
4. **Check.** `check.py` rebuilds every table with plain Python (no SQL, no DuckDB, no pandas) and requires all 1,596 numbers to equal the SQL results.
5. **Charts.**

## Results

- **Buses are still first, but less so.** Bus carried 65.4% of journeys in 2010/11, 55.0% in 2019/20 and 50.5% in 2025/26; Underground 31.6%, 34.8% and
  34.1%; TfL Rail / Elizabeth line 1.6% (2019/20) and 6.9%. Total journeys: 3.50 billion in 2010/11, 3.85 billion in 2019/20, 3.53 billion in 2025/26. Against
  2019/20, bus journeys in 2025/26 are down 15.6% and Underground 9.9%.
- **The pandemic.** In 2020/21 bus journeys fell 59.1% and Underground 77.8%. In April 2020 Underground was at 4.8% of the same period in 2018/19,
  Overground 6.0% and buses 15.9%. In the latest period (26 July to 22 August 2026): Overground 97.1%, Underground 89.1%, bus 81.7%, DLR 74.4%, tram 66.7%.
  Overground got back to 90% in the period starting 6 March 2022 and to 100% in the one starting 28 May 2023; Underground first reached 90% in the period
  starting 8 December 2024 and has not reached 100%; buses never reached 90%.
- **A normal year.** Period 10 holds 25 December in all 16 years. Against the year's average it is 15.2% low for buses and 13.2% for the Underground;
  the Tube's best period is 9, the four weeks before it, at 11.1% above average.
- **Odd periods.** For the Underground, 22 July to 18 August 2012 was 20.5% above a year earlier (score 4.8; the Olympics fall inside it) and 17 August to
  13 September 2025 was 14.8% below (score -4.6); the other eight of the top ten score 3.0 or less. For buses nothing passes a borderline 3.5.
- **The data's own errors.** Six of the 213 periods list a length that disagrees with their dates (1 April to 2 May 2015 is 32 days by the dates and 26 as
  listed). With the listed length, bus journeys per day that period look 23.9% up on a year earlier; with the real length, 0.7%. A wrong length also distorts
  the next year's comparison, so these showed up as the biggest "anomalies" until the lengths were taken from the dates.

## Not done, and caveats

- Counts are TfL's own (boardings or entries by mode), so modes are not strictly comparable; National Rail journeys in London, other than Overground and
  the Elizabeth line, are not included.
- Reporting periods are four-week blocks, not calendar months. 2026/27 has five periods so far and is left out of year totals.
- The data cannot say why a period is odd; the Olympics fall inside the 2012 one, but the 2025 dip has no explanation here.
- No stations, times of day or fares: nothing in this table says who travels or where.
