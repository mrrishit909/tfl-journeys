-- The file's "Days in period" disagrees with the period's own dates in six periods. How much does that distort bus journeys per day against the same period a year earlier?
WITH b AS (
    SELECT starts, ends, days_listed, days, millions,
           100 * (millions / days_listed / LAG(millions / days_listed, 13) OVER (ORDER BY starts) - 1) AS yoy_listed,
           100 * (millions / days / LAG(millions / days, 13) OVER (ORDER BY starts) - 1)               AS yoy_dates
    FROM journeys WHERE mode = 'bus'
)
SELECT starts, ends, days_listed, days AS days_from_dates, ROUND(yoy_listed, 1) AS bus_yoy_pct_listed_days, ROUND(yoy_dates, 1) AS bus_yoy_pct_date_days
FROM b WHERE days_listed <> days ORDER BY starts;
