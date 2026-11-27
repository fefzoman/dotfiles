CREATE VIEW reporting.current_rates AS
WITH ranked AS (
    SELECT DISTINCT ON (region) region, rate
    FROM warehouse.daily_rates
    ORDER BY region, observed_at DESC
)
SELECT region, rate
FROM ranked;

SELECT COUNT(*)
FROM reporting.current_rates;
