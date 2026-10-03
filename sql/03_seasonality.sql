-- The shape of a normal year: each period's journeys per day against that financial year's average, averaged over the normal years
-- (2010/11 to 2019/20 and 2022/23 to 2025/26; the pandemic years and the part-year 2026/27 are left out).
WITH y AS (
    SELECT fy_start, mode, SUM(millions) / SUM(days) AS year_per_day, COUNT(DISTINCT period_no) AS periods
    FROM journeys WHERE mode IN ('bus', 'underground') GROUP BY fy_start, mode HAVING COUNT(DISTINCT period_no) = 13
), r AS (
    SELECT j.mode, j.period_no, j.fy_start, 100 * j.per_day / y.year_per_day AS ix
    FROM journeys j JOIN y ON y.mode = j.mode AND y.fy_start = j.fy_start
    WHERE j.fy_start BETWEEN 2010 AND 2019 OR j.fy_start BETWEEN 2022 AND 2025
)
SELECT mode, period_no, COUNT(*) AS years, ROUND(AVG(ix), 1) AS avg_index, ROUND(MIN(ix), 1) AS lowest, ROUND(MAX(ix), 1) AS highest
FROM r GROUP BY mode, period_no ORDER BY mode, period_no;
