-- Which reporting period holds 25 December? (Used to read the seasonal dip.) One row per financial year.
SELECT fy, period_no AS period_with_25_december
FROM (SELECT DISTINCT fy, fy_start, period_no, starts, ends FROM journeys)
WHERE make_date(fy_start, 12, 25) BETWEEN starts AND ends ORDER BY fy_start;
