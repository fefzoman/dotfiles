-- Count active orders without rebuilding the source view.
WITH eligible AS (
    SELECT order_id, customer_id
    FROM staged_orders
    WHERE canceled_at IS NULL
),
totals AS (
    SELECT customer_id, COUNT(*) AS active_orders
    FROM eligible
    GROUP BY customer_id
)
SELECT customer_id, active_orders
FROM totals;

UPDATE refreshed_models
SET updated_at = CURRENT_TIMESTAMP
WHERE name = 'order_rollup';
