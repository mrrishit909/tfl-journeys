-- Odd periods: journeys per day against the same period a year earlier (13 periods back), scored with the robust "modified z-score" (median and median
-- absolute deviation). Periods from March 2020 to March 2024 (the pandemic and its recovery) are left out, or they would be all there is to find.
-- |score| above 3.5 is the usual flag. The ten strangest periods for each of bus and underground.
WITH y AS (
    SELECT mode, starts, ends, fy, fy_start, period_no, per_day,
           100 * (per_day / LAG(per_day, 13) OVER (PARTITION BY mode ORDER BY starts) - 1) AS yoy
    FROM journeys WHERE mode IN ('bus', 'underground')
), c AS (
    SELECT * FROM y WHERE yoy IS NOT NULL AND starts NOT BETWEEN DATE '2020-03-01' AND DATE '2024-03-31'
), s AS (
    SELECT mode, MEDIAN(yoy) AS med FROM c GROUP BY mode
), m AS (
    SELECT c.mode, MEDIAN(ABS(c.yoy - s.med)) AS mad FROM c JOIN s USING (mode) GROUP BY c.mode
)
SELECT c.mode, c.starts, c.ends, c.fy, c.period_no, ROUND(c.yoy, 1) AS yoy_pct, ROUND(0.6745 * (c.yoy - s.med) / m.mad, 1) AS modified_z,
       ROUND(s.med, 2) AS median_yoy_pct, ROUND(m.mad, 2) AS mad_pct, RANK() OVER (PARTITION BY c.mode ORDER BY ABS(c.yoy - s.med) DESC) AS rank
FROM c JOIN s USING (mode) JOIN m USING (mode)
QUALIFY RANK() OVER (PARTITION BY c.mode ORDER BY ABS(c.yoy - s.med) DESC) <= 10 ORDER BY c.mode, rank;
