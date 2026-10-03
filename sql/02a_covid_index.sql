-- Journeys per day in every period since April 2019, as an index of the SAME reporting period in 2018/19, the last normal year (= 100): this takes the
-- seasons out. (2019/20's last period is already hit by the March 2020 lockdown.) The Elizabeth line and cable car are left out: new or tiny.
WITH base AS (
    SELECT mode, period_no, per_day AS base_per_day FROM journeys WHERE fy_start = 2018
)
SELECT j.starts, j.fy, j.period_no, j.mode, ROUND(j.per_day, 3) AS per_day_m, ROUND(100 * j.per_day / b.base_per_day, 1) AS index_vs_2018_19
FROM journeys j JOIN base b USING (mode, period_no)
WHERE j.starts >= DATE '2019-04-01' AND j.mode IN ('bus', 'underground', 'overground', 'dlr', 'tram')
ORDER BY j.mode, j.starts;
