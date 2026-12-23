
-- ============================================================
-- ZIPPTO NIGHT OWL
-- BUSINESS ANALYSIS USING SQL
-- ALIGNED WITH PYTHON EDA DEFINITIONS
-- ============================================================

-- 1. ORDER STATUS DISTRIBUTION
-- Same business-order population as Python.

SELECT
    status,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM business_orders), 2
    ) AS percentage
FROM business_orders
GROUP BY status
ORDER BY total_orders DESC;


-- 2. DELIVERED GMV AND AVERAGE ORDER VALUE
-- Only valid delivered orders.

SELECT
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM delivered_orders;


-- 3. CITY-WISE BUSINESS PERFORMANCE
-- Python counts all business orders by city,
-- then merges delivered-order metrics.

WITH city_orders AS (
    SELECT
        city,
        COUNT(order_id) AS total_orders,
        COUNT(DISTINCT customer_id) AS unique_customers
    FROM business_orders
    WHERE city IS NOT NULL
    GROUP BY city
),

city_delivered AS (
    SELECT
        city,
        COUNT(order_id) AS delivered_orders,
        ROUND(SUM(gmv), 2) AS delivered_gmv,
        ROUND(AVG(gmv), 2) AS average_order_gmv
    FROM delivered_orders
    WHERE city IS NOT NULL
    GROUP BY city
)

SELECT
    c.city,
    c.total_orders,
    c.unique_customers,
    COALESCE(d.delivered_orders, 0) AS delivered_orders,
    COALESCE(d.delivered_gmv, 0) AS delivered_gmv,
    COALESCE(d.average_order_gmv, 0) AS average_order_gmv
FROM city_orders c
LEFT JOIN city_delivered d
    ON c.city = d.city
ORDER BY delivered_gmv DESC;


-- 4. MONTHLY ORDER TRENDS
-- Convert UTC timestamps to IST before extracting month.
-- Matches Python Asia/Kolkata conversion.

SELECT
    STRFTIME(
        '%Y-%m',
        created_at,
        '+5 hours',
        '+30 minutes'
    ) AS order_month,
    COUNT(*) AS total_orders
FROM business_orders
WHERE created_at IS NOT NULL
GROUP BY order_month
ORDER BY order_month;


-- 5. MONTHLY DELIVERED GMV
-- Same IST month definition as Python.

SELECT
    STRFTIME(
        '%Y-%m',
        created_at,
        '+5 hours',
        '+30 minutes'
    ) AS order_month,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS monthly_gmv
FROM delivered_orders
WHERE created_at IS NOT NULL
GROUP BY order_month
ORDER BY order_month;


-- 6. TOP 10 CUSTOMERS BY DELIVERED GMV
-- Same delivered-order customer aggregation as Python.

SELECT
    customer_id,
    COUNT(order_id) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv
FROM delivered_orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY total_gmv DESC
LIMIT 10;


-- 7. REPEAT CUSTOMER ANALYSIS
-- Count orders using delivered orders, not all orders.

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(order_id) AS order_count
    FROM delivered_orders
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_customers,

    SUM(
        CASE WHEN order_count = 1 THEN 1 ELSE 0 END
    ) AS one_time_customers,

    SUM(
        CASE WHEN order_count > 1 THEN 1 ELSE 0 END
    ) AS repeat_customers,

    ROUND(
        SUM(
            CASE WHEN order_count > 1 THEN 1 ELSE 0 END
        ) * 100.0 / NULLIF(COUNT(*), 0), 2
    ) AS repeat_customer_percentage

FROM customer_orders;


-- 8. CITY-WISE REFUND ANALYSIS
-- Count valid refund records by refund city.
-- Link original delivered orders for associated GMV.

SELECT
    r.city,
    COUNT(*) AS total_refunds,
    ROUND(SUM(o.gmv), 2) AS associated_order_gmv
FROM refunds r
LEFT JOIN delivered_orders o
    ON r.original_order_id = o.order_id
WHERE r.is_test = 0
GROUP BY r.city
ORDER BY total_refunds DESC;


-- 9. MONTHLY REFUND TRENDS
-- IMPORTANT: Use refund creation date, not original
-- order creation date, to match Python refund_month.

SELECT
    STRFTIME(
        '%Y-%m',
        r.created_at,
        '+5 hours',
        '+30 minutes'
    ) AS refund_month,
    COUNT(*) AS total_refunds,
    ROUND(SUM(o.gmv), 2) AS associated_order_gmv
FROM refunds r
LEFT JOIN delivered_orders o
    ON r.original_order_id = o.order_id
WHERE r.is_test = 0
AND r.created_at IS NOT NULL
GROUP BY refund_month
ORDER BY refund_month;


-- 10. ORDER CANCELLATION RATE
-- Denominator = all valid business orders.

SELECT
    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN status = 'CANCELLED'
        THEN 1 ELSE 0 END
    ) AS cancelled_orders,

    ROUND(
        SUM(
            CASE WHEN status = 'CANCELLED'
            THEN 1 ELSE 0 END
        ) * 100.0 / NULLIF(COUNT(*), 0), 2
    ) AS cancellation_percentage

FROM business_orders;


-- 11. DELIVERY PERFORMANCE ANALYSIS
-- Additional SQL analysis.
-- Not currently calculated in Python EDA.

SELECT
    COUNT(*) AS eligible_deliveries,

    ROUND(AVG(delivered_minutes), 2)
        AS average_delivery_minutes,

    ROUND(AVG(promised_minutes), 2)
        AS average_promised_minutes,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_deliveries,

    ROUND(
        SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) * 100.0 / NULLIF(COUNT(*), 0), 2
    ) AS on_time_delivery_percentage

FROM delivered_orders
WHERE delivered_minutes IS NOT NULL
AND promised_minutes IS NOT NULL;


-- 12. CUSTOMER ORDER FREQUENCY ANALYSIS
-- Same delivered-order customer population as Python.

WITH customer_frequency AS (
    SELECT
        customer_id,
        COUNT(order_id) AS total_orders
    FROM delivered_orders
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
)

SELECT
    CASE
        WHEN total_orders = 1 THEN 'One-time Customer'
        WHEN total_orders BETWEEN 2 AND 5 THEN '2-5 Orders'
        WHEN total_orders BETWEEN 6 AND 10 THEN '6-10 Orders'
        ELSE 'More than 10 Orders'
    END AS customer_category,

    COUNT(*) AS total_customers

FROM customer_frequency
GROUP BY customer_category
ORDER BY total_customers DESC;


-- ============================================================
-- BUSINESS ANALYSIS COMPLETED
-- ============================================================
