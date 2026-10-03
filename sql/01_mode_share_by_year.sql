-- Which mode carries the most journeys, year by year? Complete financial years only (13 reporting periods; 2026/27 has five so far).
WITH y AS (
    SELECT fy, fy_start, mode, SUM(millions) AS millions, COUNT(DISTINCT period_no) AS periods
    FROM journeys GROUP BY fy, fy_start, mode HAVING COUNT(DISTINCT period_no) = 13
)
SELECT fy, mode, ROUND(millions, 1) AS millions,
       ROUND(100 * millions / SUM(millions) OVER (PARTITION BY fy), 1) AS share_pct,
       RANK() OVER (PARTITION BY fy ORDER BY millions DESC) AS rank_in_year,
       ROUND(100 * (millions / LAG(millions) OVER (PARTITION BY mode ORDER BY fy_start) - 1), 1) AS growth_pct
FROM y ORDER BY fy_start, rank_in_year;
