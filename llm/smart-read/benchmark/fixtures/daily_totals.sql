with priced_orders as (
    select order_day, units * unit_price as order_value
    from staged_orders
    where cancelled_at is null
)
select order_day, sum(order_value) as daily_revenue
from priced_orders
group by order_day;
