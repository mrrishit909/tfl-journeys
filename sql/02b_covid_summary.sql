-- For each mode: the worst period (the trough), when it first got back to 90% and to 100% of the same period in 2018/19, and the latest period.
WITH base AS (
    SELECT mode, period_no, per_day AS base_per_day FROM journeys WHERE fy_start = 2018
), idx AS (
    SELECT j.mode, j.starts, 100 * j.per_day / b.base_per_day AS ix
    FROM journeys j JOIN base b USING (mode, period_no)
    WHERE j.starts >= DATE '2019-04-01' AND j.mode IN ('bus', 'underground', 'overground', 'dlr', 'tram')
), tr AS (
    SELECT mode, arg_min(starts, ix) AS trough_start, MIN(ix) AS trough_ix FROM idx GROUP BY mode
)
SELECT t.mode, t.trough_start, ROUND(t.trough_ix, 1) AS trough_index,
       MIN(i.starts) FILTER (WHERE i.starts > t.trough_start AND i.ix >= 90)  AS first_back_to_90,
       MIN(i.starts) FILTER (WHERE i.starts > t.trough_start AND i.ix >= 100) AS first_back_to_100,
       arg_max(ROUND(i.ix, 1), i.starts) AS latest_index, MAX(i.starts) AS latest_start
FROM tr t JOIN idx i USING (mode) GROUP BY t.mode, t.trough_start, t.trough_ix ORDER BY latest_index DESC;
