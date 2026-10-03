-- Setup (not exported). Parse the dates and derive the financial year from them: in the file, the 13 periods of 2020/21 carry the label "19/20".
-- The length of a period comes from its dates: the file's own "Days in period" disagrees with them in six periods (see 05_data_quality).
-- Then unpivot the seven mode columns into one row per period and mode. Journeys are in millions; per_day divides by the days in the period.
CREATE VIEW periods AS
SELECT strptime("Period beginning", '%d-%b-%y')::DATE AS starts, strptime("Period ending", '%d-%b-%y')::DATE AS ends,
       "Days in period" AS days_listed, date_diff('day', strptime("Period beginning", '%d-%b-%y')::DATE, strptime("Period ending", '%d-%b-%y')::DATE) + 1 AS days, "Reporting Period" AS period_no,
       CASE WHEN month(strptime("Period beginning", '%d-%b-%y')) >= 4 THEN year(strptime("Period beginning", '%d-%b-%y')) ELSE year(strptime("Period beginning", '%d-%b-%y')) - 1 END AS fy_start,
       "Bus journeys (m)" AS bus, "Underground journeys (m)" AS underground, "DLR Journeys (m)" AS dlr, "Tram Journeys (m)" AS tram,
       "Overground Journeys (m)" AS overground, "London Cable Car Journeys (m)" AS cable_car, "TfL Rail Journeys (m)" AS elizabeth_line
FROM tfl;

CREATE VIEW journeys AS
SELECT starts, ends, days, days_listed, period_no, fy_start, 'FY ' || fy_start || '/' || substr(CAST(fy_start + 1 AS VARCHAR), 3) AS fy, mode, millions, millions / days AS per_day
FROM periods UNPIVOT (millions FOR mode IN (bus, underground, dlr, tram, overground, cable_car, elizabeth_line));
