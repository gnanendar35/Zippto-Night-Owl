-- ZIPPTO NIGHT OWL
-- Official project questions Q1-Q12
-- Database: outputs/zippto_night_owl_sql.db
-- Night: 00:00 inclusive to 04:00 exclusive IST
-- Since launch: 2026-09-28 onwards

-- Q1. Total delivered orders after cleaning (all 16 weeks)
SELECT COUNT(*) AS delivered_orders
FROM delivered_orders;

-- Q2. Net GMV by city since launch (GMV minus refunds)
WITH delivered AS (
    SELECT order_id, city, gmv
    FROM delivered_orders
    WHERE substr(created_at, 1, 10) >= '2026-09-28'
),
refunds_by_order AS (
    SELECT original_order_id, SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds
    GROUP BY original_order_id
)
SELECT d.city,
       ROUND(SUM(d.gmv) - SUM(COALESCE(r.refunded_gmv, 0)), 2) AS net_gmv
FROM delivered d
LEFT JOIN refunds_by_order r ON d.order_id = r.original_order_id
GROUP BY d.city
ORDER BY net_gmv DESC;

-- Q3. Percentage of delivered orders that are night orders since launch
SELECT
    COUNT(CASE WHEN CAST(substr(created_at, 12, 2) AS INTEGER) < 4
               THEN 1 END) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(CASE WHEN CAST(substr(created_at, 12, 2) AS INTEGER) < 4
                           THEN 1 END) / COUNT(*), 2
    ) AS night_order_share_pct
FROM delivered_orders
WHERE substr(created_at, 1, 10) >= '2026-09-28';

-- Q4. Average order value: night versus day since launch
SELECT
    CASE WHEN CAST(substr(created_at, 12, 2) AS INTEGER) < 4
         THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    ROUND(SUM(gmv) / COUNT(*), 2) AS aov
FROM delivered_orders
WHERE substr(created_at, 1, 10) >= '2026-09-28'
GROUP BY period;

-- Q5. On-time delivery percentage: night versus day
SELECT
    CASE WHEN CAST(substr(created_at, 12, 2) AS INTEGER) < 4
         THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    ROUND(
        100.0 * SUM(CASE WHEN delivered_minutes <= promised_minutes
                         THEN 1 ELSE 0 END) / COUNT(*), 2
    ) AS on_time_pct
FROM delivered_orders
WHERE substr(created_at, 1, 10) >= '2026-09-28'
GROUP BY period;

-- Q6. Contribution margin per order: night versus day
-- Net revenue = 22% of (GMV - discount) + delivery fee.
-- Night fixed costs include zero-order store-nights.
WITH order_economics AS (
    SELECT
        CASE WHEN CAST(substr(o.created_at, 12, 2) AS INTEGER) < 4
             THEN 'Night' ELSE 'Day' END AS period,
        (0.22 * (o.gmv - o.discount) + o.delivery_fee) AS net_revenue,
        COALESCE(r.rider_cost_per_order, 0) AS rider_cost,
        7.0 AS packaging_cost
    FROM delivered_orders o
    LEFT JOIN rider_cost_by_hour r
      ON r.hour = CAST(substr(o.created_at, 12, 2) AS INTEGER)
    WHERE substr(o.created_at, 1, 10) >= '2026-09-28'
),
period_totals AS (
    SELECT period,
           COUNT(*) AS orders,
           SUM(net_revenue) AS net_revenue,
           SUM(rider_cost) AS rider_cost,
           SUM(packaging_cost) AS packaging_cost
    FROM order_economics
    GROUP BY period
),
fixed_cost AS (
    SELECT SUM(night_store_fixed_cost) AS total_fixed_cost
    FROM store_night_economics
    WHERE date >= '2026-09-28'
)
SELECT p.period,
       p.orders,
       ROUND(p.net_revenue, 2) AS net_revenue,
       ROUND(p.rider_cost, 2) AS rider_cost,
       ROUND(p.packaging_cost, 2) AS packaging_cost,
       ROUND(CASE WHEN p.period = 'Night'
                  THEN f.total_fixed_cost ELSE 0 END, 2) AS night_store_cost,
       ROUND(
           (p.net_revenue - p.rider_cost - p.packaging_cost
            - CASE WHEN p.period = 'Night'
                   THEN f.total_fixed_cost ELSE 0 END) / p.orders, 2
       ) AS contribution_per_order
FROM period_totals p
CROSS JOIN fixed_cost f
ORDER BY CASE p.period WHEN 'Night' THEN 1 ELSE 2 END;

-- Q7. City with the most negative contribution per night order
WITH night_orders AS (
    SELECT o.order_id, o.city, o.store_id,
           substr(o.created_at, 1, 10) AS order_date,
           (0.22 * (o.gmv - o.discount) + o.delivery_fee) AS net_revenue,
           COALESCE(r.rider_cost_per_order, 0) AS rider_cost
    FROM delivered_orders o
    LEFT JOIN rider_cost_by_hour r
      ON r.hour = CAST(substr(o.created_at, 12, 2) AS INTEGER)
    WHERE substr(o.created_at, 1, 10) >= '2026-09-28'
      AND CAST(substr(o.created_at, 12, 2) AS INTEGER) < 4
),
city_fixed_cost AS (
    SELECT city, SUM(night_store_fixed_cost) AS fixed_cost
    FROM store_night_economics
    WHERE date >= '2026-09-28'
    GROUP BY city
)
SELECT n.city,
       COUNT(*) AS night_orders,
       ROUND(
           (SUM(n.net_revenue) - SUM(n.rider_cost)
            - COUNT(*) * 7.0 - COALESCE(MAX(f.fixed_cost), 0))
           / COUNT(*), 2
       ) AS contribution_per_night_order
FROM night_orders n
LEFT JOIN city_fixed_cost f ON n.city = f.city
GROUP BY n.city
ORDER BY contribution_per_night_order ASC;

-- Q8. Night repeat customer rate since launch
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE substr(created_at, 1, 10) >= '2026-09-28'
      AND CAST(substr(created_at, 12, 2) AS INTEGER) < 4
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;

-- Q9. Refunded GMV as a percentage of GMV: night versus day
WITH order_refunds AS (
    SELECT original_order_id, SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds
    GROUP BY original_order_id
)
SELECT
    CASE WHEN CAST(substr(o.created_at, 12, 2) AS INTEGER) < 4
         THEN 'Night' ELSE 'Day' END AS period,
    ROUND(SUM(o.gmv), 2) AS gmv,
    ROUND(SUM(COALESCE(r.refunded_gmv, 0)), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(COALESCE(r.refunded_gmv, 0)) / SUM(o.gmv), 2
    ) AS refund_rate_pct
FROM delivered_orders o
LEFT JOIN order_refunds r ON o.order_id = r.original_order_id
WHERE substr(o.created_at, 1, 10) >= '2026-09-28'
GROUP BY period;

-- Q10. Duplicate order rows removed during cleaning
SELECT COUNT(*) AS duplicate_rows_removed
FROM duplicate_audit
WHERE record_role = 'REPEATED';

-- Q11. Raw rows containing UTC timestamps
SELECT COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE created_at LIKE '%Z';


-- Q12. Night delivered orders per assigned experiment user
-- and percentage lift: free_delivery versus control.
WITH assigned_users AS (
    SELECT customer_id, experiment_group
    FROM experiment_assignment
),
night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE substr(created_at, 1, 10) >= '2026-09-28'
      AND CAST(substr(created_at, 12, 2) AS INTEGER) < 4
    GROUP BY customer_id
),
group_results AS (
    SELECT a.experiment_group,
           COUNT(*) AS assigned_users,
           SUM(COALESCE(n.night_orders, 0)) AS night_orders,
           1.0 * SUM(COALESCE(n.night_orders, 0)) / COUNT(*) AS orders_per_user
    FROM assigned_users a
    LEFT JOIN night_orders n ON a.customer_id = n.customer_id
    GROUP BY a.experiment_group
),
lift AS (
    SELECT
      100.0 * (
        MAX(CASE WHEN experiment_group = 'free_delivery'
                 THEN orders_per_user END) /
        MAX(CASE WHEN experiment_group = 'control'
                 THEN orders_per_user END) - 1
      ) AS lift_pct
    FROM group_results
)
SELECT g.experiment_group,
       g.assigned_users,
       g.night_orders,
       ROUND(g.orders_per_user, 6) AS night_orders_per_assigned_user,
       ROUND(l.lift_pct, 2) AS lift_pct
FROM group_results g
CROSS JOIN lift l
ORDER BY CASE g.experiment_group
    WHEN 'control' THEN 1 ELSE 2 END;
